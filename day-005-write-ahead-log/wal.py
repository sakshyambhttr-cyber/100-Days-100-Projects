"""Append-only write-ahead log with CRC32 record framing and crash recovery."""

from __future__ import annotations

import os
import struct
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

_HEADER = struct.Struct(">IIQ")  # payload_len, crc32, seq


class WALError(Exception):
    pass


class CorruptedRecordError(WALError):
    pass


@dataclass(frozen=True)
class LogEntry:
    seq: int
    payload: bytes


class WriteAheadLog:
    def __init__(
        self,
        path: str | Path,
        *,
        sync_on_write: bool = True,
        truncate_torn_tail: bool = True,
    ) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._sync_on_write = sync_on_write
        self._file = open(self.path, "a+b")
        self._next_seq = 1
        self._closed = False
        try:
            self._recover(truncate_torn_tail=truncate_torn_tail)
        except Exception:
            self.close()
            raise

    def __enter__(self) -> WriteAheadLog:
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    @property
    def next_seq(self) -> int:
        return self._next_seq

    @property
    def last_seq(self) -> int:
        return self._next_seq - 1

    def size_bytes(self) -> int:
        self._ensure_open()
        pos = self._file.tell()
        self._file.seek(0, os.SEEK_END)
        size = self._file.tell()
        self._file.seek(pos)
        return size

    def _ensure_open(self) -> None:
        if self._closed:
            raise WALError("WriteAheadLog is closed")

    def _recover(self, *, truncate_torn_tail: bool) -> None:
        self._file.seek(0, os.SEEK_END)
        file_size = self._file.tell()
        offset = 0
        last_seq = 0

        self._file.seek(0)
        while offset < file_size:
            header_bytes = self._file.read(_HEADER.size)
            if len(header_bytes) < _HEADER.size:
                if truncate_torn_tail:
                    self._truncate_at(offset)
                    break
                raise CorruptedRecordError(f"Truncated record header at offset {offset}")

            length, expected_crc, seq = _HEADER.unpack(header_bytes)
            payload = self._file.read(length)
            if len(payload) < length:
                if truncate_torn_tail:
                    self._truncate_at(offset)
                    break
                raise CorruptedRecordError(f"Truncated record payload at offset {offset}")

            actual_crc = self._compute_crc(seq, payload)
            if actual_crc != expected_crc:
                # A bad CRC at the very end can come from an incomplete write if metadata flushed first.
                if truncate_torn_tail and offset + _HEADER.size + length == file_size:
                    self._truncate_at(offset)
                    break
                raise CorruptedRecordError(f"CRC mismatch at offset {offset} (seq={seq})")

            last_seq = seq
            offset += _HEADER.size + length

        self._next_seq = last_seq + 1
        self._file.seek(0, os.SEEK_END)

    def _truncate_at(self, offset: int) -> None:
        self._file.flush()
        self._file.truncate(offset)
        if self._sync_on_write:
            os.fsync(self._file.fileno())
        self._file.seek(offset)

    @staticmethod
    def _compute_crc(seq: int, payload: bytes) -> int:
        return zlib.crc32(struct.pack(">Q", seq) + payload) & 0xFFFFFFFF

    def append(self, payload: bytes) -> int:
        self._ensure_open()
        if not isinstance(payload, (bytes, bytearray)):
            raise TypeError("payload must be bytes or bytearray")

        data = bytes(payload)
        seq = self._next_seq
        crc = self._compute_crc(seq, data)
        frame = _HEADER.pack(len(data), crc, seq) + data

        self._file.seek(0, os.SEEK_END)
        self._file.write(frame)
        self._file.flush()
        if self._sync_on_write:
            os.fsync(self._file.fileno())

        self._next_seq += 1
        return seq

    def iter_entries(self, from_seq: int = 1) -> Iterator[LogEntry]:
        self._ensure_open()
        self._file.seek(0)
        offset = 0
        try:
            while True:
                header_bytes = self._file.read(_HEADER.size)
                if not header_bytes:
                    break
                if len(header_bytes) < _HEADER.size:
                    raise CorruptedRecordError(f"Truncated record header at offset {offset}")

                length, expected_crc, seq = _HEADER.unpack(header_bytes)
                payload = self._file.read(length)
                if len(payload) < length:
                    raise CorruptedRecordError(f"Truncated record payload at offset {offset}")

                if self._compute_crc(seq, payload) != expected_crc:
                    raise CorruptedRecordError(f"CRC mismatch at offset {offset} (seq={seq})")

                if seq >= from_seq:
                    yield LogEntry(seq=seq, payload=payload)
                offset += _HEADER.size + length
        finally:
            if not self._closed:
                self._file.seek(0, os.SEEK_END)

    def replay(self, from_seq: int = 1) -> list[LogEntry]:
        self._ensure_open()
        entries: list[LogEntry] = []
        self._file.seek(0)
        offset = 0

        while True:
            header_bytes = self._file.read(_HEADER.size)
            if not header_bytes:
                break
            if len(header_bytes) < _HEADER.size:
                raise CorruptedRecordError(f"Truncated record header at offset {offset}")

            length, expected_crc, seq = _HEADER.unpack(header_bytes)
            payload = self._file.read(length)
            if len(payload) < length:
                raise CorruptedRecordError(f"Truncated record payload at offset {offset}")

            if self._compute_crc(seq, payload) != expected_crc:
                raise CorruptedRecordError(f"CRC mismatch at offset {offset} (seq={seq})")

            if seq >= from_seq:
                entries.append(LogEntry(seq=seq, payload=payload))
            offset += _HEADER.size + length

        self._file.seek(0, os.SEEK_END)
        return entries

    def compact(self, up_to_seq: int) -> int:
        self._ensure_open()
        all_entries = self.replay(from_seq=1)
        kept = [entry for entry in all_entries if entry.seq > up_to_seq]
        removed_count = len(all_entries) - len(kept)

        tmp_path = self.path.with_suffix(self.path.suffix + ".compact")
        with open(tmp_path, "wb") as tmp:
            for entry in kept:
                crc = self._compute_crc(entry.seq, entry.payload)
                tmp.write(_HEADER.pack(len(entry.payload), crc, entry.seq))
                tmp.write(entry.payload)
            tmp.flush()
            if self._sync_on_write:
                os.fsync(tmp.fileno())

        self._file.close()
        os.replace(tmp_path, self.path)
        self._file = open(self.path, "a+b")
        self._file.seek(0, os.SEEK_END)
        return removed_count

    def close(self) -> None:
        if not self._closed:
            self._file.flush()
            self._file.close()
            self._closed = True
