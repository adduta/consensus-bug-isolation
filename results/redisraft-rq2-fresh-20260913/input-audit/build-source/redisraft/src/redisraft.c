/*
 * Copyright Redis Ltd. 2020 - present
 * Licensed under your choice of the Redis Source Available License 2.0 (RSALv2) or
 * the Server Side Public License v1 (SSPLv1).
 */

#include "redisraft.h"

#include "entrycache.h"
#include "log.h"

#include "common/sc_crc32.h"

#include <dlfcn.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

RedisModuleCtx *redisraft_log_ctx = NULL;

int redisraft_trace = TRACE_OFF;
int redisraft_loglevel = LOG_LEVEL_NOTICE;

const char *redisraft_loglevels[] = {
    REDISMODULE_LOGLEVEL_DEBUG,
    REDISMODULE_LOGLEVEL_VERBOSE,
    REDISMODULE_LOGLEVEL_NOTICE,
    REDISMODULE_LOGLEVEL_WARNING,
};

int redisraft_loglevel_enums[] = {
    LOG_LEVEL_DEBUG,
    LOG_LEVEL_VERBOSE,
    LOG_LEVEL_NOTICE,
    LOG_LEVEL_WARNING,
    LOG_LEVEL_COUNT,
};

RedisRaftCtx redis_raft = {0};

/* This is needed for newer pthread versions to properly link and work */
#ifdef LINUX
void *__dso_handle;
#endif

#define VALID_NODE_ID(x) ((x) > 0)

/* Parse a node address from a RedisModuleString */
static RRStatus getNodeAddrFromArg(RedisModuleCtx *ctx, RedisModuleString *arg, NodeAddr *addr)
{
    size_t node_addr_len;
    const char *node_addr_str = RedisModule_StringPtrLen(arg, &node_addr_len);
    if (RR_PREDICATE(1080, "BRANCH", "redisraft/src/redisraft.c", 53, 5, (!NodeAddrParse(node_addr_str, node_addr_len, addr)))) {
        RedisModule_ReplyWithError(ctx, "ERR invalid node address");
        return RR_ERROR;
    }

    return RR_OK;
}

/* RAFT.NODE ADD [id] [address:port]
 *   Add a new node to the cluster.  The [id] can be an explicit non-zero value,
 *   or zero to let the cluster choose one.
 * Reply:
 *   -NOCLUSTER ||
 *   -LOADING ||
 *   -CLUSTERDOWN ||
 *   -MOVED <slot> <addr>:<port> ||
 *   *2
 *   :<new node id>
 *   :<dbid>
 *
 * RAFT.NODE REMOVE [id]
 *   Remove an existing node from the cluster.
 * Reply:
 *   -NOCLUSTER ||
 *   -LOADING ||
 *   -CLUSTERDOWN ||
 *   -MOVED <slot> <addr>:<port> ||
 *   +OK
 */
static int cmdRaftNode(RedisModuleCtx *ctx, RedisModuleString **argv, int argc)
{
    RedisRaftCtx *rr = &redis_raft;

    if (RR_PREDICATE(1081, "BRANCH", "redisraft/src/redisraft.c", 86, 5, (argc < 2))) {
        RedisModule_WrongArity(ctx);
        return REDISMODULE_OK;
    }

    if (RR_PREDICATE(1082, "BRANCH", "redisraft/src/redisraft.c", 91, 5, (checkRaftState(rr, ctx) != RR_OK ||
        checkLeader(rr, ctx, NULL) != RR_OK))) {
        return REDISMODULE_OK;
    }

    size_t cmd_len;
    const char *cmd = RedisModule_StringPtrLen(argv[1], &cmd_len);

    if (RR_PREDICATE(1083, "BRANCH", "redisraft/src/redisraft.c", 99, 5, (!strncasecmp(cmd, "ADD", cmd_len)))) {
        if (RR_PREDICATE(1084, "BRANCH", "redisraft/src/redisraft.c", 100, 9, (argc != 4))) {
            RedisModule_WrongArity(ctx);
            return REDISMODULE_OK;
        }

        /* Validate node id */
        long long node_id;
        if (RR_PREDICATE(1085, "BRANCH", "redisraft/src/redisraft.c", 107, 9, (RedisModule_StringToLongLong(argv[2], &node_id) != REDISMODULE_OK ||
            (node_id && !VALID_NODE_ID(node_id))))) {
            RedisModule_ReplyWithError(ctx, "ERR invalid node id");
            return REDISMODULE_OK;
        }

        if (RR_PREDICATE(1086, "BRANCH", "redisraft/src/redisraft.c", 113, 9, (hasNodeIdBeenUsed(rr, (raft_node_id_t) node_id)))) {
            RedisModule_ReplyWithError(ctx, "ERR node id has already been used in this cluster");
            return REDISMODULE_OK;
        }

        if (RR_PREDICATE(1087, "BRANCH", "redisraft/src/redisraft.c", 118, 9, (node_id == 0))) {
            node_id = makeRandomNodeId(rr);
        }

        RaftCfgChange cfg = {
            .id = (raft_node_id_t) node_id,
        };

        /* Parse address */
        if (RR_PREDICATE(1088, "BRANCH", "redisraft/src/redisraft.c", 127, 9, (getNodeAddrFromArg(ctx, argv[3], &cfg.addr) == RR_ERROR))) {
            /* Error already produced */
            return REDISMODULE_OK;
        }

        RaftReq *req = RaftReqInit(ctx, RR_CFGCHANGE_ADDNODE);

        raft_entry_req_t *entry = raft_entry_new(sizeof(cfg));
        entry->id = rand();
        entry->type = RAFT_LOGTYPE_ADD_NONVOTING_NODE;
        memcpy(entry->data, &cfg, sizeof(cfg));

        int e = RedisRaftRecvEntry(rr, entry, req);
        if (RR_PREDICATE(1089, "BRANCH", "redisraft/src/redisraft.c", 140, 9, (e != 0))) {
            replyRaftError(req->ctx, NULL, e);
            RaftReqFree(req);
            return REDISMODULE_OK;
        }
    } else if (RR_PREDICATE(1090, "BRANCH", "redisraft/src/redisraft.c", 145, 12, (!strncasecmp(cmd, "REMOVE", cmd_len)))) {
        if (RR_PREDICATE(1091, "BRANCH", "redisraft/src/redisraft.c", 146, 9, (argc != 3))) {
            RedisModule_WrongArity(ctx);
            return REDISMODULE_OK;
        }

        long long node_id;
        if (RR_PREDICATE(1092, "BRANCH", "redisraft/src/redisraft.c", 152, 9, (RedisModule_StringToLongLong(argv[2], &node_id) != REDISMODULE_OK ||
            !VALID_NODE_ID(node_id)))) {
            RedisModule_ReplyWithError(ctx, "ERR invalid node id");
            return REDISMODULE_OK;
        }

        /* Validate it exists */
        if (RR_PREDICATE(1093, "BRANCH", "redisraft/src/redisraft.c", 159, 9, (!raft_get_node(rr->raft, (raft_node_id_t) node_id)))) {
            RedisModule_ReplyWithError(ctx, "ERR node id does not exist");
            return REDISMODULE_OK;
        }

        RaftCfgChange cfg = {
            .id = (raft_node_id_t) node_id,
        };

        RaftReq *req = RaftReqInit(ctx, RR_CFGCHANGE_REMOVENODE);

        raft_entry_req_t *entry = raft_entry_new(sizeof(cfg));
        entry->id = rand();
        entry->type = RAFT_LOGTYPE_REMOVE_NODE;
        memcpy(entry->data, &cfg, sizeof(cfg));

        int e = RedisRaftRecvEntry(rr, entry, req);
        if (RR_PREDICATE(1094, "BRANCH", "redisraft/src/redisraft.c", 176, 9, (e != 0))) {
            replyRaftError(req->ctx, NULL, e);
            RaftReqFree(req);
            return REDISMODULE_OK;
        }

        /* Special case, we are the only node and our node has been removed */
        if (RR_PREDICATE(1095, "BRANCH", "redisraft/src/redisraft.c", 183, 9, (cfg.id == raft_get_nodeid(rr->raft) &&
            raft_get_num_voting_nodes(rr->raft) == 0))) {
            shutdownAfterRemoval(rr);
        }
    } else {
        RedisModule_ReplyWithError(ctx, "ERR RAFT.NODE supports ADD / REMOVE only");
    }

    return REDISMODULE_OK;
}

/* RAFT.TRANSFER_LEADER [target_node_id]
  *   Attempt to transfer raft cluster leadership to targeted node
 * Reply:
 *   -NOCLUSTER ||
 *   -LOADING ||
 *   -ERR
 *   +OK
 */
static int cmdRaftTransferLeader(RedisModuleCtx *ctx, RedisModuleString **argv, int argc)
{
    RedisRaftCtx *rr = &redis_raft;
    raft_node_id_t target = RAFT_NODE_ID_NONE;

    if (RR_PREDICATE(1096, "BRANCH", "redisraft/src/redisraft.c", 207, 5, (argc > 2))) {
        RedisModule_WrongArity(ctx);
        return REDISMODULE_OK;
    }

    if (RR_PREDICATE(1097, "BRANCH", "redisraft/src/redisraft.c", 212, 5, (argc == 2))) {
        if (RR_PREDICATE(1098, "BRANCH", "redisraft/src/redisraft.c", 213, 9, (RedisModuleStringToInt(argv[1], &target) == REDISMODULE_ERR))) {
            RedisModule_ReplyWithError(ctx, "ERR invalid target node id");
            return REDISMODULE_OK;
        }
    }

    if (RR_PREDICATE(1099, "BRANCH", "redisraft/src/redisraft.c", 219, 5, (checkRaftState(rr, ctx) == RR_ERROR))) {
        return REDISMODULE_OK;
    }

    int err = raft_transfer_leader(rr->raft, target, 0);
    if (RR_PREDICATE(1100, "BRANCH", "redisraft/src/redisraft.c", 224, 5, (err != 0))) {
        replyRaftError(ctx, NULL, err);
        return REDISMODULE_OK;
    }

    rr->transfer_req = RaftReqInit(ctx, RR_TRANSFER_LEADER);

    return REDISMODULE_OK;
}

/* RAFT.TIMEOUT_NOW
 *   instruct this node to force an election
 * Reply:
 *   -NOCLUSTER ||
 *   -LOADING ||
 *   +OK
 */
static int cmdRaftTimeoutNow(RedisModuleCtx *ctx, RedisModuleString **argv, int argc)
{
    RedisRaftCtx *rr = &redis_raft;

    if (RR_PREDICATE(1101, "BRANCH", "redisraft/src/redisraft.c", 245, 5, (argc != 1))) {
        RedisModule_WrongArity(ctx);
        return REDISMODULE_OK;
    }

    if (RR_PREDICATE(1102, "BRANCH", "redisraft/src/redisraft.c", 250, 5, (checkRaftState(rr, ctx) == RR_ERROR))) {
        return REDISMODULE_OK;
    }

    int e = raft_timeout_now(rr->raft);
    if (RR_PREDICATE(1103, "BRANCH", "redisraft/src/redisraft.c", 255, 5, (e != 0))) {
        const char *str = raft_get_error_str(e);

        LOG_WARNING("raft_timeout_now() err=(%d) %s", e, str);
        replyError(ctx, "ERR failed to start an election: %s", str);
        return REDISMODULE_OK;
    }

    RedisModule_ReplyWithSimpleString(ctx, "OK");
    return REDISMODULE_OK;
}

/* RAFT.REQUESTVOTE [target_node_id] [src_node_id] [prevote]:[term]:[candidate_id]:[last_log_idx]:[last_log_term]
 *   Request a node's vote (per Raft paper).
 * Reply:
 *   -NOCLUSTER ||
 *   -LOADING ||
 *   *2
 *   :<term>
 *   :<granted> (0 or 1)
 */
static int cmdRaftRequestVote(RedisModuleCtx *ctx, RedisModuleString **argv, int argc)
{
    RedisRaftCtx *rr = &redis_raft;

    if (RR_PREDICATE(1104, "BRANCH", "redisraft/src/redisraft.c", 280, 5, (argc != 4))) {
        RedisModule_WrongArity(ctx);
        return REDISMODULE_OK;
    }

    if (RR_PREDICATE(1105, "BRANCH", "redisraft/src/redisraft.c", 285, 5, (checkRaftState(rr, ctx) == RR_ERROR))) {
        return REDISMODULE_OK;
    }

    int target_node_id;
    if (RR_PREDICATE(1106, "BRANCH", "redisraft/src/redisraft.c", 290, 5, (RedisModuleStringToInt(argv[1], &target_node_id) == REDISMODULE_ERR ||
        target_node_id != rr->config.id))) {

        RedisModule_ReplyWithError(ctx, "ERR invalid target node id");
        return REDISMODULE_OK;
    }

    int src_node_id;
    if (RR_PREDICATE(1107, "BRANCH", "redisraft/src/redisraft.c", 298, 5, (RedisModuleStringToInt(argv[2], &src_node_id) == REDISMODULE_ERR))) {
        RedisModule_ReplyWithError(ctx, "ERR invalid source node id");
        return REDISMODULE_OK;
    }

    const char *tmpstr = RedisModule_StringPtrLen(argv[3], NULL);
    raft_requestvote_req_t req = {0};

    if (RR_PREDICATE(1108, "BRANCH", "redisraft/src/redisraft.c", 306, 5, (sscanf(tmpstr, "%d:%ld:%d:%ld:%ld",
               &req.prevote,
               &req.term,
               &req.candidate_id,
               &req.last_log_idx,
               &req.last_log_term) != 5))) {
        RedisModule_ReplyWithError(ctx, "ERR invalid message");
        return REDISMODULE_OK;
    }

    raft_requestvote_resp_t resp = {0};
    raft_node_t *node = raft_get_node(rr->raft, src_node_id);

    if (RR_PREDICATE(1109, "BRANCH", "redisraft/src/redisraft.c", 319, 5, (raft_recv_requestvote(rr->raft, node, &req, &resp) != 0))) {
        RedisModule_ReplyWithError(ctx, "ERR operation failed");
        return REDISMODULE_OK;
    }

    RedisModule_ReplyWithArray(ctx, 4);
    RedisModule_ReplyWithLongLong(ctx, resp.prevote);
    RedisModule_ReplyWithLongLong(ctx, resp.request_term);
    RedisModule_ReplyWithLongLong(ctx, resp.term);
    RedisModule_ReplyWithLongLong(ctx, resp.vote_granted);

    return REDISMODULE_OK;
}

