package main

import (
	"bytes"
	"encoding/binary"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net"
	"os"
	"path/filepath"
	"strconv"
	"sync"
	"syscall"
)

const (
	receiptSchemaVersion = 5
	receiptHeaderSize    = 24
	receiptMaxPacket     = 4 * 1024 * 1024
)

// ReceiptCollector is owned by the fuzzer process, not by Redis. A Redis
// lifetime transfers each record through SOCK_SEQPACKET before placing the
// corresponding message in its inbox. The collector can therefore drain
// already-accepted packets after that Redis process is killed.
type ReceiptCollector struct {
	listener   *net.UnixListener
	socketPath string
	outputPath string
	node       int
	boot       int
	done       chan error
	accepted   chan struct{}
	closeOnce  sync.Once
}

type receiptRow struct {
	SchemaVersion int             `json:"schema_version"`
	Event         string          `json:"event"`
	Node          string          `json:"node"`
	Boot          int             `json:"boot"`
	PID           uint32          `json:"pid"`
	ReceiveSeq    uint64          `json:"receive_seq"`
	Message       json.RawMessage `json:"message,omitempty"`
	Local         json.RawMessage `json:"local,omitempty"`
}

func startReceiptCollector(dir string, node, boot int) (*ReceiptCollector, error) {
	base := fmt.Sprintf("node_%d_boot_%d", node, boot)
	outputPath := filepath.Join(dir, base+".jsonl")
	socketPath := filepath.Join(dir, base+".sock")
	if len(socketPath) >= 104 { // Linux sockaddr_un.sun_path is 108 including terminator.
		return nil, fmt.Errorf("receipt socket path is too long: %s", socketPath)
	}
	listener, err := net.ListenUnix("unixpacket", &net.UnixAddr{Name: socketPath, Net: "unixpacket"})
	if err != nil {
		return nil, err
	}
	c := &ReceiptCollector{
		listener: listener, socketPath: socketPath, outputPath: outputPath,
		node: node, boot: boot, done: make(chan error, 1), accepted: make(chan struct{}),
	}
	go func() { c.done <- c.collect() }()
	return c, nil
}

func (c *ReceiptCollector) fail(err error) error {
	marker := []byte(err.Error() + "\n")
	_ = os.WriteFile(c.outputPath+".error", marker, 0644)
	return err
}

func (c *ReceiptCollector) collect() error {
	defer os.Remove(c.socketPath)
	conn, err := c.listener.AcceptUnix()
	if err != nil {
		// A Redis lifetime that exits before TestNetwork initialization has no
		// visible receiver inbox and legitimately never connects.
		if errorsIsClosed(err) {
			return nil
		}
		return c.fail(err)
	}
	close(c.accepted)
	_ = c.listener.Close()
	defer conn.Close()

	var file *os.File
	var encoder *json.Encoder
	var expectedSeq uint64
	var lifetimePID uint32
	packet := make([]byte, receiptMaxPacket)
	for {
		n, _, flags, _, readErr := conn.ReadMsgUnix(packet, nil)
		if errors.Is(readErr, io.EOF) {
			break
		}
		if readErr != nil {
			return c.fail(readErr)
		}
		if flags&syscall.MSG_TRUNC != 0 || n < receiptHeaderSize {
			return c.fail(fmt.Errorf("truncated receipt packet"))
		}
		header := packet[:receiptHeaderSize]
		if !bytes.Equal(header[:4], []byte("RRCP")) || int(header[4]) != receiptSchemaVersion ||
			header[6] != 0 || header[7] != 0 {
			return c.fail(fmt.Errorf("invalid receipt header"))
		}
		event := header[5]
		seq := binary.BigEndian.Uint64(header[8:16])
		pid := binary.BigEndian.Uint32(header[16:20])
		bodyLen := int(binary.BigEndian.Uint32(header[20:24]))
		if pid == 0 || n != receiptHeaderSize+bodyLen || seq != expectedSeq {
			return c.fail(fmt.Errorf("invalid receipt sequence or length: seq=%d expected=%d", seq, expectedSeq))
		}
		if expectedSeq == 0 {
			if event != 0 || bodyLen != 0 {
				return c.fail(fmt.Errorf("first receipt is not process_start"))
			}
			lifetimePID = pid
			file, err = os.OpenFile(c.outputPath, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0644)
			if err != nil {
				return c.fail(err)
			}
			defer file.Close()
			encoder = json.NewEncoder(file)
		} else if (event != 1 && event != 2) || bodyLen == 0 || pid != lifetimePID || !json.Valid(packet[receiptHeaderSize:n]) {
			return c.fail(fmt.Errorf("invalid message receipt at sequence %d", seq))
		}
		row := receiptRow{SchemaVersion: receiptSchemaVersion, Node: strconv.Itoa(c.node),
			Boot: c.boot, PID: pid, ReceiveSeq: seq}
		if event == 0 {
			row.Event = "process_start"
		} else if event == 2 {
			row.Event = "local_state"
			row.Local = append(json.RawMessage(nil), packet[receiptHeaderSize:n]...)
		} else {
			row.Event = "message_received"
			row.Message = append(json.RawMessage(nil), packet[receiptHeaderSize:n]...)
		}
		if err = encoder.Encode(&row); err != nil {
			return c.fail(err)
		}
		if expectedSeq == 0 {
			// Redis waits for this one-byte initialization acknowledgement. It
			// never exposes its receiver HTTP endpoint before the stream exists.
			if _, err = conn.Write([]byte{1}); err != nil {
				return c.fail(err)
			}
		}
		expectedSeq++
	}
	if file != nil {
		if err = file.Sync(); err != nil {
			return c.fail(err)
		}
	}
	return nil
}

