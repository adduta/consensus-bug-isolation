/*
 * Copyright Redis Ltd. 2022 - present
 * Licensed under your choice of the Redis Source Available License 2.0 (RSALv2) or
 * the Server Side Public License v1 (SSPLv1).
 */

#include "redisraft.h"

#include <string.h>

static bool validSlotMigrationSessionKey(RedisRaftCtx *rr, unsigned int slot, unsigned long long migration_session_key)
{
    /* validSlot will have already validated that slot is importing */
    ShardGroup *sg = rr->sharding_info->importing_slots_map[slot];

    for (unsigned int i = 0; i < sg->slot_ranges_num; i++) {
        ShardGroupSlotRange *sr = &sg->slot_ranges[i];
        if (RR_PREDICATE(825, "BRANCH", "redisraft/src/migrate.c", 18, 9, (sr->start_slot <= slot && sr->end_slot >= slot))) {
            if (RR_PREDICATE(826, "BRANCH", "redisraft/src/migrate.c", 19, 13, (sr->migration_session_key == migration_session_key))) {
                LOG_VERBOSE("migration_session keys matched");
                return true;
            } else {
                LOG_VERBOSE("migration_session keys didn't match, got %llu expected %llu", migration_session_key, sr->migration_session_key);
                return false;
            }
        }
    }

    LOG_VERBOSE("didn't find shardgroup slot range for this");
    return false;
}

static bool validSlotTerm(RedisRaftCtx *rr, unsigned int slot, raft_term_t term)
{
    ShardingInfo *si = rr->sharding_info;

    if (RR_PREDICATE(827, "BRANCH", "redisraft/src/migrate.c", 37, 5, (si->max_importing_term[slot] <= term))) {
        si->max_importing_term[slot] = term;
        return true;
    }

    return false;
}

static bool validSlot(RedisRaftCtx *rr, unsigned int slot)
{
    ShardGroup *sg = rr->sharding_info->importing_slots_map[slot];

    if (RR_PREDICATE(828, "BRANCH", "redisraft/src/migrate.c", 49, 5, (sg && sg->local))) {
        return true;
    }

    return false;
}

