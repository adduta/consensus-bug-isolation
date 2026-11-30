#include "network.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
static redis_test_client client;
static void *send_events(void *arg) {
    long id=(long)arg;
    for(int i=0;i<8;i++) {
        char body[80];int n=snprintf(body,sizeof(body),"{\"thread\":%ld,\"item\":%d}",id,i);
        int result=id<4 ? redis_test_record_receipt(&client,body,(size_t)n)
                        : redis_test_record_local(&client,body,(size_t)n);
        assert(result==0);
    }
    return NULL;
}
int main(void) {
    redis_test_client disabled={.receipt_fd=-1};
    assert(redis_test_record_local(&disabled,"{}",2)==0);
    assert(redis_test_record_receipt(&disabled,"{}",2)==0);
    assert(redis_test_receipts_init(&client)==0);
    pthread_t threads[8];
    for(long i=0;i<8;i++) assert(pthread_create(&threads[i],NULL,send_events,(void*)i)==0);
    for(int i=0;i<8;i++) pthread_join(threads[i],NULL);
    puts("ALL_SENDS_RETURNED");fflush(stdout);
    for(;;) pause();
}
