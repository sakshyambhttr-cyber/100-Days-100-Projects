# Day 005 — Write-Ahead Log

An append-only write-ahead log (`WriteAheadLog`) in Python with CRC32 record framing, crash recovery, and log compaction.

## Features
- Binary record framing (`>IIQ` big-endian header: 4-byte payload length, 4-byte CRC32 checksum over sequence + payload, 8-byte monotonic sequence number).
- Configurable durability via `sync_on_write` (`flush` + `os.fsync`).
- Crash recovery on open with `truncate_torn_tail=True` to safely trim incomplete trailing headers, payloads, or torn final records, or `truncate_torn_tail=False` for strict verification.
- Sequential `replay(from_seq=1)` and streaming `iter_entries(from_seq=1)` yielding `LogEntry(seq, payload)` records while validating every record's CRC32 checksum.
- Introspection helpers `last_seq` and `size_bytes()` for tracking log position and disk usage.
- Atomic `compact(up_to_seq)` rewriting retained entries to a temporary file and replacing the log with `os.replace`, preserving monotonic sequence numbers.

## Usage
```python
from wal import WriteAheadLog

with WriteAheadLog("events.wal") as wal:
    seq = wal.append(b"put key=value")
    entries = wal.replay(from_seq=seq)
    wal.compact(up_to_seq=seq)
```

## Running Tests
```bash
python -m unittest discover -v
```