void importKeys(RedisRaftCtx *rr, raft_entry_t *entry, RaftReq *req)
{
    RedisModule_Assert(entry->type == RAFT_LOGTYPE_IMPORT_KEYS);

    ImportKeys import_keys = {0};
    int ret = RaftRedisDeserializeImport(&import_keys, entry->data, entry->data_len);
    RedisModule_Assert(ret == RR_OK);
    RedisModule_Assert(import_keys.num_keys > 0);

    // FIXME: validate no cross slot migration at append time
    unsigned int slot = keyHashSlotRedisString(import_keys.key_names[0]);

    if (RR_PREDICATE(829, "BRANCH", "redisraft/src/migrate.c", 68, 5, (!validSlot(rr, slot)))) {
        if (RR_PREDICATE(830, "BRANCH", "redisraft/src/migrate.c", 69, 9, (req))) {
            RedisModule_ReplyWithError(req->ctx, "ERR not an importing slot");
        }
        goto exit;
    }

    if (RR_PREDICATE(831, "BRANCH", "redisraft/src/migrate.c", 75, 5, (!validSlotMigrationSessionKey(rr, slot, import_keys.migration_session_key)))) {
        LOG_DEBUG("ignoring import keys as incorrect migration session key");
        if (RR_PREDICATE(832, "BRANCH", "redisraft/src/migrate.c", 77, 9, (req))) {
            RedisModule_ReplyWithError(req->ctx, "ERR invalid migration_session_key");
        }
        goto exit;
    }

    if (RR_PREDICATE(833, "BRANCH", "redisraft/src/migrate.c", 83, 5, (!validSlotTerm(rr, slot, import_keys.term)))) {
        /* this is expected situation (suspended old leader) */
        LOG_DEBUG("ignoring import keys as old term");
        if (RR_PREDICATE(834, "BRANCH", "redisraft/src/migrate.c", 86, 9, (req))) {
            RedisModule_ReplyWithError(req->ctx, "ERR invalid term");
        }
        goto exit;
    }

    /* 2  'static' strings need for restore command */
    RedisModuleString *zero = RedisModule_CreateString(rr->ctx, "0", strlen("0"));                /* ttl of zero */
    RedisModuleString *replace = RedisModule_CreateString(rr->ctx, "REPLACE", strlen("REPLACE")); /* overwrite on import */

    for (size_t i = 0; i < import_keys.num_keys; i++) {
        RedisModuleString *temp[4];
        temp[0] = import_keys.key_names[i];
        temp[1] = zero;
        temp[2] = import_keys.key_serialized[i];
        temp[3] = replace;

        enterRedisModuleCall();
        RedisModuleCallReply *reply = RedisModule_Call(rr->ctx, "restore", "v", temp, 4);
        exitRedisModuleCall();
        RedisModule_Assert(reply != NULL);

        if (RR_PREDICATE(835, "BRANCH", "redisraft/src/migrate.c", 108, 9, (RedisModule_CallReplyType(reply) == REDISMODULE_REPLY_ERROR))) {
            size_t err_len;
            const char *err = RedisModule_CallReplyStringPtr(reply, &err_len);
            LOG_WARNING("importKeys: restore failed with %.*s", (int) err_len, err);
            RedisModule_Assert(RedisModule_CallReplyType(reply) != REDISMODULE_REPLY_ERROR);
        }
        RedisModule_FreeCallReply(reply);
    }

    RedisModule_FreeString(rr->ctx, zero);
    RedisModule_FreeString(rr->ctx, replace);

    if (RR_PREDICATE(836, "BRANCH", "redisraft/src/migrate.c", 120, 5, (req))) {
        RedisModule_ReplyWithSimpleString(req->ctx, "OK");
    }

exit:
    if (RR_PREDICATE(837, "BRANCH", "redisraft/src/migrate.c", 125, 5, (req))) {
        entryDetachRaftReq(rr, entry);
        RaftReqFree(req);
    }
    FreeImportKeys(&import_keys);
}

/* RAFT.IMPORT <term> <session key> key0_name key0_serialization ... keyN_name keyN_serialization
 * Imports the keys and their values while validating via term and session key that import is valid
 * Reply:
 *   +OK upon success
 */
int cmdRaftImport(RedisModuleCtx *ctx, RedisModuleString **argv, int argc)
{
    RedisRaftCtx *rr = &redis_raft;

    if (RR_PREDICATE(838, "BRANCH", "redisraft/src/migrate.c", 141, 5, (checkRaftState(rr, ctx) == RR_ERROR))) {
        return REDISMODULE_OK;
    }

    /* argc must be at least 5, for 3 static args (cmd/migration_session_key/term) + 2 for 1 key
     * and must be odd, due to 2 args needed for each key
     */
    if (RR_PREDICATE(839, "BRANCH", "redisraft/src/migrate.c", 148, 5, (argc < 5 || (argc % 2) == 0))) {
        RedisModule_WrongArity(ctx);
        return REDISMODULE_OK;
    }

    long long term;
    if (RR_PREDICATE(840, "BRANCH", "redisraft/src/migrate.c", 154, 5, (RedisModule_StringToLongLong(argv[1], &term) == REDISMODULE_ERR))) {
        RedisModule_ReplyWithError(ctx, "ERR failed to parse raft term");
        return REDISMODULE_OK;
    }

    long long migration_session_key;
    if (RR_PREDICATE(841, "BRANCH", "redisraft/src/migrate.c", 160, 5, (RedisModule_StringToLongLong(argv[2], &migration_session_key) == REDISMODULE_ERR))) {
        RedisModule_ReplyWithError(ctx, "ERR failed to parse import migration session key");
        return REDISMODULE_OK;
    }

    RaftReq *req = RaftReqInit(ctx, RR_IMPORT_KEYS);
    req->r.import_keys.term = (raft_term_t) term;
    req->r.import_keys.migration_session_key = migration_session_key;

    int num_keys = (argc - 3) / 2;
    req->r.import_keys.num_keys = num_keys;
    req->r.import_keys.key_names = RedisModule_Calloc(num_keys, sizeof(RedisModuleString *));
    req->r.import_keys.key_serialized = RedisModule_Calloc(num_keys, sizeof(RedisModuleString *));

    for (int i = 0; i < num_keys; i++) {
        req->r.import_keys.key_names[i] = RedisModule_HoldString(rr->ctx, argv[3 + (i * 2)]);
        req->r.import_keys.key_serialized[i] = RedisModule_HoldString(rr->ctx, argv[3 + (i * 2) + 1]);
    }

    raft_entry_t *entry = RaftRedisSerializeImport(&req->r.import_keys);
    entry->id = rand();
    entry->type = RAFT_LOGTYPE_IMPORT_KEYS;

    int e = RedisRaftRecvEntry(rr, entry, req);
    if (RR_PREDICATE(842, "BRANCH", "redisraft/src/migrate.c", 184, 5, (e != 0))) {
        replyRaftError(req->ctx, NULL, e);
        goto fail;
    }

    return REDISMODULE_OK;

fail:
    RaftReqFree(req);
    return REDISMODULE_OK;
}

