package main

import (
    "context"
    "encoding/json"
    "fmt"
    "os"
    "path/filepath"
    "testing"
)

type auditGuider struct { out string }
func (g *auditGuider) Coverage() int { return 0 }
func (g *auditGuider) BranchCoverage() int { return 0 }
func (g *auditGuider) Reset() {}
func (g *auditGuider) Check(iter string, trace *Trace, events *EventTrace, record bool) (bool,int) {
    b,err:=json.MarshalIndent(map[string]interface{}{"trace":trace,"event_trace":events},"","  ")
    if err!=nil { panic(err) }
    if err=os.WriteFile(filepath.Join(g.out,iter+".events.json"),b,0644);err!=nil {panic(err)}
    return false,0
}

func TestReceiverAudit(t *testing.T) {
    logger:=NewLogger(); logger.SetLevel("error")
    outRoot:=os.Getenv("RR_AUDIT_OUT"); if outRoot=="" {outRoot="/audit/live"}
    if _,err:=os.Stat(outRoot); !os.IsNotExist(err) {t.Fatal("output must be fresh",outRoot)}
    caseNo:=0
    for _,run:=range []int{2,5} { for _,iteration:=range []int{0,250} { for repetition:=0;repetition<3;repetition++ {
        name:=fmt.Sprintf("run%d_iter%d_rep%d",run,iteration,repetition)
        out:=filepath.Join(outRoot,name)
        if err:=os.MkdirAll(out,0755);err!=nil {t.Fatal(err)}
        input:=fmt.Sprintf("/archive/run_%d/tlc_traces/tlc_%d.json",run,iteration)
        data,err:=os.ReadFile(input);if err!=nil {t.Fatal(err)}
        var obj struct {Trace *Trace `json:"trace"`}
        if err=json.Unmarshal(data,&obj);err!=nil {t.Fatal(err)}
        horizon:=0
        for _,c:=range obj.Trace.Choices {if c.Step+1>horizon {horizon=c.Step+1}}
        if horizon<1 || horizon>1000 {t.Fatal("invalid horizon",horizon)}
        config:=FuzzerConfig{Iterations:1,Horizon:horizon,NumWorkers:1,NumNodes:3,
            RecordPath:out,BaseNetworkPort:7074+caseNo*20,
            BaseWorkingDir:filepath.Join("/tmp/rr-order-audit",name),LogLevel:"error",
            ClusterConfig:&ClusterConfig{NumNodes:3,
                RaftModulePath:"/Fuzzing/redis-instrumented/redisraft/redisraft.so",
                RedisServerBinaryPath:"/Fuzzing/redis-instrumented/bin/redis-server"}}
        syncer:=NewFuzzerSync(config,logger)
        syncer.UpdateGM("audit",&auditGuider{out:out},nil)
        ctx,cancel:=context.WithCancel(context.Background())
        worker,err:=NewFuzzerWorker(0,ctx,config,syncer,logger); if err!=nil {t.Fatal(err)}
        worker.mimic(0,obj.Trace)
        worker.Shutdown();cancel()
        if _,err=os.Stat(filepath.Join(out,"audit_0.messages.json"));err!=nil {t.Error(name,err)}
        fmt.Println("AUDIT_CASE_COMPLETE",name,"horizon",horizon)
        caseNo++
        if os.Getenv("RR_AUDIT_SMOKE")=="1" {return}
    }}}
}