static void handleReadOnlyCommand(void *arg, int can_read)
{
    RaftReq *req = arg;

    if (RR_PREDICATE(1110, "BRANCH", "redisraft/src/redisraft.c", 337, 5, (!can_read))) {
        RedisModule_ReplyWithError(req->ctx, "TIMEOUT no quorum for read");
        goto exit;
    }

    RaftExecuteCommandArray(&redis_raft, req, &req->r.redis.cmds);

exit:
    RaftReqFree(req);
}

static void handleInfoCommand(RedisRaftCtx *rr,
                              RedisModuleCtx *ctx, RaftRedisCommand *cmd)
{
    RedisModuleCallReply *reply;

    /* Skip "INFO" string */
    int argc = cmd->argc - 1;
    RedisModuleString **argv = cmd->argc == 1 ? NULL : &cmd->argv[1];

    enterRedisModuleCall();
    reply = RedisModule_Call(ctx, "INFO", "v", argv, argc);
    exitRedisModuleCall();

    size_t info_len;
    const char *info = RedisModule_CallReplyStringPtr(reply, &info_len);

    char *pos = strstr(info, "cluster_enabled:0");
    if (RR_PREDICATE(1111, "BRANCH", "redisraft/src/redisraft.c", 365, 5, (pos))) {
        /* Always return cluster_enabled:1 */
        *(pos + strlen("cluster_enabled:")) = '1';
    }

    RedisModule_ReplyWithStringBuffer(ctx, info, info_len);
    RedisModule_FreeCallReply(reply);
}

#define MIGRATE_CMD_OPTIONAL_ARG_IDX 6

typedef struct MigrationInfo {
    char username[MAX_AUTH_STRING_ARG_LENGTH + 1];
    char password[MAX_AUTH_STRING_ARG_LENGTH + 1];
} MigrationInfo;

static MigrationInfo *extractMigrationInfo(RaftRedisCommand *cmd)
{
    MigrationInfo *ret = RedisModule_Calloc(1, sizeof(MigrationInfo));

    /* default values if auth isn't specified */
    strncpy(ret->username, "default", sizeof(ret->username));

    int idx;
    for (idx = MIGRATE_CMD_OPTIONAL_ARG_IDX; idx < cmd->argc; idx++) {
        size_t auth_str_len;
        const char *auth_str = RedisModule_StringPtrLen(cmd->argv[idx], &auth_str_len);
        if (RR_PREDICATE(1112, "BRANCH", "redisraft/src/redisraft.c", 392, 9, (auth_str_len == 5 && !strncasecmp("AUTH2", auth_str, 5)))) {
            if (RR_PREDICATE(1113, "BRANCH", "redisraft/src/redisraft.c", 393, 13, (idx + 2 > cmd->argc))) {
                LOG_WARNING("couldn't parse username/password");
                goto fail;
            }

            size_t username_len;
            const char *username = RedisModule_StringPtrLen(cmd->argv[idx + 1], &username_len);
            if (RR_PREDICATE(1114, "BRANCH", "redisraft/src/redisraft.c", 400, 13, (username_len > MAX_AUTH_STRING_ARG_LENGTH))) {
                LOG_WARNING("username is too long: limited to 255 characters");
                goto fail;
            }
            strncpy(ret->username, username, username_len);

            size_t password_len;
            const char *password = RedisModule_StringPtrLen(cmd->argv[idx + 2], &password_len);
            if (RR_PREDICATE(1115, "BRANCH", "redisraft/src/redisraft.c", 408, 13, (password_len > MAX_AUTH_STRING_ARG_LENGTH))) {
                LOG_WARNING("password is too long: limited to 255 characters");
                goto fail;
            }
            strncpy(ret->password, password, password_len);
            break;
        }
    }

    return ret;

fail:
    RedisModule_Free(ret);
    return NULL;
}

static RaftReq *cmdToMigrate(RedisRaftCtx *rr, RedisModuleCtx *ctx, RaftRedisCommand *cmd)
{
    RaftReq *req = NULL;

    /* 0. assert minimum size here */
    if (RR_PREDICATE(1116, "BRANCH", "redisraft/src/redisraft.c", 429, 5, (cmd->argc < 8))) {
        RedisModule_WrongArity(ctx);
        return req;
    }

    /* 1. Extract migration info and store it in a dict rr->migrate_info */
    MigrationInfo *migrationInfo = extractMigrationInfo(cmd);
    if (RR_PREDICATE(1117, "BRANCH", "redisraft/src/redisraft.c", 436, 5, (migrationInfo == NULL))) {
        RedisModule_ReplyWithError(ctx, "ERR check logs");
        goto exit;
    }

    /* 2. assert single key is empty */
    size_t key_len;
    RedisModule_StringPtrLen(cmd->argv[3], &key_len);
    if (RR_PREDICATE(1118, "BRANCH", "redisraft/src/redisraft.c", 444, 5, (key_len != 0))) {
        RedisModule_ReplyWithError(ctx, "ERR RedisRaft doesn't support old style single key migration");
        goto exit;
    }

    /* find "keys" for parsing out keys */
    int idx = MIGRATE_CMD_OPTIONAL_ARG_IDX;
    for (; idx < cmd->argc; idx++) {
        size_t str_len;
        const char *str = RedisModule_StringPtrLen(cmd->argv[idx], &str_len);
        if (RR_PREDICATE(1119, "BRANCH", "redisraft/src/redisraft.c", 454, 9, (str_len == 4 && !strcasecmp("keys", str)))) {
            break;
        }
    }

    /* move idx past "keys" argv */
    idx++;

    if (RR_PREDICATE(1120, "BRANCH", "redisraft/src/redisraft.c", 462, 5, (idx >= cmd->argc))) {
        RedisModule_ReplyWithError(ctx, "ERR Didn't provide any keys to migrate");
        goto exit;
    }

    RedisModuleString **keys = RedisModule_Alloc(sizeof(RedisModuleString *) * (cmd->argc - idx));
    int num_keys = cmd->argc - idx;
    for (int i = 0; i < num_keys; i++) {
        keys[i] = RedisModule_HoldString(ctx, cmd->argv[idx + i]);
    }

    req = RaftReqInit(ctx, RR_MIGRATE_KEYS);

    /* Overwrite with new data */
    req->r.migrate_keys.num_keys = num_keys;
    req->r.migrate_keys.keys = keys;
    req->r.migrate_keys.keys_serialized = RedisModule_Calloc(num_keys, sizeof(RedisModuleString *));
    memcpy(req->r.migrate_keys.auth_username, migrationInfo->username, MAX_AUTH_STRING_ARG_LENGTH);
    memcpy(req->r.migrate_keys.auth_password, migrationInfo->password, MAX_AUTH_STRING_ARG_LENGTH);

exit:
    RedisModule_Free(migrationInfo);
    return req;
}

static void handleMigrateCommand(RedisRaftCtx *rr, RedisModuleCtx *ctx, RaftRedisCommand *cmd)
{
    if (RR_PREDICATE(1121, "BRANCH", "redisraft/src/redisraft.c", 489, 5, (checkRaftState(rr, ctx) != RR_OK ||
        checkLeader(rr, ctx, NULL) != RR_OK))) {
        return;
    }

    if (RR_PREDICATE(1122, "BRANCH", "redisraft/src/redisraft.c", 494, 5, (rr->migrate_req != NULL))) {
        RedisModule_ReplyWithError(ctx, "ERR RedisRaft only supports one concurrent migration currently");
        return;
    }

    RaftReq *req = cmdToMigrate(rr, ctx, cmd);
    if (RR_PREDICATE(1123, "BRANCH", "redisraft/src/redisraft.c", 500, 5, (req == NULL))) {
        return;
    }

    raft_entry_t *entry = RaftRedisLockKeysSerialize(req->r.migrate_keys.keys, req->r.migrate_keys.num_keys);
    entry->id = rand();
    entry->type = RAFT_LOGTYPE_LOCK_KEYS;
    entryAttachRaftReq(rr, entry, req);

    int e = RedisRaftRecvEntry(rr, entry, req);
    if (RR_PREDICATE(1124, "BRANCH", "redisraft/src/redisraft.c", 510, 5, (e != 0))) {
        replyRaftError(req->ctx, NULL, e);
        RaftReqFree(req);
    }
}

static bool getAskingState(RedisRaftCtx *rr, RedisModuleCtx *ctx)
{
    ClientState *clientState = ClientStateGet(rr, ctx);
    return clientState->asking;
}

static void setAskingState(RedisRaftCtx *rr, RedisModuleCtx *ctx, bool val)
{
    ClientState *clientState = ClientStateGet(rr, ctx);
    clientState->asking = val;
}

static void handleAsking(RedisRaftCtx *rr, RedisModuleCtx *ctx)
{
    setAskingState(rr, ctx, true);

    RedisModule_ReplyWithSimpleString(ctx, "OK");
}

static void handleClientUnblock(RedisRaftCtx *rr, RedisModuleCtx *ctx, RaftRedisCommand *cmd)
{
    raft_session_t id;
    bool error = false;

    if (RR_PREDICATE(1125, "BRANCH", "redisraft/src/redisraft.c", 540, 5, (cmd->argc != 3 && cmd->argc != 4))) {
        RedisModule_ReplyWithError(ctx, "ERR unknown subcommand or wrong number of arguments for 'unblock'. Try client HELP");
        return;
    }

    int ret = RedisModule_StringToULongLong(cmd->argv[2], &id);
    if (RR_PREDICATE(1126, "BRANCH", "redisraft/src/redisraft.c", 546, 5, (ret != REDISMODULE_OK))) {
        RedisModule_ReplyWithError(ctx, "ERR value is not an integer or out of range");
        return;
    }

    if (RR_PREDICATE(1127, "BRANCH", "redisraft/src/redisraft.c", 551, 5, (cmd->argc == 4))) {
        size_t str_len;
        const char *str = RedisModule_StringPtrLen(cmd->argv[3], &str_len);

        if (RR_PREDICATE(1128, "BRANCH", "redisraft/src/redisraft.c", 555, 9, (!strncasecmp(str, "timeout", strlen("timeout"))))) {
            error = false;
        } else if (RR_PREDICATE(1129, "BRANCH", "redisraft/src/redisraft.c", 557, 16, (!strncasecmp(str, "error", strlen("error"))))) {
            error = true;
        } else {
            RedisModule_ReplyWithError(ctx, "ERR CLIENT UNBLOCK reason should be TIMEOUT or ERROR");
            return;
        }
    }

    ClientState *cs = ClientStateGetById(&redis_raft, id);
    if (RR_PREDICATE(1130, "BRANCH", "redisraft/src/redisraft.c", 566, 5, (!cs || cs->blocked_req == NULL))) {
        RedisModule_ReplyWithLongLong(ctx, 0);
        return;
    }

    raft_entry_t *entry = RaftRedisSerializeTimeout(cs->blocked_req->raft_idx, error);
    RaftReq *req = RaftReqInit(ctx, RR_CLIENT_UNBLOCK);

    int e = RedisRaftRecvEntry(rr, entry, req);
    if (RR_PREDICATE(1131, "BRANCH", "redisraft/src/redisraft.c", 575, 5, (e != 0))) {
        RedisModule_ReplyWithLongLong(req->ctx, 0);
        RaftReqFree(req);
    }
}

static void handleClientCommand(RedisRaftCtx *rr, RedisModuleCtx *ctx, RaftRedisCommand *cmd)
{
    size_t len;
    const char *cmd_str = RedisModule_StringPtrLen(cmd->argv[1], &len);
    if (RR_PREDICATE(1132, "BRANCH", "redisraft/src/redisraft.c", 585, 5, (len == strlen("UNBLOCK") && strncasecmp(cmd_str, "UNBLOCK", len) == 0))) {
        handleClientUnblock(rr, ctx, cmd);
        return;
    }

    RedisModule_ReplyWithError(ctx, "ERR RedisRaft should only handle CLIENT UNBLOCK commands");
}

static void appendEndClientSession(RedisRaftCtx *rr, RaftReq *req, unsigned long long id, char *reason)
{
    raft_entry_t *entry = raft_entry_new(strlen(reason) + 1);
    entry->id = rand();
    entry->type = RAFT_LOGTYPE_END_SESSION;
    entry->session = id;
    strncpy(entry->data, reason, entry->data_len);

    int e = RedisRaftRecvEntry(rr, entry, req);
    if (RR_PREDICATE(1133, "BRANCH", "redisraft/src/redisraft.c", 602, 5, (e != 0))) {
        if (RR_PREDICATE(1134, "BRANCH", "redisraft/src/redisraft.c", 603, 9, (req))) {
            replyRaftError(req->ctx, NULL, e);
            RaftReqFree(req);
        }
    }
}

/* Handle interception of Redis commands that have a different
 * implementation in RedisRaft.
 *
 * This is logically similar to handleMultiExec but implemented
 * separately for readability purposes.
 *
 * Currently intercepted commands:
 * - CLUSTER
 * - INFO
 * - MIGRATE
 * - ASKING
 * - CLIENT UNBLOCK
 *
 * Returns true if the command was intercepted, in which case the client has been replied to
 */