static void raftAppendRaftUnlockDeleteEntry(RedisRaftCtx *rr, RaftReq *req)
{
    if (RR_PREDICATE(843, "BRANCH", "redisraft/src/migrate.c", 198, 5, (rr->config.migration_debug == DEBUG_MIGRATION_EMULATE_UNLOCK_FAILED))) {
        RedisModule_ReplyWithError(req->ctx, "ERR Unable to unlock/delete migrated keys, try again");
        RaftReqFree(req);
        return;
    }

    raft_entry_t *entry = RaftRedisLockKeysSerialize(req->r.migrate_keys.keys, req->r.migrate_keys.num_keys);
    entry->id = rand();
    entry->type = RAFT_LOGTYPE_DELETE_UNLOCK_KEYS;

    int e = RedisRaftRecvEntry(rr, entry, req);
    if (RR_PREDICATE(844, "BRANCH", "redisraft/src/migrate.c", 209, 5, (e != 0))) {
        replyRaftError(req->ctx, "Unable to unlock/delete migrated keys, try again", e);
        goto error;
    }

    /* Unless applied by raft_apply_all() (and freed by it), the request
     * is pending so we don't free it or unblock the client.
     */
    return;

error:
    RaftReqFree(req);
}

static void transferKeysResponse(redisAsyncContext *c, void *r, void *privdata)
{
    Connection *conn = privdata;
    JoinLinkState *state = ConnGetPrivateData(conn);
    RedisRaftCtx *rr = ConnGetRedisRaftCtx(conn);
    RaftReq *req = state->req;

    redisReply *reply = r;

    if (RR_PREDICATE(845, "BRANCH", "redisraft/src/migrate.c", 232, 5, (!reply))) {
        ConnMarkDisconnected(conn);
        RedisModule_ReplyWithError(req->ctx, "ERR connection dropped importing keys into remote cluster, try again");
        RaftReqFree(req);
    } else if (RR_PREDICATE(846, "BRANCH", "redisraft/src/migrate.c", 236, 12, (reply->type == REDIS_REPLY_ERROR))) {
        ConnAsyncTerminate(conn);
        replyError(req->ctx, "ERR RAFT.IMPORT failed: %.*s", (int) reply->len, reply->str);
        RaftReqFree(req);
    } else if (RR_PREDICATE(847, "BRANCH", "redisraft/src/migrate.c", 240, 12, (reply->type != REDIS_REPLY_STATUS || reply->len != 2 || strncmp(reply->str, "OK", 2) != 0))) {
        ConnAsyncTerminate(conn);
        replyError(req->ctx, "ERR received unexpected response from remote cluster, type = %d (wanted %d), len = %ld, response = %.*s", reply->type, REDIS_REPLY_STATUS, reply->len, (int) reply->len, reply->str);
        RaftReqFree(req);
    } else {
        /* SUCCESS */
        ConnAsyncTerminate(conn);
        raftAppendRaftUnlockDeleteEntry(rr, req);
    }

    redisAsyncDisconnect(c);
}

