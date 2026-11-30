#include "predicate_runtime.h"

#include <stdio.h>

#define RR_MAX_PREDICATES 65536
#define RR_OBSERVED_FALSE 1
#define RR_OBSERVED_TRUE 2

static unsigned char observations[RR_MAX_PREDICATES];

void rr_predicate_record(unsigned int id,
                         const char *kind,
                         const char *file,
                         unsigned int line,
                         unsigned int column,
                         int value)
{
    if (id < RR_MAX_PREDICATES) {
        unsigned char bit = value ? RR_OBSERVED_TRUE : RR_OBSERVED_FALSE;
        unsigned char previous = __atomic_fetch_or(&observations[id], bit, __ATOMIC_RELAXED);
        if ((previous & bit) == 0) {
            fprintf(stderr, "PRED %s %s:%u:%u %d\n",
                    kind, file, line, column, value ? 1 : 0);
        }
    }
}