static bool handleInterceptedCommands(RedisRaftCtx *rr,
                                      RedisModuleCtx *ctx,
                                      RaftRedisCommandArray *cmds)
{
    RaftRedisCommand *cmd = cmds->commands[0];
    size_t len;
    const char *cmd_str = RedisModule_StringPtrLen(cmd->argv[0], &len);

    if (RR_PREDICATE(1135, "BRANCH", "redisraft/src/redisraft.c", 633, 5, (len == strlen("CLUSTER") && strncasecmp(cmd_str, "CLUSTER", len) == 0))) {
        ShardingHandleClusterCommand(rr, ctx, cmd);
        return true;
    }

    if (RR_PREDICATE(1136, "BRANCH", "redisraft/src/redisraft.c", 638, 5, (len == strlen("INFO") && strncasecmp(cmd_str, "INFO", len) == 0))) {
        handleInfoCommand(rr, ctx, cmd);
        return true;
    }

    if (RR_PREDICATE(1137, "BRANCH", "redisraft/src/redisraft.c", 643, 5, (len == strlen("MIGRATE") && strncasecmp(cmd_str, "MIGRATE", len) == 0))) {
        handleMigrateCommand(rr, ctx, cmd);
        return true;
    }

    if (RR_PREDICATE(1138, "BRANCH", "redisraft/src/redisraft.c", 648, 5, (len == strlen("ASKING") && strncasecmp(cmd_str, "ASKING", len) == 0))) {
        handleAsking(rr, ctx);
        return true;
    }

    if (RR_PREDICATE(1139, "BRANCH", "redisraft/src/redisraft.c", 653, 5, (len == strlen("CLIENT") && strncasecmp(cmd_str, "CLIENT", len) == 0))) {
        handleClientCommand(rr, ctx, cmd);
        return true;
    }

    return false;
}

/* NOTE: see comment in rediraft.h on ClientState->watched */
static void handleWatch(RedisRaftCtx *rr, RedisModuleCtx *ctx, RaftRedisCommandArray *cmds)
{
    if (RR_PREDICATE(1140, "BRANCH", "redisraft/src/redisraft.c", 664, 5, (cmds->size == 1))) {
        size_t cmd_len;
        const char *cmd = RedisModule_StringPtrLen(cmds->commands[0]->argv[0], &cmd_len);
        if (RR_PREDICATE(1141, "BRANCH", "redisraft/src/redisraft.c", 667, 9, (cmd_len == 5 && strncasecmp("WATCH", cmd, 5) == 0))) {
            ClientState *cs = ClientStateGet(rr, ctx);
            cs->watched = true;
        }
    }
}

static bool handleUnwatch(RedisRaftCtx *rr, RedisModuleCtx *ctx, RaftRedisCommandArray *cmds)
{
    if (RR_PREDICATE(1142, "BRANCH", "redisraft/src/redisraft.c", 676, 5, (cmds->len == 1))) {
        size_t cmd_len;
        if (RR_PREDICATE(1143, "BRANCH", "redisraft/src/redisraft.c", 678, 9, (cmds->commands[0]->argc > 0))) {
            const char *cmd = RedisModule_StringPtrLen(cmds->commands[0]->argv[0], &cmd_len);

            if (RR_PREDICATE(1144, "BRANCH", "redisraft/src/redisraft.c", 681, 13, (cmd_len == 7 && strncasecmp(cmd, "UNWATCH", 7) == 0))) {
                RaftReq *req = RaftReqInit(ctx, RR_END_SESSION);
                unsigned long long id = RedisModule_GetClientId(ctx);
                appendEndClientSession(rr, req, id, "UNWATCH");

                return true;
            }
        }
    }

    return false;
}

static void handleRedisCommandAppend(RedisRaftCtx *rr,
                                     RedisModuleCtx *ctx,
                                     RaftRedisCommandArray *cmds)
{
    /* Check that we're part of a bootstrapped cluster and not in the middle of
     * joining or loading data.
     */
    if (RR_PREDICATE(1145, "BRANCH", "redisraft/src/redisraft.c", 701, 5, (checkRaftState(rr, ctx) != RR_OK ||
        checkLeader(rr, ctx, cmds) != RR_OK))) {
        return;
    }

    /* Do not accept new commands until an entry from the current term is
     * applied. Applying the first entry will replay previous entries, so, it'll
     * advance the state machine to the latest state. It helps with:
     *
     * 1- If non-quorum reads are enabled, we might process a request before
     * replaying logs. The state machine might be in an older state. Reading
     * from it might look like going backward in time. Waiting for the state
     * machine to advance will provide a better user experience in this case.
     *
     * 2- As we know we've built the latest state machine, we'll have more
     * accurate info about memory usage for 'maxmemory' handling. */
    raft_term_t term = raft_get_current_term(rr->raft);
    if (RR_PREDICATE(1146, "BRANCH", "redisraft/src/redisraft.c", 718, 5, (term != rr->snapshot_info.last_applied_term))) {
        replyClusterDown(ctx);
        return;
    }

    /* Normally we can expect a single command in the request, unless it is a
     * MULTI/EXEC transaction in which case all queued commands are handled at
     * once.
     */
    unsigned int cmd_flags = CommandSpecTableGetAggregateFlags(rr->commands_spec_table, rr->subcommand_spec_tables, cmds, CMD_SPEC_WRITE);
    if (RR_PREDICATE(1147, "BRANCH", "redisraft/src/redisraft.c", 728, 5, (cmd_flags & CMD_SPEC_MULTI))) {
        /* if this is a MULTI, we aren't blocking */
        cmd_flags &= ~CMD_SPEC_BLOCKING;
    }
    cmds->cmd_flags = cmd_flags;

    if (RR_PREDICATE(1148, "BRANCH", "redisraft/src/redisraft.c", 734, 5, (cmd_flags & CMD_SPEC_UNSUPPORTED))) {
        RedisModule_ReplyWithError(ctx, "ERR not supported by RedisRaft");
        return;
    }

    /* dry run */
    for (int i = 0; i < cmds->len; i++) {
        RaftRedisCommand *cmd = cmds->commands[i];
        size_t cmdlen;
        const char *cmdstr = RedisModule_StringPtrLen(cmd->argv[0], &cmdlen);
        /* skip multi */
        if (RR_PREDICATE(1149, "BRANCH", "redisraft/src/redisraft.c", 745, 9, (i == 0 && cmdlen == 5 && !strncasecmp(cmdstr, "MULTI", 5)))) {
            continue;
        }

        enterRedisModuleCall();
        RedisModuleCallReply *reply = RedisModule_Call(ctx, cmdstr, "DCEMv", cmd->argv + 1, cmd->argc - 1);
        exitRedisModuleCall();
        if (RR_PREDICATE(1150, "BRANCH", "redisraft/src/redisraft.c", 752, 9, (reply != NULL))) {
            RedisModule_ReplyWithCallReply(ctx, reply);
            RedisModule_FreeCallReply(reply);
            return;
        }
    }

    handleWatch(rr, ctx, cmds);

    if (RR_PREDICATE(1151, "BRANCH", "redisraft/src/redisraft.c", 761, 5, (handleUnwatch(rr, ctx, cmds)))) {
        return;
    }

    if (RR_PREDICATE(1152, "BRANCH", "redisraft/src/redisraft.c", 765, 5, (cmd_flags & CMD_SPEC_SCRIPTS))) {
        RedisModuleString *user_name = RedisModule_GetCurrentUserName(ctx);
        RedisModuleUser *user = RedisModule_GetModuleUserFromUserName(user_name);
        cmds->acl = RedisModule_GetModuleUserACLString(user);
        RedisModule_FreeModuleUser(user);
        RedisModule_FreeString(ctx, user_name);
    }

    /* Handle the special case of read-only commands here: if quorum reads
     * are enabled schedule the request to be processed when we have a guarantee
     * we're still a leader. Otherwise, just process the reads. */
    if (RR_PREDICATE(1153, "BRANCH", "redisraft/src/redisraft.c", 776, 5, (cmd_flags & CMD_SPEC_READONLY && !(cmd_flags & CMD_SPEC_WRITE)))) {
        if (RR_PREDICATE(1154, "BRANCH", "redisraft/src/redisraft.c", 777, 9, (!rr->config.quorum_reads))) {
            RaftReq req = {.ctx = ctx};
            RaftExecuteCommandArray(rr, &req, cmds);
            return;
        }

        RaftReq *req = RaftReqInit(ctx, RR_REDISCOMMAND);
        RaftRedisCommandArrayMove(&req->r.redis.cmds, cmds);

        int rc = raft_recv_read_request(rr->raft, handleReadOnlyCommand, req);
        if (RR_PREDICATE(1155, "BRANCH", "redisraft/src/redisraft.c", 787, 9, (rc != 0))) {
            replyRaftError(ctx, NULL, rc);
            RaftReqFree(req);
        }
        return;
    }

    RaftReq *req;
    if (RR_PREDICATE(1156, "BRANCH", "redisraft/src/redisraft.c", 795, 5, (cmd_flags & CMD_SPEC_BLOCKING))) { /* protect against blocking commands in a MULTI above */
        long long timeout = 0;
        if (RR_PREDICATE(1157, "BRANCH", "redisraft/src/redisraft.c", 797, 9, (extractBlockingTimeout(ctx, cmds, &timeout) != RR_OK))) {
            return;
        }
        req = RaftReqInitBlocking(ctx, RR_REDISCOMMAND, timeout);
    } else {
        req = RaftReqInit(ctx, RR_REDISCOMMAND);
    }
    RaftRedisCommandArrayMove(&req->r.redis.cmds, cmds);

    raft_entry_t *entry = RaftRedisCommandArraySerialize(&req->r.redis.cmds);
    entry->id = rand();
    entry->session = RedisModule_GetClientId(ctx);
    entry->type = RAFT_LOGTYPE_NORMAL;

    int e = RedisRaftRecvEntry(rr, entry, req);
    if (RR_PREDICATE(1158, "BRANCH", "redisraft/src/redisraft.c", 812, 5, (e != 0))) {
        replyRaftError(req->ctx, NULL, e);
        RaftReqFree(req);
        return;
    }
    req->raft_idx = raft_get_current_idx(rr->raft);
}

static void handleRedisCommand(RedisRaftCtx *rr,
                               RedisModuleCtx *ctx, RaftRedisCommandArray *cmds)
{
    /* update cmds array with the client's saved "asking" state */
    cmds->asking = getAskingState(rr, ctx);
    setAskingState(rr, ctx, false);

    /* Handle intercepted commands. We do this also on non-leader nodes or if we
     * don't have a leader, so it's up to the commands to check these conditions
     * if they have to.
     */
    if (RR_PREDICATE(1159, "BRANCH", "redisraft/src/redisraft.c", 831, 5, (handleInterceptedCommands(rr, ctx, cmds)))) {
        return;
    }

    /* Check if MULTI/EXEC bundling is required. */
    if (RR_PREDICATE(1160, "BRANCH", "redisraft/src/redisraft.c", 836, 5, (MultiHandleCommand(rr, ctx, cmds)))) {
        return;
    }

    handleRedisCommandAppend(rr, ctx, cmds);
}

/* RAFT [Redis command to execute]
 *   Submit a Redis command to be appended to the Raft log and applied.
 *   The command blocks until it has been committed to the log by the majority
 *   and applied locally.
 * Reply:
 *   -NOCLUSTER ||
 *   -LOADING ||
 *   -CLUSTERDOWN ||
 *   -MOVED <slot> <addr>:<port> ||
 *   Any standard Redis reply, depending on the command.
 */
static int cmdRaft(RedisModuleCtx *ctx, RedisModuleString **argv, int argc)
{
    RedisRaftCtx *rr = &redis_raft;

    if (RR_PREDICATE(1161, "BRANCH", "redisraft/src/redisraft.c", 858, 5, (argc < 2))) {
        RedisModule_WrongArity(ctx);
        return REDISMODULE_OK;
    }

    RaftRedisCommandArray cmds = {0};
    RaftRedisCommand *cmd = RaftRedisCommandArrayExtend(&cmds);
    cmds.client_id = RedisModule_GetClientId(ctx);

    cmd->argc = argc - 1;
    cmd->argv = RedisModule_Alloc((argc - 1) * sizeof(RedisModuleString *));

    int i;
    for (i = 0; i < argc - 1; i++) {
        cmd->argv[i] = argv[i + 1];
        RedisModule_RetainString(ctx, cmd->argv[i]);
    }
    handleRedisCommand(rr, ctx, &cmds);
    RaftRedisCommandArrayFree(&cmds);

    return REDISMODULE_OK;
}

/* RAFT.ENTRY [Serialized Entry]
 *   Receive a serialized batch of Redis commands (like a Raft entry) and
 *   process them, as if received as individual RAFT commands.
 *
 *   This is used to simplify the proxying of MULTI/EXEC commands.
 * Reply:
 *   -MOVED <addr> ||
 *   Any standard Redis reply
 */
static int cmdRaftEntry(RedisModuleCtx *ctx, RedisModuleString **argv, int argc)
{
    if (RR_PREDICATE(1162, "BRANCH", "redisraft/src/redisraft.c", 892, 5, (argc != 2))) {
        RedisModule_WrongArity(ctx);
        return REDISMODULE_OK;
    }

    size_t data_len;
    const char *data = RedisModule_StringPtrLen(argv[1], &data_len);

    RaftRedisCommandArray cmds = {0};
    if (RR_PREDICATE(1163, "BRANCH", "redisraft/src/redisraft.c", 901, 5, (RaftRedisCommandArrayDeserialize(&cmds, data, data_len) != RR_OK))) {
        RedisModule_ReplyWithError(ctx, "ERR invalid argument");
        return REDISMODULE_OK;
    }

    handleRedisCommandAppend(&redis_raft, ctx, &cmds);
    RaftRedisCommandArrayFree(&cmds);
    return REDISMODULE_OK;
}