func errorsIsClosed(err error) bool {
	return errors.Is(err, net.ErrClosed)
}

// processExited is called only after Wait has confirmed that the Redis
// process no longer owns the socket. Closing the listener releases collectors
// for lifetimes that never reached TestNetwork initialization. Connected
// collectors continue draining their accepted connection to EOF.
func (c *ReceiptCollector) processExited() error {
	c.closeOnce.Do(func() { _ = c.listener.Close() })
	return <-c.done
}

// Sidecars live with saved results, not in disposable Redis working directories.
func (w *FuzzerWorker) prepareReceipts(iter int, cluster *Cluster) (string, error) {
	if os.Getenv("REDISRAFT_RECEIPTS") != "1" { return "", nil }
	dir, err := filepath.Abs(filepath.Join(w.config.RecordPath, fmt.Sprintf("%s_%d.receipts", w.sync.recordPathPrefix, iter)))
	if err != nil { return "", err }
	if err = os.Mkdir(dir, 0755); err != nil { return "", err }
	for _, node := range cluster.Nodes { node.config.ReceiptDir = dir }
	return dir, nil
}

// Called AFTER cluster destruction and BEFORE publishing the scenario outcome.
// Missing streams (including startup failures) are detectable from node_boots.
func (w *FuzzerWorker) finishReceipts(dir string, iter int, cluster *Cluster) {
	if dir == "" { return }
	boots := make(map[int]int)
	for id, node := range cluster.Nodes { boots[id] = node.boot }
	manifest := map[string]interface{}{
		"schema_version": receiptSchemaVersion, "iteration": iter, "worker": w.ID,
		"benchmark": w.sync.recordPathPrefix, "node_boots": boots,
		"boundary": "serialized_network_local_handoff", "finalized": true,
		"partial_dequeue_unchanged": true, "writer": "external-harness-collector",
		"transport": "unix-seqpacket", "flush_policy": "collector-close-fsync",
		"invariant": "inbox_visibility_implies_completed_receipt_handoff",
		"local_events": "append_restore_apply_read_decode_v1",
		"sequence_lock": "shared_receipt_mutex",
	}
	f, err := os.OpenFile(filepath.Join(dir, "manifest.json"), os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0644)
	if err == nil {
		err = json.NewEncoder(f).Encode(manifest)
		closeErr := f.Close()
		if err == nil { err = closeErr }
	}
	if err != nil { fmt.Fprintln(os.Stderr, "RR_RECEIPT_ERROR:", err) }
}
