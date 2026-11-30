#ifndef REDISRAFT_PREDICATE_RUNTIME_H
#define REDISRAFT_PREDICATE_RUNTIME_H

#ifdef REDISRAFT_PREDICATE_INSTRUMENTATION

void rr_predicate_record(unsigned int id,
                         const char *kind,
                         const char *file,
                         unsigned int line,
                         unsigned int column,
                         int value);

#define RR_PREDICATE(id, kind, file, line, column, expression) \
    __extension__ ({ \
        int rr_predicate_value = !!(expression); \
        rr_predicate_record((id), (kind), (file), (line), (column), rr_predicate_value); \
        rr_predicate_value; \
    })

#else

#define RR_PREDICATE(id, kind, file, line, column, expression) (!!(expression))

#endif

#endif