/* RAFT.AE [target_node_id] [src_node_id]
 *         [leader_id]:[term]:[prev_log_idx]:[prev_log_term]:[leader_commit]:[msg_id]
 *         [n_entries] [<term>:<id>:<session>:<type> <entry>]...
 *
 *   A leader request to append entries to the Raft log (per Raft paper).
 * Reply:
 *   -NOCLUSTER ||
 *   -LOADING ||
 *   *4
 *   :<term>
 *   :<success> (0 or 1)
 *   :<current_idx>
 *   :<msg_id>
 */
static int cmdRaftAppendEntries(RedisModuleCtx *ctx, RedisModuleString **argv, int argc)
{
    RedisRaftCtx *rr = &redis_raft;

    if (RR_PREDICATE(1164, "BRANCH", "redisraft/src/redisraft.c", 929, 5, (argc < 5))) {
        RedisModule_WrongArity(ctx);
        return REDISMODULE_OK;
    }

    if (RR_PREDICATE(1165, "BRANCH", "redisraft/src/redisraft.c", 934, 5, (checkRaftState(rr, ctx) == RR_ERROR))) {
        return REDISMODULE_OK;
    }

    int target_node_id;
    if (RR_PREDICATE(1166, "BRANCH", "redisraft/src/redisraft.c", 939, 5, (RedisModuleStringToInt(argv[1], &target_node_id) == REDISMODULE_ERR ||
        target_node_id != rr->config.id))) {
        RedisModule_ReplyWithError(ctx, "invalid or incorrect target node id");
        return REDISMODULE_OK;
    }

    long long n_entries;
    if (RR_PREDICATE(1167, "BRANCH", "redisraft/src/redisraft.c", 946, 5, (RedisModule_StringToLongLong(argv[4], &n_entries) != REDISMODULE_OK))) {
        RedisModule_ReplyWithError(ctx, "invalid n_entries value");
        return REDISMODULE_OK;
    }
    if (RR_PREDICATE(1168, "BRANCH", "redisraft/src/redisraft.c", 950, 5, (argc != 5 + 2 * n_entries))) {
        RedisModule_WrongArity(ctx);
        return REDISMODULE_OK;
    }

    raft_node_id_t src_node_id;
    if (RR_PREDICATE(1169, "BRANCH", "redisraft/src/redisraft.c", 956, 5, (RedisModuleStringToInt(argv[2], &src_node_id) == REDISMODULE_ERR))) {
        RedisModule_ReplyWithError(ctx, "invalid source node id");
        return REDISMODULE_OK;
    }

    raft_appendentries_req_t msg = {0};

    size_t tmplen;
    const char *tmpstr = RedisModule_StringPtrLen(argv[3], &tmplen);
    if (RR_PREDICATE(1170, "BRANCH", "redisraft/src/redisraft.c", 965, 5, (sscanf(tmpstr, "%d:%ld:%ld:%ld:%ld:%lu",
               &msg.leader_id,
               &msg.term,
               &msg.prev_log_idx,
               &msg.prev_log_term,
               &msg.leader_commit,
               &msg.msg_id) != 6))) {
        RedisModule_ReplyWithError(ctx, "invalid message");
        return REDISMODULE_OK;
    }

    msg.n_entries = (int) n_entries;
    if (RR_PREDICATE(1171, "BRANCH", "redisraft/src/redisraft.c", 977, 5, (n_entries > 0))) {
        msg.entries = RedisModule_Calloc(n_entries, sizeof(raft_entry_t));
    }

    for (int i = 0; i < n_entries; i++) {
        /* Create entry with payload */
        tmpstr = RedisModule_StringPtrLen(argv[6 + 2 * i], &tmplen);
        raft_entry_t *e = raft_entry_new(tmplen);
        memcpy(e->data, tmpstr, tmplen);

        /* Parse additional entry fields */
        tmpstr = RedisModule_StringPtrLen(argv[5 + 2 * i], &tmplen);
        if (RR_PREDICATE(1172, "BRANCH", "redisraft/src/redisraft.c", 989, 9, (sscanf(tmpstr, "%ld:%d:%llu:%d", &e->term, &e->id, &e->session, &e->type) != 4))) {
            RedisModule_ReplyWithError(ctx, "invalid entry");
            goto out;
        }
        msg.entries[i] = e;
    }

    rr->appendreq_received++;
    rr->appendreq_with_entry_received += (msg.n_entries > 0) ? 1 : 0;

    raft_appendentries_resp_t resp = {0};
    raft_node_t *node = raft_get_node(rr->raft, src_node_id);

    if (RR_PREDICATE(1173, "BRANCH", "redisraft/src/redisraft.c", 1002, 5, (raft_recv_appendentries(rr->raft, node, &msg, &resp) != 0))) {
        RedisModule_ReplyWithError(ctx, "ERR operation failed");
        goto out;
    }

    RedisModule_ReplyWithArray(ctx, 4);
    RedisModule_ReplyWithLongLong(ctx, resp.term);
    RedisModule_ReplyWithLongLong(ctx, resp.success);
    RedisModule_ReplyWithLongLong(ctx, resp.current_idx);
    RedisModule_ReplyWithLongLong(ctx, resp.msg_id);

out:
    if (RR_PREDICATE(1174, "BRANCH", "redisraft/src/redisraft.c", 1014, 5, (msg.n_entries > 0))) {
        for (int i = 0; i < msg.n_entries; i++) {
            raft_entry_t *e = msg.entries[i];
            if (RR_PREDICATE(1175, "BRANCH", "redisraft/src/redisraft.c", 1017, 13, (e))) {
                raft_entry_release(e);
            }
        }
        RedisModule_Free(msg.entries);
    }

    return REDISMODULE_OK;
}

/* RAFT.SNAPSHOT [target-node-id] [src_node_id]
 *               [term]:[leader_id]:[msg_id]:[snapshot_index]:[snapshot_term]:[chunk_offset]:[last_chunk]
 *               [chunk_data]
 *   Store the specified snapshot chunk (e.g. Raft paper's InstallSnapshot RPC).
 *
 *  Reply:
 *    -NOCLUSTER ||
 *    -LOADING ||
 *    *5
 *    :<term>
 *    :<msg_id>
 *    :<offset>
 *    :<success>
 *    :<last_chunk>
 */
static int cmdRaftSnapshot(RedisModuleCtx *ctx, RedisModuleString **argv, int argc)
{
    RedisRaftCtx *rr = &redis_raft;

    if (RR_PREDICATE(1176, "BRANCH", "redisraft/src/redisraft.c", 1046, 5, (argc != 5))) {
        RedisModule_WrongArity(ctx);
        return REDISMODULE_OK;
    }

    if (RR_PREDICATE(1177, "BRANCH", "redisraft/src/redisraft.c", 1051, 5, (checkRaftState(rr, ctx) == RR_ERROR))) {
        return REDISMODULE_OK;
    }

    int target_node_id;
    if (RR_PREDICATE(1178, "BRANCH", "redisraft/src/redisraft.c", 1056, 5, (RedisModuleStringToInt(argv[1], &target_node_id) != REDISMODULE_OK ||
        target_node_id != rr->config.id))) {

        RedisModule_ReplyWithError(ctx, "ERR invalid or incorrect target node id");
        return REDISMODULE_OK;
    }

    int src_node_id;
    if (RR_PREDICATE(1179, "BRANCH", "redisraft/src/redisraft.c", 1064, 5, (RedisModuleStringToInt(argv[2], &src_node_id) == REDISMODULE_ERR))) {
        RedisModule_ReplyWithError(ctx, "invalid source node id");
        return REDISMODULE_OK;
    }

    raft_snapshot_req_t req = {0};
    const char *tmpstr = RedisModule_StringPtrLen(argv[3], NULL);

    if (RR_PREDICATE(1180, "BRANCH", "redisraft/src/redisraft.c", 1072, 5, (sscanf(tmpstr, "%lu:%d:%lu:%lu:%lu:%llu:%d",
               &req.term,
               &req.leader_id,
               &req.msg_id,
               &req.snapshot_index,
               &req.snapshot_term,
               &req.chunk.offset,
               &req.chunk.last_chunk) != 7))) {
        RedisModule_ReplyWithError(ctx, "invalid message");
        return REDISMODULE_OK;
    }

    size_t len;
    void *data = (void *) RedisModule_StringPtrLen(argv[4], &len);

    req.chunk.data = data;
    req.chunk.len = len;

    raft_snapshot_resp_t resp = {0};
    raft_node_t *node = raft_get_node(rr->raft, (raft_node_id_t) src_node_id);

    rr->snapshotreq_received++;

    if (RR_PREDICATE(1181, "BRANCH", "redisraft/src/redisraft.c", 1095, 5, (raft_recv_snapshot(rr->raft, node, &req, &resp) != 0))) {
        RedisModule_ReplyWithError(ctx, "ERR operation failed");
        return REDISMODULE_OK;
    }

    RedisModule_ReplyWithArray(ctx, 5);
    RedisModule_ReplyWithLongLong(ctx, resp.term);
    RedisModule_ReplyWithLongLong(ctx, resp.msg_id);
    RedisModule_ReplyWithLongLong(ctx, resp.offset);
    RedisModule_ReplyWithLongLong(ctx, resp.success);
    RedisModule_ReplyWithLongLong(ctx, resp.last_chunk);

    return REDISMODULE_OK;
}

static void clusterInit(const char *cluster_id)
{
    RedisRaftCtx *rr = &redis_raft;

    /* Initialize dbid */
    memcpy(rr->snapshot_info.dbid, cluster_id, RAFT_DBID_LEN);
    rr->snapshot_info.dbid[RAFT_DBID_LEN] = '\0';

    /* This is the first node, so there are no used node ids yet */
    rr->snapshot_info.used_node_ids = NULL;

    /* If node id was not specified, make up one */
    if (RR_PREDICATE(1182, "BRANCH", "redisraft/src/redisraft.c", 1122, 5, (!rr->config.id))) {
        rr->config.id = makeRandomNodeId(rr);
    }

    MetadataSetClusterConfig(&rr->meta, rr->config.log_filename,
                             rr->snapshot_info.dbid, rr->config.id);

    int rc = LogCreate(&rr->log, rr->config.log_filename,
                       rr->snapshot_info.dbid, rr->config.id, 1, 0);
    if (RR_PREDICATE(1183, "BRANCH", "redisraft/src/redisraft.c", 1131, 5, (rc != RR_OK))) {
        PANIC("Failed to initialize Raft log");
    }

    RaftLibraryInit(rr, true);
    AddBasicLocalShardGroup(rr);

    LOG_NOTICE("Raft Cluster initialized, node id: %d, dbid: %s",
               rr->config.id, rr->snapshot_info.dbid);
}

static void clusterJoinCompleted(RaftReq *req)
{
    RedisRaftCtx *rr = &redis_raft;

    /* Initialize Raft log.  We delay this operation as we want to create the
     * log with the proper dbid which is only received now.
     */
    int rc = LogCreate(&rr->log, rr->config.log_filename,
                       rr->snapshot_info.dbid, rr->config.id,
                       rr->snapshot_info.last_applied_term,
                       rr->snapshot_info.last_applied_idx);
    if (RR_PREDICATE(1184, "BRANCH", "redisraft/src/redisraft.c", 1153, 5, (rc != RR_OK))) {
        PANIC("Failed to initialize Raft log");
    }

    MetadataSetClusterConfig(&rr->meta, rr->config.log_filename,
                             rr->snapshot_info.dbid, rr->config.id);

    AddBasicLocalShardGroup(rr);
    RaftLibraryInit(rr, false);

    RedisModule_ReplyWithSimpleString(req->ctx, "OK");
    RaftReqFree(req);
}

/* RAFT.CLUSTER INIT <id>
 *   Initializes a new Raft cluster.
 *   <id> is an optional 32 character string, if set, cluster will use it for the id
 * Reply:
 *   +OK [dbid]
 *
 * RAFT.CLUSTER JOIN [addr:port]
 *   Join an existing cluster.
 *   The operation is asynchronous and may take place/retry in the background.
 * Reply:
 *   +OK
 */