static void transferKeys(Connection *conn)
{
    RedisRaftCtx *rr = ConnGetRedisRaftCtx(conn);
    JoinLinkState *state = ConnGetPrivateData(conn);
    RaftReq *req = state->req;

    /* Connection is not good?  Terminate and continue */
    if (RR_PREDICATE(848, "BRANCH", "redisraft/src/migrate.c", 260, 5, (!ConnIsConnected(conn)))) {
        return;
    }

    if (RR_PREDICATE(849, "BRANCH", "redisraft/src/migrate.c", 264, 5, (rr->config.migration_debug == DEBUG_MIGRATION_EMULATE_IMPORT_FAILED))) {
        ConnAsyncTerminate(conn);
        RedisModule_ReplyWithError(req->ctx, "ERR failed to submit RAFT.IMPORT command, try again");
        RaftReqFree(req);
        return;
    }

    /* raft.import term migration_session_key <key1_name> <key1_serialized> ... <keyn_name> <keyn_serialized> */
    int argc = 3 + (req->r.migrate_keys.num_serialized_keys * 2);
    char **argv = RedisModule_Calloc(argc, sizeof(char *));
    size_t *argv_len = RedisModule_Calloc(argc, sizeof(size_t));

    argv[0] = RedisModule_Strdup("RAFT.IMPORT");
    argv_len[0] = strlen("RAFT.IMPORT");
    argv[1] = RedisModule_Alloc(32);
    int n = snprintf(argv[1], 32, "%ld", req->r.migrate_keys.migrate_term);
    argv_len[1] = n;
    argv[2] = RedisModule_Alloc(32);
    n = snprintf(argv[2], 32, "%llu", req->r.migrate_keys.migration_session_key);
    argv_len[2] = n;

    for (size_t i = 0; i < req->r.migrate_keys.num_keys; i++) {
        if (RR_PREDICATE(850, "BRANCH", "redisraft/src/migrate.c", 286, 9, (req->r.migrate_keys.keys_serialized[i] == NULL))) {
            continue;
        }

        size_t key_len;
        const char *key = RedisModule_StringPtrLen(req->r.migrate_keys.keys[i], &key_len);
        argv[3 + (i * 2)] = RedisModule_Strdup(key);
        argv_len[3 + (i * 2)] = key_len;

        size_t str_len;
        const char *str = RedisModule_StringPtrLen(req->r.migrate_keys.keys_serialized[i], &str_len);
        argv[3 + (i * 2) + 1] = RedisModule_Alloc(str_len);
        memcpy(argv[3 + (i * 2) + 1], str, str_len);
        argv_len[3 + (i * 2) + 1] = str_len;
    }

    if (RR_PREDICATE(851, "BRANCH", "redisraft/src/migrate.c", 302, 5, (redisAsyncCommandArgv(ConnGetRedisCtx(conn), transferKeysResponse, conn, argc, (const char **) argv, argv_len) != REDIS_OK))) {
        RedisModule_ReplyWithError(req->ctx, "ERR failed to submit RAFT.IMPORT command, try again");
        redisAsyncDisconnect(ConnGetRedisCtx(conn));
        ConnMarkDisconnected(conn);
        RaftReqFree(req);
    }

    for (int i = 0; i < argc; i++) {
        RedisModule_Free(argv[i]);
    }
    RedisModule_Free(argv);
    RedisModule_Free(argv_len);
}

static RRStatus getMigrationSessionKey(RedisRaftCtx *rr, RaftReq *req, unsigned long long *migration_session_key)
{
    RedisModuleString *key = req->r.migrate_keys.keys[0];
    unsigned int slot = keyHashSlotRedisString(key);

    ShardGroup *sg = rr->sharding_info->migrating_slots_map[slot];
    for (unsigned int i = 0; i < sg->slot_ranges_num; i++) {
        ShardGroupSlotRange *sr = &sg->slot_ranges[i];
        if (RR_PREDICATE(852, "BRANCH", "redisraft/src/migrate.c", 324, 9, (sr->start_slot <= slot && sr->end_slot >= slot))) {
            *migration_session_key = sr->migration_session_key;
            return RR_OK;
        }
    }

    return RR_ERROR;
}

