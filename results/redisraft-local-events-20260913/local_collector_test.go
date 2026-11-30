package main

import (
    "bufio"
    "bytes"
    "encoding/json"
    "os"
    "testing"
)

func TestMixedLocalAndNetworkCollector(t *testing.T) {
    c,err:=startReceiptCollector(t.TempDir(),2,1)
    if err!=nil { t.Fatal(err) }
    conn,err:=dialTestCollector(c.socketPath,uint32(os.Getpid()))
    if err!=nil { t.Fatal(err) }
    bodies:=[][]byte{
        []byte(`{"operation":2,"phase":0,"index":3,"term":2,"commit":2,"applied":1}`),
        []byte(`{"from":"1","to":"2","id":"x","type":"request_vote_request","data":"{}"}`),
        []byte(`{"operation":2,"phase":1,"index":3,"term":2,"commit":2,"applied":1}`),
    }
    for i,body:=range bodies {
        event:=byte(2);if i==1 { event=1 }
        if _,err=conn.Write(testReceiptPacket(event,uint64(i+1),uint32(os.Getpid()),body));err!=nil { t.Fatal(err) }
    }
    conn.Close();if err=c.processExited();err!=nil { t.Fatal(err) }
    raw,err:=os.ReadFile(c.outputPath);if err!=nil { t.Fatal(err) }
    scan:=bufio.NewScanner(bytes.NewReader(raw));i:=0
    expected:=[]string{"process_start","local_state","message_received","local_state"}
    for scan.Scan() {
        var row receiptRow
        if err=json.Unmarshal(scan.Bytes(),&row);err!=nil { t.Fatal(err) }
        if row.ReceiveSeq!=uint64(i)||row.Event!=expected[i]||row.SchemaVersion!=4 { t.Fatal(row) }
        if i==1||i==3 { if !bytes.Equal(row.Local,bodies[i-1]) { t.Fatal("local payload changed") } }
        i++
    }
    if i!=4 { t.Fatal(i) }
}