static int cmdRaftCluster(RedisModuleCtx *ctx, RedisModuleString **argv, int argc)
{
    RedisRaftCtx *rr = &redis_raft;

    if (RR_PREDICATE(1185, "BRANCH", "redisraft/src/redisraft.c", 1183, 5, (argc < 2))) {
        RedisModule_WrongArity(ctx);
        return REDISMODULE_OK;
    }

    if (RR_PREDICATE(1186, "BRANCH", "redisraft/src/redisraft.c", 1188, 5, (checkRaftUninitialized(rr, ctx) == RR_ERROR ||
        checkRaftNotLoading(rr, ctx) == RR_ERROR))) {
        return REDISMODULE_OK;
    }

    size_t cmd_len;
    const char *cmd = RedisModule_StringPtrLen(argv[1], &cmd_len);

    if (RR_PREDICATE(1187, "BRANCH", "redisraft/src/redisraft.c", 1196, 5, (!strncasecmp(cmd, "INIT", cmd_len)))) {
        if (RR_PREDICATE(1188, "BRANCH", "redisraft/src/redisraft.c", 1197, 9, (argc != 2 && argc != 3))) {
            RedisModule_WrongArity(ctx);
            return REDISMODULE_OK;
        }

        char cluster_id[RAFT_DBID_LEN];

        if (RR_PREDICATE(1189, "BRANCH", "redisraft/src/redisraft.c", 1204, 9, (argc == 2))) {
            RedisModule_GetRandomHexChars(cluster_id, RAFT_DBID_LEN);
        } else {
            size_t len;
            const char *reqId = RedisModule_StringPtrLen(argv[2], &len);
            if (RR_PREDICATE(1190, "BRANCH", "redisraft/src/redisraft.c", 1209, 13, (len != RAFT_DBID_LEN))) {
                LOG_WARNING("RAFT.CLUSTER failed; argv[2] cluster id is wrong (%ld instead of %d)", len, RAFT_DBID_LEN);
                RedisModule_ReplyWithError(ctx, "ERR invalid cluster message (cluster id length)");
                return REDISMODULE_OK;
            }
            memcpy(cluster_id, reqId, RAFT_DBID_LEN);
        }

        clusterInit(cluster_id);

        char reply[RAFT_DBID_LEN + 260];
        snprintf(reply, sizeof(reply) - 1, "OK %s", rr->snapshot_info.dbid);

        RedisModule_ReplyWithSimpleString(ctx, reply);
    } else if (RR_PREDICATE(1191, "BRANCH", "redisraft/src/redisraft.c", 1223, 12, (!strncasecmp(cmd, "JOIN", cmd_len)))) {
        if (RR_PREDICATE(1192, "BRANCH", "redisraft/src/redisraft.c", 1224, 9, (argc < 3))) {
            RedisModule_WrongArity(ctx);
            return REDISMODULE_OK;
        }

        NodeAddrListElement *addrs = NULL;

        for (int i = 2; i < argc; i++) {
            NodeAddr addr;
            if (RR_PREDICATE(1193, "BRANCH", "redisraft/src/redisraft.c", 1233, 13, (getNodeAddrFromArg(ctx, argv[i], &addr) == RR_ERROR))) {
                /* Error already produced */
                return REDISMODULE_OK;
            }
            NodeAddrListAddElement(&addrs, &addr);
        }

        RaftReq *req = RaftReqInit(ctx, RR_CLUSTER_JOIN);
        JoinCluster(rr, addrs, req, clusterJoinCompleted);

        NodeAddrListFree(addrs);
        rr->state = REDIS_RAFT_JOINING;
    } else {
        RedisModule_ReplyWithError(ctx, "RAFT.CLUSTER supports INIT / JOIN only");
    }

    return REDISMODULE_OK;
}

/* RAFT.SHARDGROUP GET
 *   Returns the current cluster's local shard group configuration, in a format
 *   that is compatible with RAFT.SHARDGROUP ADD.
 * Reply:
 *   [start-slot] [end-slot] [node-id node-addr] [node-id node-addr...]
 *
 * RAFT.SHARDGROUP ADD [shardgroup id] [num_slots] [num_nodes] ([start slot] [end slot] [slot type])* ([node-uid node-addr:node-port])*
 *   Adds a new shard group configuration.
 * Reply:
 *   +OK
 *
 * RAFT.SHARDGROUP REPLACE [num shardgroups] ([shardgroup id] [num_slots] [num_nodes] ([start slot] [end slot] [slot type] [migration session key])* ([node-uid] [node-addr:node-port])*)*
 *   Replaces all the external shardgroups with the external shardgroups listed here.  ignores the shardgroup set that is the local cluster
 * Reply:
 *   +OK
 *
 * RAFT.SHARDGROUP LINK [node-addr:port]
 *   Link cluster with a new remote shardgroup.
 * Reply:
 *   +OK
 *   -ERR error description
 */
static int cmdRaftShardGroup(RedisModuleCtx *ctx, RedisModuleString **argv, int argc)
{
    RedisRaftCtx *rr = &redis_raft;

    if (RR_PREDICATE(1194, "BRANCH", "redisraft/src/redisraft.c", 1278, 5, (argc < 2))) {
        RedisModule_WrongArity(ctx);
        return REDISMODULE_OK;
    }

    if (RR_PREDICATE(1195, "BRANCH", "redisraft/src/redisraft.c", 1283, 5, (!rr->config.sharding))) {
        RedisModule_ReplyWithError(ctx, "ERR RedisRaft sharding not enabled");
        return REDISMODULE_OK;
    }

    if (RR_PREDICATE(1196, "BRANCH", "redisraft/src/redisraft.c", 1288, 5, (checkRaftState(rr, ctx) != RR_OK ||
        checkLeader(rr, ctx, NULL) != RR_OK))) {
        return REDISMODULE_OK;
    }

    size_t cmd_len;
    const char *cmd = RedisModule_StringPtrLen(argv[1], &cmd_len);

    if (RR_PREDICATE(1197, "BRANCH", "redisraft/src/redisraft.c", 1296, 5, (!strncasecmp(cmd, "GET", cmd_len)))) {
        ShardGroupGet(rr, ctx);
        return REDISMODULE_OK;
    } else if (RR_PREDICATE(1198, "BRANCH", "redisraft/src/redisraft.c", 1299, 12, (!strncasecmp(cmd, "ADD", cmd_len)))) {
        if (RR_PREDICATE(1199, "BRANCH", "redisraft/src/redisraft.c", 1300, 9, (argc < 4))) {
            RedisModule_WrongArity(ctx);
            return REDISMODULE_OK;
        }

        ShardGroupAdd(rr, ctx, argv, argc);
        return REDISMODULE_OK;
    } else if (RR_PREDICATE(1200, "BRANCH", "redisraft/src/redisraft.c", 1307, 12, (!strncasecmp(cmd, "REPLACE", cmd_len)))) {
        if (RR_PREDICATE(1201, "BRANCH", "redisraft/src/redisraft.c", 1308, 9, (argc < 4))) {
            RedisModule_WrongArity(ctx);
            return REDISMODULE_OK;
        }

        ShardGroupReplace(rr, ctx, argv, argc);
        return REDISMODULE_OK;
    } else if (RR_PREDICATE(1202, "BRANCH", "redisraft/src/redisraft.c", 1315, 12, (!strncasecmp(cmd, "LINK", cmd_len)))) {
        if (RR_PREDICATE(1203, "BRANCH", "redisraft/src/redisraft.c", 1316, 9, (argc != 3))) {
            RedisModule_WrongArity(ctx);
            return REDISMODULE_OK;
        }

        ShardGroupLink(rr, ctx, argv, argc);
        return REDISMODULE_OK;
    } else {
        RedisModule_ReplyWithError(ctx, "RAFT.SHARDGROUP supports GET/ADD/REPLACE/LINK only");
        return REDISMODULE_OK;
    }
}

/* RAFT.DEBUG COMPACT [async]
 *     Initiate the snapshot.
 *     If [async] is non-zero, snapshot will be triggered and client will get
 *        the reply without waiting the snapshot result.
 * Reply:
 *   +OK
 *
 * RAFT.DEBUG NODECFG <node_id> <"{+voting|-voting|+active|-active}*">
 *     Set/unset voting/active node configuration flags
 * Reply:
 *    +OK
 *
 * RAFT.DEBUG USED_NODE_IDS
 *     return an array of used node ids
 * Reply:
 *    An array of used node ids
 *
 * RAFT.DEBUG EXEC [Redis command to execute]+
 *     Execute Redis commands locally (commands do not go through Raft interception)
 * Reply:
 *     Any standard Redis reply, depending on the commands.
 *
 * RAFT.DEBUG COMMANDSPEC <command>
 *     Returns the flags associated with this command in the commandspec dict
 */
static int cmdRaftDebug(RedisModuleCtx *ctx, RedisModuleString **argv, int argc)
{
    RedisRaftCtx *rr = &redis_raft;

    if (RR_PREDICATE(1204, "BRANCH", "redisraft/src/redisraft.c", 1358, 5, (argc < 2))) {
        RedisModule_WrongArity(ctx);
        return REDISMODULE_OK;
    }

    size_t cmdlen;
    const char *cmdstr = RedisModule_StringPtrLen(argv[1], &cmdlen);
    char cmd[cmdlen + 1];

    memcpy(cmd, cmdstr, cmdlen);
    cmd[cmdlen] = '\0';

    if (RR_PREDICATE(1205, "BRANCH", "redisraft/src/redisraft.c", 1370, 5, (!strncasecmp(cmd, "compact", cmdlen)))) {
        long long async = 0;

        if (RR_PREDICATE(1206, "BRANCH", "redisraft/src/redisraft.c", 1373, 9, (argc > 2))) {
            if (RR_PREDICATE(1207, "BRANCH", "redisraft/src/redisraft.c", 1374, 13, (RedisModule_StringToLongLong(argv[2], &async) != REDISMODULE_OK))) {
                RedisModule_ReplyWithError(ctx, "ERR invalid compact async value");
                return REDISMODULE_OK;
            }
        }

        if (RR_PREDICATE(1208, "BRANCH", "redisraft/src/redisraft.c", 1380, 9, (checkRaftState(rr, ctx) != RR_OK))) {
            return REDISMODULE_OK;
        }

        if (RR_PREDICATE(1209, "BRANCH", "redisraft/src/redisraft.c", 1384, 9, (LogCompactionBegin(&rr->log) != RR_OK))) {
            RedisModule_ReplyWithError(ctx, "ERR failed to begin compaction");
            return REDISMODULE_OK;
        }

        if (RR_PREDICATE(1210, "BRANCH", "redisraft/src/redisraft.c", 1389, 9, (async))) {
            RedisModule_ReplyWithSimpleString(ctx, "OK");
            return REDISMODULE_OK;
        }

        rr->debug_req = RaftReqInit(ctx, RR_DEBUG);
    } else if (RR_PREDICATE(1211, "BRANCH", "redisraft/src/redisraft.c", 1395, 12, (!strncasecmp(cmd, "nodecfg", cmdlen)))) {
        if (RR_PREDICATE(1212, "BRANCH", "redisraft/src/redisraft.c", 1396, 9, (argc != 4))) {
            RedisModule_WrongArity(ctx);
            return REDISMODULE_OK;
        }

        long long node_id;
        if (RR_PREDICATE(1213, "BRANCH", "redisraft/src/redisraft.c", 1402, 9, (RedisModule_StringToLongLong(argv[2], &node_id) != REDISMODULE_OK))) {
            RedisModule_ReplyWithError(ctx, "ERR invalid node id");
            return REDISMODULE_OK;
        }

        raft_node_t *node = raft_get_node(rr->raft, (raft_node_id_t) node_id);
        if (RR_PREDICATE(1214, "BRANCH", "redisraft/src/redisraft.c", 1408, 9, (!node))) {
            RedisModule_ReplyWithError(ctx, "ERR node does not exist");
            return REDISMODULE_OK;
        }

        size_t slen;
        const char *str = RedisModule_StringPtrLen(argv[3], &slen);

        char *cfg = RedisModule_Alloc(slen + 1);
        memcpy(cfg, str, slen);
        cfg[slen] = '\0';

        char *saveptr = NULL;
        char *tok;

        tok = strtok_r(cfg, " ", &saveptr);
        while (RR_PREDICATE(1215, "WHILE", "redisraft/src/redisraft.c", 1424, 9, (tok != NULL))) {
            if (RR_PREDICATE(1216, "BRANCH", "redisraft/src/redisraft.c", 1425, 13, (!strcasecmp(tok, "+voting")))) {
                raft_node_set_voting(node, 1);
                raft_node_set_voting_committed(node, 1);
            } else if (RR_PREDICATE(1217, "BRANCH", "redisraft/src/redisraft.c", 1428, 20, (!strcasecmp(tok, "-voting")))) {
                raft_node_set_voting(node, 0);
                raft_node_set_voting_committed(node, 0);
            } else if (RR_PREDICATE(1218, "BRANCH", "redisraft/src/redisraft.c", 1431, 20, (!strcasecmp(tok, "+active")))) {
                raft_node_set_active(node, 1);
            } else if (RR_PREDICATE(1219, "BRANCH", "redisraft/src/redisraft.c", 1433, 20, (!strcasecmp(tok, "-active")))) {
                raft_node_set_active(node, 0);
            } else {
                RedisModule_ReplyWithError(ctx, "ERR invalid nodecfg option");
                RedisModule_Free(cfg);
                return REDISMODULE_OK;
            }
            tok = strtok_r(NULL, " ", &saveptr);
        }

        RedisModule_Free(cfg);
        RedisModule_ReplyWithSimpleString(ctx, "OK");
    } else if (RR_PREDICATE(1220, "BRANCH", "redisraft/src/redisraft.c", 1445, 12, (!strncasecmp(cmd, "used_node_ids", cmdlen)))) {
        RedisModule_ReplyWithArray(ctx, REDISMODULE_POSTPONED_ARRAY_LEN);

        int len = 0;
        NodeIdEntry *e;

        for (e = rr->snapshot_info.used_node_ids; e != NULL; e = e->next) {
            RedisModule_ReplyWithLongLong(ctx, e->id);
            len++;
        }

        RedisModule_ReplySetArrayLength(ctx, len);
    } else if (RR_PREDICATE(1221, "BRANCH", "redisraft/src/redisraft.c", 1457, 12, (!strncasecmp(cmd, "exec", cmdlen) && argc > 3))) {
        RedisModuleCallReply *reply;

        const char *exec_cmd = RedisModule_StringPtrLen(argv[2], NULL);

        enterRedisModuleCall();
        reply = RedisModule_Call(ctx, exec_cmd, "v", &argv[3], argc - 3);
        exitRedisModuleCall();

        if (RR_PREDICATE(1222, "BRANCH", "redisraft/src/redisraft.c", 1466, 9, (!reply))) {
            RedisModule_ReplyWithError(ctx, "Bad command or failed to execute");
        } else {
            RedisModule_ReplyWithCallReply(ctx, reply);
            RedisModule_FreeCallReply(reply);
        }
    } else if (RR_PREDICATE(1223, "BRANCH", "redisraft/src/redisraft.c", 1472, 12, (!strncasecmp(cmd, "commandspec", cmdlen) && argc == 3))) {
        int flags = CommandSpecTableGetFlags(redis_raft.commands_spec_table, redis_raft.subcommand_spec_tables, argv[2],
                                             NULL);
        if (RR_PREDICATE(1224, "BRANCH", "redisraft/src/redisraft.c", 1475, 9, (flags == -1))) {
            RedisModule_ReplyWithError(ctx, "ERR unknown command");
        } else {
            RedisModule_ReplyWithLongLong(ctx, flags);
        }
        return REDISMODULE_OK;
    } else {
        RedisModule_ReplyWithError(ctx, "ERR invalid debug subcommand");
    }

    return REDISMODULE_OK;
}

