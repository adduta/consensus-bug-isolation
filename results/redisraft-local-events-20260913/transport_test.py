"""Kill producer before draining 64 mixed packets; verify complete common order."""
from collections import Counter
import json,os,selectors,socket,struct,subprocess,tempfile
from pathlib import Path
with tempfile.TemporaryDirectory(prefix='rr-local-test-') as directory:
    path=str(Path(directory)/'collector.sock')
    with socket.socket(socket.AF_UNIX,socket.SOCK_SEQPACKET) as server:
        server.bind(path);server.listen(1);server.settimeout(10)
        p=subprocess.Popen(['/tmp/local-transport-test'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,
             env={**os.environ,'RR_RECEIPT_SOCKET':path,'RR_RECEIPT_FILE':str(Path(directory)/'stream.jsonl')})
        try:
            conn,_=server.accept();conn.settimeout(10)
            with conn:
                first=conn.recv(4096);assert first[:6]==b'RRCP\x04\x00' and len(first)==24
                assert struct.unpack('>Q',first[8:16])[0]==0
                conn.send(b'\x01')
                selector=selectors.DefaultSelector();selector.register(p.stdout,selectors.EVENT_READ)
                assert selector.select(10),'Producer blocked before sends completed'
                assert p.stdout.readline().strip()==b'ALL_SENDS_RETURNED'
                p.kill();p.wait(timeout=10)
                counts=Counter();seen=set();seq=1
                while True:
                    packet=conn.recv(4096)
                    if not packet:break
                    assert packet[:5]==b'RRCP\x04' and packet[5] in (1,2)
                    assert struct.unpack('>Q',packet[8:16])[0]==seq
                    assert struct.unpack('>I',packet[16:20])[0]==p.pid
                    assert struct.unpack('>I',packet[20:24])[0]==len(packet)-24
                    row=json.loads(packet[24:]);seen.add((row['thread'],row['item']))
                    counts[packet[5]]+=1;seq+=1
                assert seq==65 and len(seen)==64 and counts=={1:32,2:32}
                print('PASS: mixed concurrent events have one contiguous sequence and survive producer SIGKILL before collector drain')
        finally:
            if p.poll() is None:p.kill();p.wait()
