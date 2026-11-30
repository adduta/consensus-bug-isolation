/*
 * Copyright Redis Ltd. 2020 - present
 * Licensed under your choice of the Redis Source Available License 2.0 (RSALv2) or
 * the Server Side Public License v1 (SSPLv1).
 */

#include "redisraft.h"

#include <string.h>

/* Return expected length of a serialized integer value as decimal digits + 2 byte overhead */
int calcIntSerializedLen(size_t val)
{
    if (RR_PREDICATE(1338, "BRANCH", "redisraft/src/serialization_utils.c", 14, 5, (val < 10))) {
        return 3;
    } else if (RR_PREDICATE(1339, "BRANCH", "redisraft/src/serialization_utils.c", 16, 12, (val < 100))) {
        return 4;
    } else if (RR_PREDICATE(1340, "BRANCH", "redisraft/src/serialization_utils.c", 18, 12, (val < 1000))) {
        return 5;
    } else if (RR_PREDICATE(1341, "BRANCH", "redisraft/src/serialization_utils.c", 20, 12, (val < 10000))) {
        return 6;
    } else if (RR_PREDICATE(1342, "BRANCH", "redisraft/src/serialization_utils.c", 22, 12, (val < 100000))) {
        return 7;
    } else if (RR_PREDICATE(1343, "BRANCH", "redisraft/src/serialization_utils.c", 24, 12, (val < 1000000))) {
        return 8;
    } else if (RR_PREDICATE(1344, "BRANCH", "redisraft/src/serialization_utils.c", 26, 12, (val < 10000000))) {
        return 9;
    } else {
        return 22;
    }
}

/* returns the expected length of a serialized RedisModuleString */
size_t calcSerializeStringSize(RedisModuleString *str)
{
    size_t len;
    if (RR_PREDICATE(1345, "BRANCH", "redisraft/src/serialization_utils.c", 37, 5, (str != NULL))) {
        RedisModule_StringPtrLen(str, &len);
    } else {
        len = 0;
    }

    return calcIntSerializedLen(len) + len + 1;
}

/* decodes a serialized integer stored at buffer denoted by ptr
 * sz = remaining buffer size in bytes
 * expected_prefix = character value we expected to denote this serialization
 * val, pointer we return integer into
 *
 * return the amount of bytes consumed from the buffer or -1 upon error
 */
int decodeInteger(const char *ptr, size_t sz, char expect_prefix, size_t *val)
{
    size_t tmp = 0;
    int len = 1;

    if (RR_PREDICATE(1346, "BRANCH", "redisraft/src/serialization_utils.c", 58, 5, (sz < 3 || *ptr != expect_prefix))) {
        return -1;
    }

    ptr++;
    sz--;
    while (RR_PREDICATE(1347, "WHILE", "redisraft/src/serialization_utils.c", 64, 5, (*ptr != '\n'))) {
        if (RR_PREDICATE(1348, "BRANCH", "redisraft/src/serialization_utils.c", 65, 9, (*ptr < '0' || *ptr > '9'))) {
            return -1;
        }
        tmp *= 10;
        tmp += (*ptr - '0');

        ptr++;
        sz--;
        len++;

        if (RR_PREDICATE(1349, "BRANCH", "redisraft/src/serialization_utils.c", 75, 9, (!sz))) {
            return -1;
        }
    }

    *val = tmp;

    return len + 1;
}

/* encodes an integer val into a buffer at ptr
 * prefix = character value we denote this serialization as
 * sz = remaining bytes in buffer
 *
 * returns the number of bytes consumed in the buffer by the serialization
 * or -1 if buffer wasn't large enough
 */
int encodeInteger(char prefix, char *ptr, size_t sz, unsigned long val)
{
    int n = snprintf(ptr, sz, "%c%lu\n", prefix, val);

    if (RR_PREDICATE(1350, "BRANCH", "redisraft/src/serialization_utils.c", 96, 5, (n >= (int) sz))) {
        return -1;
    }
    return n;
}

/* decodes a RedisModuleString from the serialization buffer p
 * sz = remaining size of buffer
 * str = pointer to the RedisModuleString we will create so it can be returned to caller
 *
 * returns the number of bytes consumed from the buffer or -1 upon error.
 */
int decodeString(const char *p, size_t sz, RedisModuleString **str)
{
    int n;

    size_t len;

    n = decodeInteger(p, sz, '$', &len);
    if (RR_PREDICATE(1351, "BRANCH", "redisraft/src/serialization_utils.c", 115, 5, (n == -1))) {
        return -1;
    }
    p += n;
    sz -= n;
    if (RR_PREDICATE(1352, "BRANCH", "redisraft/src/serialization_utils.c", 120, 5, (len >= sz))) {
        return -1;
    }
    *str = RedisModule_CreateString(NULL, p, len);

    return (int) (n + len + 1);
}

/* encodes a RedisModuleString str into the serialization buffer p
 * sz = remaining size of buffer
 *
 * returns the number of bytes consumed from the buffer or -1 upon error
 */
int encodeString(char *p, size_t sz, RedisModuleString *str)
{
    size_t len;
    const char *e = NULL;
    int n;

    if (RR_PREDICATE(1353, "BRANCH", "redisraft/src/serialization_utils.c", 139, 5, (str == NULL))) {
        len = 0;
        e = "";
    } else {
        e = RedisModule_StringPtrLen(str, &len);
    }

    n = encodeInteger('$', p, sz, len);
    if (RR_PREDICATE(1354, "BRANCH", "redisraft/src/serialization_utils.c", 147, 5, (n == -1))) {
        return -1;
    }
    p += n;
    sz -= n;

    if (RR_PREDICATE(1355, "BRANCH", "redisraft/src/serialization_utils.c", 153, 5, (len >= sz))) {
        return -1;
    }

    memcpy(p, e, len);
    p += len;
    *p = '\n';

    return (int) (n + len + 1);
}