/* RAFT.NODESHUTDOWN [nodeid]
 *
 *    Shutdown the node.
 *
 *    When the leader appends removal entry of a follower, the leader will stop
 *    replicating entries to that follower immediately. (In raft, config changes
 *    take effect on append). The follower will never receive its own removal
 *    entry, and it will not realize that it has been removed. RAFT.NODESHUTDOWN
 *    is a best-effort message that is sent by the leader to the removed node
 *    to indicate this config change.
 */
static int cmdRaftNodeShutdown(RedisModuleCtx *ctx,
                               RedisModuleString **argv, int argc)
{
    RedisRaftCtx *rr = &redis_raft;

    if (RR_PREDICATE(1225, "BRANCH", "redisraft/src/redisraft.c", 1504, 5, (argc != 2))) {
        RedisModule_WrongArity(ctx);
        return REDISMODULE_OK;
    }

    long long node_id;
    if (RR_PREDICATE(1226, "BRANCH", "redisraft/src/redisraft.c", 1510, 5, (RedisModule_StringToLongLong(argv[1], &node_id) != REDISMODULE_OK ||
        node_id != rr->config.id))) {
        RedisModule_ReplyWithError(ctx, "invalid node id");
        return REDISMODULE_OK;
    }

    shutdownAfterRemoval(rr);
    return REDISMODULE_OK;
}

static int cmdRaftSort(RedisModuleCtx *ctx,
                       RedisModuleString **argv, int argc)
{
    if (RR_PREDICATE(1227, "BRANCH", "redisraft/src/redisraft.c", 1523, 5, (argc < 2))) {
        RedisModule_WrongArity(ctx);
        return REDISMODULE_OK;
    }

    argv++;
    argc--;

    handleSort(ctx, argv, argc);

    return REDISMODULE_OK;
}

static int cmdRaftRandom(RedisModuleCtx *ctx,
                         RedisModuleString **argv, int argc)
{
    RedisModule_ReplyWithError(ctx, "Cannot run a command with random results in this context");

    return REDISMODULE_OK;
}

static bool allowSubscribe(RedisRaftCtx *rr)
{
    /* Allow subscription only if we are the leader and the log replay is
     * completed. Otherwise, if PUBLISH messages are in a multi or lua script,
     * subscribers can receive it while we are replaying the log entries. */
    if (RR_PREDICATE(1228, "BRANCH", "redisraft/src/redisraft.c", 1549, 5, (rr->state != REDIS_RAFT_UP ||
        !raft_is_leader(rr->raft) ||
        raft_get_last_applied_term(rr->raft) != raft_get_current_term(rr->raft)))) {
        return false;
    }

    return true;
}

static int cmdRaftRejectSubscribe(RedisModuleCtx *ctx, RedisModuleString **argv,
                                  int argc)
{
    (void) argv;
    (void) argc;

    RedisRaftCtx *rr = &redis_raft;

    if (RR_PREDICATE(1229, "BRANCH", "redisraft/src/redisraft.c", 1566, 5, (checkRaftState(rr, ctx) != RR_OK ||
        checkLeader(rr, ctx, NULL) != RR_OK))) {
        return REDISMODULE_OK;
    }

    /* If we reach here, it means log replay isn't completed yet. */
    replyClusterDown(ctx);
    return REDISMODULE_OK;
}

static int cmdRaftScan(RedisModuleCtx *ctx, RedisModuleString **argv, int argc)
{
    RedisRaftCtx *rr = &redis_raft;

    if (RR_PREDICATE(1230, "BRANCH", "redisraft/src/redisraft.c", 1580, 5, (argc < 3))) {
        RedisModule_WrongArity(ctx);
        return REDISMODULE_OK;
    }

    char cursor[32] = {0};
    char slots[REDIS_RAFT_HASH_SLOTS] = {0};
    char *slot_str;

    size_t str_len;
    const char *str = RedisModule_StringPtrLen(argv[1], &str_len);
    strncpy(cursor, str, str_len);

    str = RedisModule_StringPtrLen(argv[2], &str_len);
    slot_str = RedisModule_Alloc(str_len + 1);
    strncpy(slot_str, str, str_len);
    slot_str[str_len] = '\0';

    int ret = parseHashSlots(slots, slot_str);
    RedisModule_Free(slot_str);
    if (RR_PREDICATE(1231, "BRANCH", "redisraft/src/redisraft.c", 1600, 5, (ret != RR_OK))) {
        RedisModule_ReplyWithError(ctx, "ERR couldn't parse slots");
        return REDISMODULE_OK;
    }

    RedisModuleCallReply *reply;
    if (RR_PREDICATE(1232, "BRANCH", "redisraft/src/redisraft.c", 1606, 5, (!(reply = RedisModule_Call(ctx, "scan", "ccl", cursor, "count", rr->config.scan_size))))) {
        RedisModule_ReplyWithError(ctx, "ERR scan failed");
        return REDISMODULE_OK;
    }

    if (RR_PREDICATE(1233, "BRANCH", "redisraft/src/redisraft.c", 1611, 5, (RedisModule_CallReplyType(reply) != REDISMODULE_REPLY_ARRAY))) {
        RedisModule_ReplyWithError(ctx, "ERR scan returned unexpected reply type");
        goto exit;
    }

    if (RR_PREDICATE(1234, "BRANCH", "redisraft/src/redisraft.c", 1616, 5, (RedisModule_CallReplyLength(reply) != 2))) {
        RedisModule_ReplyWithError(ctx, "ERR scan returned unexpected array length");
        goto exit;
    }

    RedisModuleCallReply *rCursor = RedisModule_CallReplyArrayElement(reply, 0);
    if (RR_PREDICATE(1235, "BRANCH", "redisraft/src/redisraft.c", 1622, 5, (RedisModule_CallReplyType(rCursor) != REDISMODULE_REPLY_STRING))) {
        RedisModule_ReplyWithError(ctx, "ERR scan returned unexpected type for cursor");
        goto exit;
    }

    RedisModuleCallReply *list = RedisModule_CallReplyArrayElement(reply, 1);
    if (RR_PREDICATE(1236, "BRANCH", "redisraft/src/redisraft.c", 1628, 5, (RedisModule_CallReplyType(list) != REDISMODULE_REPLY_ARRAY))) {
        RedisModule_ReplyWithError(ctx, "ERR scan returned unexpected type for key list");
        goto exit;
    }

    for (size_t i = 0; i < RedisModule_CallReplyLength(list); i++) {
        if (RR_PREDICATE(1237, "BRANCH", "redisraft/src/redisraft.c", 1634, 9, (RedisModule_CallReplyType(RedisModule_CallReplyArrayElement(list, i)) != REDISMODULE_REPLY_STRING))) {
            RedisModule_ReplyWithError(ctx, "ERR scan returned unexpected type for a key");
            goto exit;
        }
    }

    RedisModule_ReplyWithArray(ctx, 2);
    RedisModule_ReplyWithCallReply(ctx, rCursor);
    RedisModule_ReplyWithArray(ctx, REDISMODULE_POSTPONED_LEN);
    long count = 0;
    for (size_t i = 0; i < RedisModule_CallReplyLength(list); i++) {
        RedisModuleCallReply *key = RedisModule_CallReplyArrayElement(list, i);
        str = RedisModule_CallReplyStringPtr(key, &str_len);
        unsigned int slot = keyHashSlot(str, str_len);
        if (RR_PREDICATE(1238, "BRANCH", "redisraft/src/redisraft.c", 1648, 9, (slots[slot]))) {
            count++;
            RedisModule_ReplyWithArray(ctx, 2);
            RedisModule_ReplyWithCallReply(ctx, key);
            RedisModule_ReplyWithLongLong(ctx, slot);
        }
    }
    RedisModule_ReplySetArrayLength(ctx, count);

exit:
    RedisModule_FreeCallReply(reply);
    return REDISMODULE_OK;
}

void handleClientEvent(RedisModuleCtx *ctx, RedisModuleEvent eid,
                       uint64_t subevent, void *data)
{
    (void) ctx;

    RedisRaftCtx *rr = &redis_raft;
    RedisModuleClientInfo *ci = data;

    if (RR_PREDICATE(1239, "BRANCH", "redisraft/src/redisraft.c", 1670, 5, (eid.id == REDISMODULE_EVENT_CLIENT_CHANGE))) {
        switch (subevent) {
            case REDISMODULE_SUBEVENT_CLIENT_CHANGE_DISCONNECTED: {
                ClientState *cs = ClientStateGetById(rr, ci->id);
                /* NOTE: see comment in rediraft.h on ClientState->watched
                 *
                 * We only send the disconnect log entry if this client used
                 * sessions
                 *
                 * We can only append if we are leader, if we're not leader anymore,
                 * then this would have already been cleaned up.
                 */
                if (RR_PREDICATE(1240, "BRANCH", "redisraft/src/redisraft.c", 1682, 17, (cs && rr->raft && raft_is_leader(rr->raft)))) {
                    if (RR_PREDICATE(1241, "BRANCH", "redisraft/src/redisraft.c", 1683, 21, (cs->watched))) {
                        appendEndClientSession(rr, NULL, ci->id, "disconnect");
                    }
                    if (RR_PREDICATE(1242, "BRANCH", "redisraft/src/redisraft.c", 1686, 21, (cs->blocked_req))) {
                        raft_entry_t *entry = RaftRedisSerializeTimeout(cs->blocked_req->raft_idx, false);
                        raft_recv_entry(rr->raft, entry, NULL);
                        raft_entry_release(entry);
                    }
                }
                ClientStateFree(rr, ci->id);
            } break;

            case REDISMODULE_SUBEVENT_CLIENT_CHANGE_CONNECTED: {
                ClientStateAlloc(rr, ci->id);
            } break;
        }
    }
}

/* Command filter callback that intercepts normal Redis commands and prefixes them
 * with a RAFT command prefix in order to divert them to execute inside RedisRaft.
 */
static void interceptRedisCommands(RedisModuleCommandFilterCtx *filter)
{
    RedisRaftCtx *rr = &redis_raft;
    RedisModuleString *s, *subcmd = NULL;
    RedisModuleString *cmd = RedisModule_CommandFilterArgGet(filter, 0);

    if (RR_PREDICATE(1243, "BRANCH", "redisraft/src/redisraft.c", 1711, 5, (RedisModule_CommandFilterArgsCount(filter) > 1))) {
        subcmd = RedisModule_CommandFilterArgGet(filter, 1);
    }

    if (RR_PREDICATE(1244, "BRANCH", "redisraft/src/redisraft.c", 1715, 5, (checkInRedisModuleCall()))) {
        /* if we are running a command in lua that has to be sorted to be deterministic across all nodes */
        if (RR_PREDICATE(1245, "BRANCH", "redisraft/src/redisraft.c", 1717, 9, (rr->entered_eval))) {
            int flags;
            if (RR_PREDICATE(1246, "BRANCH", "redisraft/src/redisraft.c", 1719, 13, ((flags = CommandSpecTableGetFlags(rr->commands_spec_table, rr->subcommand_spec_tables, cmd, subcmd)) != -1))) {
                if (RR_PREDICATE(1247, "BRANCH", "redisraft/src/redisraft.c", 1720, 17, (flags & CMD_SPEC_SORT_REPLY))) {
                    s = RedisModule_CreateString(NULL, "RAFT._SORT_REPLY", 16);
                    RedisModule_CommandFilterArgInsert(filter, 0, s);
                } else if (RR_PREDICATE(1248, "BRANCH", "redisraft/src/redisraft.c", 1723, 24, (flags & CMD_SPEC_RANDOM))) {
                    s = RedisModule_CreateString(NULL, "RAFT._REJECT_RANDOM_COMMAND", 27);
                    RedisModule_CommandFilterArgInsert(filter, 0, s);
                }
            }
        }

        return;
    }

    int flags = CommandSpecTableGetFlags(rr->commands_spec_table, rr->subcommand_spec_tables, cmd, subcmd);
    if (RR_PREDICATE(1249, "BRANCH", "redisraft/src/redisraft.c", 1734, 5, (flags != -1 && (flags & CMD_SPEC_DONT_INTERCEPT))))
        return;

    size_t len;
    const char *str = RedisModule_StringPtrLen(cmd, &len);

    if (RR_PREDICATE(1250, "BRANCH", "redisraft/src/redisraft.c", 1740, 5, ((len == 9 && strncasecmp(str, "SUBSCRIBE", len) == 0) ||
        (len == 10 && strncasecmp(str, "SSUBSCRIBE", len) == 0) ||
        (len == 10 && strncasecmp(str, "PSUBSCRIBE", len) == 0)))) {

        if (RR_PREDICATE(1251, "BRANCH", "redisraft/src/redisraft.c", 1744, 9, (!allowSubscribe(rr)))) {
            s = RedisModule_CreateString(NULL, "RAFT._REJECT_SUBSCRIBE", 22);
            RedisModule_CommandFilterArgInsert(filter, 0, s);
        }
        return;
    }

    /* Prepend RAFT to the original command */
    RedisModuleString *raft_str = RedisModule_CreateString(NULL, "RAFT", 4);
    RedisModule_CommandFilterArgInsert(filter, 0, raft_str);
}