void MigrateKeys(RedisRaftCtx *rr, RaftReq *req)
{
    if (RR_PREDICATE(853, "BRANCH", "redisraft/src/migrate.c", 335, 5, (rr->config.migration_debug == DEBUG_MIGRATION_EMULATE_CONNECT_FAILED))) {
        RedisModule_ReplyWithError(req->ctx, "ERR failed to connect to import cluster, try again");
        goto exit;
    }

    ShardGroup *sg = GetShardGroupById(rr, req->r.migrate_keys.shard_group_id);
    if (RR_PREDICATE(854, "BRANCH", "redisraft/src/migrate.c", 341, 5, (sg == NULL))) {
        RedisModule_ReplyWithError(req->ctx, "ERR couldn't resolve shardgroup id");
        goto exit;
    }
    req->r.migrate_keys.migrate_term = raft_get_current_term(rr->raft);
    if (RR_PREDICATE(855, "BRANCH", "redisraft/src/migrate.c", 346, 5, (getMigrationSessionKey(rr, req, &req->r.migrate_keys.migration_session_key) != RR_OK))) {
        RedisModule_ReplyWithError(req->ctx, "ERR failed to retrieve migration session key");
        goto exit;
    }

    for (size_t i = 0; i < req->r.migrate_keys.num_keys; i++) {
        RedisModuleString *key = req->r.migrate_keys.keys[i];

        if (RR_PREDICATE(856, "BRANCH", "redisraft/src/migrate.c", 354, 9, (RedisModule_KeyExists(req->ctx, key)))) {
            req->r.migrate_keys.num_serialized_keys++;

            enterRedisModuleCall();
            RedisModuleCallReply *reply = RedisModule_Call(rr->ctx, "DUMP", "s", key);
            exitRedisModuleCall();

            if (RR_PREDICATE(857, "BRANCH", "redisraft/src/migrate.c", 361, 13, (!reply || RedisModule_CallReplyType(reply) != REDISMODULE_REPLY_STRING))) {
                RedisModule_ReplyWithError(req->ctx, "ERR serializing keys for migration failed");
                if (RR_PREDICATE(858, "BRANCH", "redisraft/src/migrate.c", 363, 17, (reply))) {
                    LOG_WARNING("unexpected response type = %d", RedisModule_CallReplyType(reply));
                    RedisModule_FreeCallReply(reply);
                }
                goto exit;
            }

            req->r.migrate_keys.keys_serialized[i] = RedisModule_CreateStringFromCallReply(reply);
            RedisModule_FreeCallReply(reply);
        }
    }

    /* nothing to migrate, return quickly */
    if (RR_PREDICATE(859, "BRANCH", "redisraft/src/migrate.c", 376, 5, (req->r.migrate_keys.num_serialized_keys == 0))) {
        RedisModule_ReplyWithCString(req->ctx, "OK");
        goto exit;
    }

    JoinLinkState *state = RedisModule_Calloc(1, sizeof(*state));
    for (unsigned int i = 0; i < sg->nodes_num; i++) {
        LOG_VERBOSE("MigrateKeys: adding %s:%d", sg->nodes[i].addr.host, sg->nodes[i].addr.port);
        NodeAddrListAddElement(&state->addr, &sg->nodes[i].addr);
    }

    state->type = "migrate";
    state->connect_callback = transferKeys;
    state->start = time(NULL);
    state->req = req;

    char *username = req->r.migrate_keys.auth_username;
    char *password = req->r.migrate_keys.auth_password;
    state->conn = ConnCreate(rr, state, joinLinkIdleCallback, joinLinkFreeCallback, username, password);
    return;

exit:
    RaftReqFree(req);
}
