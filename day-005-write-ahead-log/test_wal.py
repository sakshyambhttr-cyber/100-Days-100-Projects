import tempfile
import unittest
from pathlib import Path

from wal import CorruptedRecordError, LogEntry, WALError, WriteAheadLog


class WriteAheadLogTests(unittest.TestCase):
    def test_append_and_replay_across_reopen(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = Path(tmpdir) / "events.wal"

            with WriteAheadLog(log_path, sync_on_write=False) as wal:
                self.assertEqual(wal.append(b"set a=1"), 1)
                self.assertEqual(wal.append(b""), 2)
                self.assertEqual(wal.append(b"\x00\xffbinary"), 3)
                self.assertEqual(wal.next_seq, 4)

            with WriteAheadLog(log_path, sync_on_write=False) as wal:
                self.assertEqual(wal.next_seq, 4)
                self.assertEqual(
                    wal.replay(),
                    [
                        LogEntry(seq=1, payload=b"set a=1"),
                        LogEntry(seq=2, payload=b""),
                        LogEntry(seq=3, payload=b"\x00\xffbinary"),
                    ],
                )
                self.assertEqual(
                    wal.replay(from_seq=2),
                    [
                        LogEntry(seq=2, payload=b""),
                        LogEntry(seq=3, payload=b"\x00\xffbinary"),
                    ],
                )
                self.assertEqual(wal.append(b"set b=2"), 4)

    def test_torn_tail_is_truncated_on_recovery(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = Path(tmpdir) / "torn.wal"

            with WriteAheadLog(log_path, sync_on_write=False) as wal:
                wal.append(b"first")
                wal.append(b"second")

            with open(log_path, "ab") as fh:
                fh.write(b"\x00\x00\x00\x10partial")

            with WriteAheadLog(log_path, sync_on_write=False, truncate_torn_tail=True) as wal:
                self.assertEqual(
                    wal.replay(),
                    [
                        LogEntry(seq=1, payload=b"first"),
                        LogEntry(seq=2, payload=b"second"),
                    ],
                )
                self.assertEqual(wal.append(b"third"), 3)

    def test_strict_recovery_rejects_torn_tail(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = Path(tmpdir) / "strict.wal"

            with WriteAheadLog(log_path, sync_on_write=False) as wal:
                wal.append(b"ok")

            with open(log_path, "ab") as fh:
                fh.write(b"\x01\x02")

            with self.assertRaises(CorruptedRecordError):
                WriteAheadLog(log_path, sync_on_write=False, truncate_torn_tail=False)

    def test_mid_file_corruption_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = Path(tmpdir) / "corrupt.wal"

            with WriteAheadLog(log_path, sync_on_write=False) as wal:
                wal.append(b"alpha")
                wal.append(b"beta")

            raw = bytearray(log_path.read_bytes())
            # Flip a byte inside the first record payload.
            raw[17] ^= 0xFF
            log_path.write_bytes(bytes(raw))

            with self.assertRaises(CorruptedRecordError):
                WriteAheadLog(log_path, sync_on_write=False)

    def test_compaction_drops_old_entries_and_preserves_seq(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = Path(tmpdir) / "compact.wal"

            with WriteAheadLog(log_path, sync_on_write=False) as wal:
                wal.append(b"op-1")
                wal.append(b"op-2")
                wal.append(b"op-3")
                removed = wal.compact(up_to_seq=2)
                self.assertEqual(removed, 2)
                self.assertEqual(wal.replay(), [LogEntry(seq=3, payload=b"op-3")])
                self.assertEqual(wal.append(b"op-4"), 4)

            with WriteAheadLog(log_path, sync_on_write=False) as wal:
                self.assertEqual(
                    wal.replay(),
                    [
                        LogEntry(seq=3, payload=b"op-3"),
                        LogEntry(seq=4, payload=b"op-4"),
                    ],
                )

    def test_validation_and_closed_state(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = Path(tmpdir) / "closed.wal"
            wal = WriteAheadLog(log_path, sync_on_write=False)
            with self.assertRaises(TypeError):
                wal.append("not-bytes")  # type: ignore[arg-type]
            wal.close()
            with self.assertRaises(WALError):
                wal.append(b"after-close")
            with self.assertRaises(WALError):
                wal.replay()

    def test_iter_entries_last_seq_and_size_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = Path(tmpdir) / "stream.wal"

            with WriteAheadLog(log_path, sync_on_write=False) as wal:
                self.assertEqual(wal.last_seq, 0)
                self.assertEqual(wal.size_bytes(), 0)

                wal.append(b"one")
                wal.append(b"two")
                wal.append(b"three")

                self.assertEqual(wal.last_seq, 3)
                self.assertEqual(wal.size_bytes(), log_path.stat().st_size)

                streamed = list(wal.iter_entries(from_seq=2))
                self.assertEqual(
                    streamed,
                    [
                        LogEntry(seq=2, payload=b"two"),
                        LogEntry(seq=3, payload=b"three"),
                    ],
                )
                self.assertEqual(wal.append(b"four"), 4)

            wal.close()
            with self.assertRaises(WALError):
                list(wal.iter_entries())


if __name__ == "__main__":
    unittest.main()