/* Callback from Redis event loop */
static void beforeSleep(RedisModuleCtx *ctx, RedisModuleEvent eid,
                        uint64_t subevent, void *data)
{
    if (RR_PREDICATE(1252, "BRANCH", "redisraft/src/redisraft.c", 1760, 5, (subevent == REDISMODULE_SUBEVENT_EVENTLOOP_BEFORE_SLEEP))) {
        handleBeforeSleep(&redis_raft);
    }
}

static void handleInfo(RedisModuleInfoCtx *ctx, int for_crash_report)
{
    (void) for_crash_report;

    RedisRaftCtx *rr = &redis_raft;

    RedisModule_InfoAddSection(ctx, "version");
    RedisModule_InfoAddFieldCString(ctx, "version", REDISRAFT_VERSION);
    RedisModule_InfoAddFieldCString(ctx, "git_sha1", REDISRAFT_GIT_SHA1);

    RedisModule_InfoAddSection(ctx, "general");
    RedisModule_InfoAddFieldCString(ctx, "dbid", rr->snapshot_info.dbid);
    RedisModule_InfoAddFieldLongLong(ctx, "node_id", rr->config.id);
    RedisModule_InfoAddFieldCString(ctx, "state", getStateStr(rr));
    RedisModule_InfoAddFieldCString(ctx, "role", rr->raft ? raft_get_state_str(rr->raft) : "(none)");

    char *voting = "-";
    if (RR_PREDICATE(1253, "BRANCH", "redisraft/src/redisraft.c", 1782, 5, (rr->raft))) {
        voting = raft_node_is_voting(raft_get_my_node(rr->raft)) ? "yes" : "no";
    }
    RedisModule_InfoAddFieldCString(ctx, "is_voting", voting);
    RedisModule_InfoAddFieldLongLong(ctx, "voted_for", rr->raft ? raft_get_voted_for(rr->raft) : -1);
    RedisModule_InfoAddFieldLongLong(ctx, "leader_id", rr->raft ? raft_get_leader_id(rr->raft) : -1);
    RedisModule_InfoAddFieldLongLong(ctx, "current_term", rr->raft ? raft_get_current_term(rr->raft) : 0);
    RedisModule_InfoAddFieldLongLong(ctx, "num_nodes", rr->raft ? raft_get_num_nodes(rr->raft) : 0);
    RedisModule_InfoAddFieldLongLong(ctx, "num_voting_nodes", rr->raft ? raft_get_num_voting_nodes(rr->raft) : 0);

    long long now = RedisModule_Milliseconds();
    int num_nodes = rr->raft ? raft_get_num_nodes(rr->raft) : 0;
    for (int i = 0; i < num_nodes; i++) {
        raft_node_t *rn = raft_get_node_from_idx(rr->raft, i);
        Node *n = raft_node_get_udata(rn);
        if (RR_PREDICATE(1254, "BRANCH", "redisraft/src/redisraft.c", 1797, 9, (!n))) {
            continue;
        }

        char name[32];
        snprintf(name, sizeof(name), "node%d", i);

        RedisModule_InfoBeginDictField(ctx, name);
        RedisModule_InfoAddFieldLongLong(ctx, "id", n->id);
        RedisModule_InfoAddFieldCString(ctx, "state", ConnGetStateStr(n->conn));
        RedisModule_InfoAddFieldCString(ctx, "voting", raft_node_is_voting(rn) ? "yes" : "no");
        RedisModule_InfoAddFieldCString(ctx, "addr", n->addr.host);
        RedisModule_InfoAddFieldULongLong(ctx, "port", n->addr.port);

        long long int last = -1;
        if (RR_PREDICATE(1255, "BRANCH", "redisraft/src/redisraft.c", 1812, 9, (n->conn->last_connected_time))) {
            last = (now - n->conn->last_connected_time) / 1000;
        }
        RedisModule_InfoAddFieldLongLong(ctx, "last_conn_secs", last);

        RedisModule_InfoAddFieldULongLong(ctx, "conn_errors", n->conn->connect_errors);
        RedisModule_InfoAddFieldULongLong(ctx, "conn_oks", n->conn->connect_oks);
        RedisModule_InfoEndDictField(ctx);
    }

    RedisModule_InfoAddSection(ctx, "log");
    RedisModule_InfoAddFieldLongLong(ctx, "log_entries", rr->raft ? raft_get_log_count(rr->raft) : 0);
    RedisModule_InfoAddFieldLongLong(ctx, "current_index", rr->raft ? raft_get_current_idx(rr->raft) : 0);
    RedisModule_InfoAddFieldLongLong(ctx, "commit_index", rr->raft ? raft_get_commit_idx(rr->raft) : 0);
    RedisModule_InfoAddFieldLongLong(ctx, "last_applied_index", rr->raft ? raft_get_last_applied_idx(rr->raft) : 0);
    RedisModule_InfoAddFieldULongLong(ctx, "file_size", LogFileSize(&rr->log));
    RedisModule_InfoAddFieldULongLong(ctx, "cache_memory_size", rr->logcache ? rr->logcache->entries_memsize : 0);
    RedisModule_InfoAddFieldLongLong(ctx, "cache_entries", rr->logcache ? rr->logcache->len : 0);
    RedisModule_InfoAddFieldULongLong(ctx, "client_attached_entries", rr->client_attached_entries);
    RedisModule_InfoAddFieldULongLong(ctx, "fsync_count", rr->log.fsync_count);
    RedisModule_InfoAddFieldULongLong(ctx, "fsync_max_microseconds", rr->log.fsync_max);
    int num_entries = rr->raft ? raft_get_log_count(rr->raft) : 0;
    for (int i = 0; i < num_entries; i++ ) {
        raft_entry_t *entry = LogGet(&rr->log, i);
        if (RR_PREDICATE(1256, "BRANCH", "redisraft/src/redisraft.c", 1836, 9, (entry == NULL))) {
            continue;
        }
        char name[32];
        snprintf(name, sizeof(name), "entry%d", i);

        RedisModule_InfoBeginDictField(ctx, name);
        RedisModule_InfoAddFieldLongLong(ctx, "term", entry->term);
        RedisModule_InfoAddFieldLongLong(ctx, "id", (long) entry->id);
        RedisModule_InfoAddFieldLongLong(ctx, "data_len", entry->data_len);
        RedisModule_InfoEndDictField(ctx);
    }

    uint64_t avg = 0;
    if (RR_PREDICATE(1257, "BRANCH", "redisraft/src/redisraft.c", 1850, 5, (rr->log.fsync_count))) {
        avg = rr->log.fsync_total / rr->log.fsync_count;
    }
    RedisModule_InfoAddFieldULongLong(ctx, "fsync_avg_microseconds", avg);

    RedisModule_InfoAddSection(ctx, "snapshot");
    RedisModule_InfoAddFieldCString(ctx, "snapshot_filename", rr->config.rdb_filename);
    RedisModule_InfoAddFieldULongLong(ctx, "snapshot_last_idx", rr->raft ? raft_get_snapshot_last_idx(rr->raft) : 0);
    RedisModule_InfoAddFieldULongLong(ctx, "snapshot_last_term", rr->raft ? raft_get_snapshot_last_term(rr->raft) : 0);
    RedisModule_InfoAddFieldULongLong(ctx, "snapshot_size", rr->outgoing_snapshot_file.len);

    long long snapshot_time = -1;
    if (RR_PREDICATE(1258, "BRANCH", "redisraft/src/redisraft.c", 1862, 5, (rr->snapshots_created != 0))) {
        snapshot_time = (long long) rr->last_snapshot_time;
    }
    RedisModule_InfoAddFieldLongLong(ctx, "snapshot_time_secs", snapshot_time);

    RedisModule_InfoAddFieldULongLong(ctx, "snapshots_created", rr->snapshots_created);
    RedisModule_InfoAddFieldULongLong(ctx, "snapshots_received", rr->snapshots_received);
    RedisModule_InfoAddFieldCString(ctx, "snapshot_in_progress", rr->snapshot_in_progress ? "yes" : "no");
    RedisModule_InfoAddFieldLongLong(ctx, "snapshot_in_progress_last_idx", rr->curr_snapshot_last_idx);
    RedisModule_InfoAddFieldLongLong(ctx, "snapshot_in_progress_last_term", rr->curr_snapshot_last_term);

    RedisModule_InfoAddSection(ctx, "clients");
    RedisModule_InfoAddFieldULongLong(ctx, "proxy_reqs", rr->proxy_reqs);
    RedisModule_InfoAddFieldULongLong(ctx, "proxy_failed_reqs", rr->proxy_failed_reqs);
    RedisModule_InfoAddFieldULongLong(ctx, "proxy_failed_responses", rr->proxy_failed_responses);
    RedisModule_InfoAddFieldULongLong(ctx, "proxy_outstanding_reqs", rr->proxy_outstanding_reqs);

    RedisModule_InfoAddSection(ctx, "stats");
    RedisModule_InfoAddFieldULongLong(ctx, "appendreq_received", rr->appendreq_received);
    RedisModule_InfoAddFieldULongLong(ctx, "appendreq_with_entry_received", rr->appendreq_with_entry_received);
    RedisModule_InfoAddFieldULongLong(ctx, "snapshotreq_received", rr->snapshotreq_received);
    RedisModule_InfoAddFieldULongLong(ctx, "exec_throttled", rr->exec_throttled);
    RedisModule_InfoAddFieldULongLong(ctx, "num_sessions", RedisModule_DictSize(rr->client_session_dict));
}

static int registerRaftCommands(RedisModuleCtx *ctx)
{
    /* Register commands.
     *
     * NOTE: Internal RedisRaft module commands must also be set with
     * their appropriate flags in commands.c, typically with a
     * CMD_SPEC_DONT_INTERCEPT flag.
     * */
    if (RR_PREDICATE(1259, "BRANCH", "redisraft/src/redisraft.c", 1895, 5, (RedisModule_CreateCommand(ctx, "raft", cmdRaft,
                                  "write", 0, 0, 0) == REDISMODULE_ERR))) {
        return REDISMODULE_ERR;
    }

    if (RR_PREDICATE(1260, "BRANCH", "redisraft/src/redisraft.c", 1900, 5, (RedisModule_CreateCommand(ctx, "raft.entry", cmdRaftEntry,
                                  "write", 0, 0, 0) == REDISMODULE_ERR))) {
        return REDISMODULE_ERR;
    }

    if (RR_PREDICATE(1261, "BRANCH", "redisraft/src/redisraft.c", 1905, 5, (RedisModule_CreateCommand(ctx, "raft.cluster", cmdRaftCluster,
                                  "admin", 0, 0, 0) == REDISMODULE_ERR))) {
        return REDISMODULE_ERR;
    }

    if (RR_PREDICATE(1262, "BRANCH", "redisraft/src/redisraft.c", 1910, 5, (RedisModule_CreateCommand(ctx, "raft.shardgroup", cmdRaftShardGroup,
                                  "admin", 0, 0, 0) == REDISMODULE_ERR))) {
        return REDISMODULE_ERR;
    }

    if (RR_PREDICATE(1263, "BRANCH", "redisraft/src/redisraft.c", 1915, 5, (RedisModule_CreateCommand(ctx, "raft.node", cmdRaftNode,
                                  "admin", 0, 0, 0) == REDISMODULE_ERR))) {
        return REDISMODULE_ERR;
    }

    if (RR_PREDICATE(1264, "BRANCH", "redisraft/src/redisraft.c", 1920, 5, (RedisModule_CreateCommand(ctx, "raft.ae", cmdRaftAppendEntries,
                                  "write", 0, 0, 0) == REDISMODULE_ERR))) {
        return REDISMODULE_ERR;
    }

    if (RR_PREDICATE(1265, "BRANCH", "redisraft/src/redisraft.c", 1925, 5, (RedisModule_CreateCommand(ctx, "raft.transfer_leader",
                                  cmdRaftTransferLeader,
                                  "admin", 0, 0, 0) == REDISMODULE_ERR))) {
        return REDISMODULE_ERR;
    }

    if (RR_PREDICATE(1266, "BRANCH", "redisraft/src/redisraft.c", 1931, 5, (RedisModule_CreateCommand(ctx, "raft.timeout_now", cmdRaftTimeoutNow,
                                  "admin", 0, 0, 0) == REDISMODULE_ERR))) {
        return REDISMODULE_ERR;
    }

    if (RR_PREDICATE(1267, "BRANCH", "redisraft/src/redisraft.c", 1936, 5, (RedisModule_CreateCommand(ctx, "raft.requestvote", cmdRaftRequestVote,
                                  "admin", 0, 0, 0) == REDISMODULE_ERR))) {
        return REDISMODULE_ERR;
    }

    if (RR_PREDICATE(1268, "BRANCH", "redisraft/src/redisraft.c", 1941, 5, (RedisModule_CreateCommand(ctx, "raft.snapshot", cmdRaftSnapshot,
                                  "admin", 0, 0, 0) == REDISMODULE_ERR))) {
        return REDISMODULE_ERR;
    }

    if (RR_PREDICATE(1269, "BRANCH", "redisraft/src/redisraft.c", 1946, 5, (RedisModule_CreateCommand(ctx, "raft.debug", cmdRaftDebug,
                                  "admin", 0, 0, 0) == REDISMODULE_ERR))) {
        return REDISMODULE_ERR;
    }

    if (RR_PREDICATE(1270, "BRANCH", "redisraft/src/redisraft.c", 1951, 5, (RedisModule_CreateCommand(ctx, "raft.nodeshutdown", cmdRaftNodeShutdown,
                                  "admin", 0, 0, 0) == REDISMODULE_ERR))) {
        return REDISMODULE_ERR;
    }

    if (RR_PREDICATE(1271, "BRANCH", "redisraft/src/redisraft.c", 1956, 5, (RedisModule_CreateCommand(ctx, "raft._sort_reply", cmdRaftSort,
                                  "admin", 0, 0, 0) == REDISMODULE_ERR))) {
        return REDISMODULE_ERR;
    }

    if (RR_PREDICATE(1272, "BRANCH", "redisraft/src/redisraft.c", 1961, 5, (RedisModule_CreateCommand(ctx, "raft._reject_random_command",
                                  cmdRaftRandom,
                                  "admin", 0, 0, 0) == REDISMODULE_ERR))) {
        return REDISMODULE_ERR;
    }

    if (RR_PREDICATE(1273, "BRANCH", "redisraft/src/redisraft.c", 1967, 5, (RedisModule_CreateCommand(ctx, "raft._reject_subscribe",
                                  cmdRaftRejectSubscribe,
                                  "admin", 0, 0, 0) == REDISMODULE_ERR))) {
        return REDISMODULE_ERR;
    }

    if (RR_PREDICATE(1274, "BRANCH", "redisraft/src/redisraft.c", 1973, 5, (RedisModule_CreateCommand(ctx, "raft.import", cmdRaftImport,
                                  "admin", 0, 0, 0) == REDISMODULE_ERR))) {
        return REDISMODULE_ERR;
    }

    if (RR_PREDICATE(1275, "BRANCH", "redisraft/src/redisraft.c", 1978, 5, (RedisModule_CreateCommand(ctx, "raft.scan", cmdRaftScan,
                                  "admin", 0, 0, 0) == REDISMODULE_ERR))) {
        return REDISMODULE_ERR;
    }

    RedisRaftType = RedisModule_CreateDataType(ctx, REDIS_RAFT_DATATYPE_NAME,
                                               REDIS_RAFT_DATATYPE_ENCVER,
                                               &RedisRaftTypeMethods);
    if (RR_PREDICATE(1276, "BRANCH", "redisraft/src/redisraft.c", 1986, 5, (RedisRaftType == NULL))) {
        return REDISMODULE_ERR;
    }

    return REDISMODULE_OK;
}

void moduleChangeCallback(RedisModuleCtx *ctx, RedisModuleEvent e, uint64_t sub, void *data)
{
    REDISMODULE_NOT_USED(e);

    /* rebuild the command spec table on any module change */
    CommandSpecTableRebuild(redis_raft.ctx, redis_raft.commands_spec_table, redis_raft.config.ignored_commands);
}

RRStatus RedisRaftCtxInit(RedisRaftCtx *rr, RedisModuleCtx *ctx)
{
    *rr = (RedisRaftCtx){
        .state = REDIS_RAFT_UNINITIALIZED,
        .ctx = RedisModule_GetDetachedThreadSafeContext(ctx),
    };

    sc_crc32_init();
    sc_list_init(&rr->nodes);
    sc_list_init(&rr->connections);

    CommandSpecTableInit(rr->ctx, &rr->commands_spec_table);
    SubCommandsSpecTableInit(rr->ctx, &rr->subcommand_spec_tables);

    if (RR_PREDICATE(1277, "BRANCH", "redisraft/src/redisraft.c", 2015, 5, (ConfigInit(rr->ctx, &rr->config) != RR_OK))) {
        LOG_WARNING("Failed to init configuration");
        goto error;
    }

    /* Client state for MULTI/ASKING support */
    rr->client_state = RedisModule_CreateDict(rr->ctx);
    rr->locked_keys = RedisModule_CreateDict(rr->ctx);

    /* setup blocked command state */
    rr->blocked_command_dict = RedisModule_CreateDict(rr->ctx);
    sc_list_init(&rr->blocked_command_list);

    /* acl -> user dictionary */
    rr->acl_dict = RedisModule_CreateDict(rr->ctx);

    rr->client_session_dict = RedisModule_CreateDict(rr->ctx);

    /* Cluster configuration */
    ShardingInfoInit(rr->ctx, &rr->sharding_info);

    /* Snapshot state initialization */
    SnapshotInit(rr);

    /* Initializing test network wrapper */
    if (RR_PREDICATE(1278, "BRANCH", "redisraft/src/redisraft.c", 2040, 5, (rr->config.use_test_network))) {
        LOG_NOTICE("Initializing test network");
        if (RR_PREDICATE(1279, "BRANCH", "redisraft/src/redisraft.c", 2042, 9, (TestNetworkInit(rr, &rr->config) != RR_OK))) {
            LOG_WARNING("Failed to initialize test network");
            goto error;
        }
    }

    /* Raft log exists -> go into RAFT_LOADING state:
     *
     * Redis will load RDB as a snapshot, if it exists. When done,
     * handleLoadingState() will be called, initialize Raft library and load
     * log file.
     *
     * Raft log does not exist -> go into RAFT_UNINITIALIZED state:
     *
     * Nothing will happen until users will initiate a RAFT.CLUSTER INIT
     * or RAFT.CLUSTER JOIN command.
     */
    MetadataInit(&rr->meta);

    int ret = MetadataRead(&rr->meta, rr->config.log_filename);
    if (RR_PREDICATE(1280, "BRANCH", "redisraft/src/redisraft.c", 2062, 5, (ret == RR_OK))) {
        ret = LogOpen(&rr->log, rr->config.log_filename);
        if (RR_PREDICATE(1281, "BRANCH", "redisraft/src/redisraft.c", 2064, 9, (ret == RR_OK))) {
            rr->state = REDIS_RAFT_LOADING;
        }
    }

    RedisModule_CreateTimer(rr->ctx, rr->config.periodic_interval, callRaftPeriodic, rr);
    RedisModule_CreateTimer(rr->ctx, rr->config.reconnect_interval, callHandleNodeStates, rr);
    threadPoolInit(&rr->thread_pool, 5);
    fsyncThreadStart(&rr->fsyncThread, handleFsyncCompleted);

    return RR_OK;

error:
    RedisRaftCtxClear(rr);
    *rr = (RedisRaftCtx){0};
    return RR_ERROR;
}

void RedisRaftCtxClear(RedisRaftCtx *rr)
{
    if (RR_PREDICATE(1282, "BRANCH", "redisraft/src/redisraft.c", 2084, 5, (rr->raft))) {
        raft_destroy(rr->raft);
        rr->raft = NULL;
    }

    if (RR_PREDICATE(1283, "BRANCH", "redisraft/src/redisraft.c", 2089, 5, (rr->ctx))) {
        RedisModule_FreeThreadSafeContext(rr->ctx);
        rr->ctx = NULL;
    }

    LogTerm(&rr->log);

    if (RR_PREDICATE(1284, "BRANCH", "redisraft/src/redisraft.c", 2096, 5, (rr->logcache))) {
        EntryCacheFree(rr->logcache);
        rr->logcache = NULL;
    }

    if (RR_PREDICATE(1285, "BRANCH", "redisraft/src/redisraft.c", 2101, 5, (rr->transfer_req))) {
        RaftReqFree(rr->transfer_req);
        rr->transfer_req = NULL;
    }

    if (RR_PREDICATE(1286, "BRANCH", "redisraft/src/redisraft.c", 2106, 5, (rr->migrate_req))) {
        RaftReqFree(rr->migrate_req);
        rr->migrate_req = NULL;
    }

    if (RR_PREDICATE(1287, "BRANCH", "redisraft/src/redisraft.c", 2111, 5, (rr->sharding_info))) {
        ShardingInfoFree(rr->ctx, rr->sharding_info);
        rr->sharding_info = NULL;
    }

    if (RR_PREDICATE(1288, "BRANCH", "redisraft/src/redisraft.c", 2116, 5, (rr->client_state))) {
        RedisModule_FreeDict(rr->ctx, rr->client_state);
        rr->client_state = NULL;
    }

    if (RR_PREDICATE(1289, "BRANCH", "redisraft/src/redisraft.c", 2121, 5, (rr->debug_req))) {
        RaftReqFree(rr->debug_req);
        rr->debug_req = NULL;
    }

    if (RR_PREDICATE(1290, "BRANCH", "redisraft/src/redisraft.c", 2126, 5, (rr->locked_keys))) {
        RedisModule_FreeDict(rr->ctx, rr->locked_keys);
        rr->locked_keys = NULL;
    }

    if (RR_PREDICATE(1291, "BRANCH", "redisraft/src/redisraft.c", 2131, 5, (rr->blocked_command_dict))) {
        RedisModule_FreeDict(rr->ctx, rr->blocked_command_dict);
        rr->blocked_command_dict = NULL;
    }

    struct sc_list *elem;
    while (RR_PREDICATE(1292, "WHILE", "redisraft/src/redisraft.c", 2137, 5, ((elem = sc_list_pop_head(&rr->blocked_command_list)) != NULL))) {
        RedisModule_Free(sc_list_entry(elem, BlockedCommand, blocked_list));
    }

    if (RR_PREDICATE(1293, "BRANCH", "redisraft/src/redisraft.c", 2141, 5, (rr->acl_dict))) {
        RedisModule_FreeDict(rr->ctx, rr->acl_dict);
        rr->acl_dict = NULL;
    }

    if (RR_PREDICATE(1294, "BRANCH", "redisraft/src/redisraft.c", 2146, 5, (rr->client_session_dict))) {
        RedisModule_FreeDict(rr->ctx, rr->client_session_dict);
        rr->client_session_dict = NULL;
    }

    if (RR_PREDICATE(1295, "BRANCH", "redisraft/src/redisraft.c", 2151, 5, (rr->subcommand_spec_tables))) {
        FreeSubCommandSpecTables(rr, rr->subcommand_spec_tables);
    }

    CommandSpecTableClear(rr->commands_spec_table);
}

void RedisRaftFreeGlobals()
{
    if (RR_PREDICATE(1296, "BRANCH", "redisraft/src/redisraft.c", 2160, 5, (redisraft_log_ctx))) {
        RedisModule_FreeThreadSafeContext(redisraft_log_ctx);
    }
    RedisRaftCtxClear(&redis_raft);
}

__attribute__((__unused__)) int RedisModule_OnLoad(RedisModuleCtx *ctx, RedisModuleString **argv, int argc)
{
    int ret;

    ret = RedisModule_Init(ctx, "raft", 1, REDISMODULE_APIVER_1);
    if (RR_PREDICATE(1297, "BRANCH", "redisraft/src/redisraft.c", 2171, 5, (ret != REDISMODULE_OK))) {
        return REDISMODULE_ERR;
    }

    RedisModule_Log(ctx, REDISMODULE_LOGLEVEL_NOTICE,
                    "RedisRaft version %s [%s]",
                    REDISRAFT_VERSION, REDISRAFT_GIT_SHA1);

    const int MIN_SUPPORTED_REDIS_VERSION = 0x00070000;
    if (RR_PREDICATE(1298, "BRANCH", "redisraft/src/redisraft.c", 2180, 5, (!RMAPI_FUNC_SUPPORTED(RedisModule_CallReplyPromiseAbort) ||
        !RMAPI_FUNC_SUPPORTED(RedisModule_GetServerVersion) ||
        RedisModule_GetServerVersion() < MIN_SUPPORTED_REDIS_VERSION))) {
        RedisModule_Log(ctx, REDISMODULE_LOGLEVEL_WARNING,
                        "RedisRaft requires Redis build from 'unstable' branch");
        return REDISMODULE_ERR;
    }

    /* Create a logging context */
    redisraft_log_ctx = RedisModule_GetDetachedThreadSafeContext(ctx);

    RedisModule_RegisterInfoFunc(ctx, handleInfo);
    RedisModule_RegisterCommandFilter(ctx, interceptRedisCommands, 0);

    if (RR_PREDICATE(1299, "BRANCH", "redisraft/src/redisraft.c", 2194, 5, (registerRaftCommands(ctx) == RR_ERROR))) {
        LOG_WARNING("Failed to register commands");
        goto error;
    }

    ret = RedisModule_SubscribeToServerEvent(ctx, RedisModuleEvent_ClientChange,
                                             handleClientEvent);
    if (RR_PREDICATE(1300, "BRANCH", "redisraft/src/redisraft.c", 2201, 5, (ret != REDISMODULE_OK))) {
        LOG_WARNING("Failed to subscribe to server events.");
        goto error;
    }

    ret = RedisModule_SubscribeToServerEvent(ctx, RedisModuleEvent_EventLoop,
                                             beforeSleep);
    if (RR_PREDICATE(1301, "BRANCH", "redisraft/src/redisraft.c", 2208, 5, (ret != REDISMODULE_OK))) {
        LOG_WARNING("Failed to subscribe to server events.");
        goto error;
    }

    ret = RedisModule_SubscribeToServerEvent(ctx, RedisModuleEvent_Config,
                                             ConfigRedisEventCallback);
    if (RR_PREDICATE(1302, "BRANCH", "redisraft/src/redisraft.c", 2215, 5, (ret != REDISMODULE_OK))) {
        LOG_WARNING("Failed to subscribe to server events.");
        goto error;
    }

    if (RR_PREDICATE(1303, "BRANCH", "redisraft/src/redisraft.c", 2220, 5, (RedisModule_SubscribeToServerEvent(ctx, RedisModuleEvent_ModuleChange,
                                           moduleChangeCallback) != REDISMODULE_OK))) {
        LOG_WARNING("Failed to subscribe to server events.");
        goto error;
    }

    RedisRaftCtx *rr = &redis_raft;

    if (RR_PREDICATE(1304, "BRANCH", "redisraft/src/redisraft.c", 2228, 5, (RedisRaftCtxInit(rr, ctx) == RR_ERROR))) {
        LOG_WARNING("Failed to init redis raft context");
        goto error;
    }

    LOG_NOTICE("Raft module loaded, state is '%s'", getStateStr(rr));
    return REDISMODULE_OK;
error:
    RedisRaftFreeGlobals();
    return REDISMODULE_ERR;
}
