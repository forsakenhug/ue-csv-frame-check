from io import StringIO
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase

from ue_csv_frame_check import count_frames

HEADER = "EVENTS,FrameTime,GPU"
FULL = HEADER + "\n,4.2,3.1\n\"stage, intro\",4.5,3.3\n" + HEADER + "\n[HasHeaderRowAtEnd],1,[platform],Test\n"


class CaptureTest(TestCase):
    def test_complete_footer_and_quoted_event(self):
        self.assertEqual(count_frames(StringIO(FULL)), 2)

    def test_older_plain_capture_without_footer(self):
        self.assertEqual(count_frames(StringIO(HEADER + "\n,4,3\n\n,5,4\n")), 2)

    def test_metadata_is_not_a_frame(self):
        self.assertEqual(count_frames(StringIO(HEADER + "\n,4,3\n[platform],Test\n")), 1)

    def test_rejects_truncated_row_and_non_capture(self):
        for text in (HEADER + "\n,4\n", "foo,bar\n1,2\n"):
            with self.assertRaises(ValueError):
                count_frames(StringIO(text))

    def test_rejects_missing_footer_header_when_declared(self):
        with self.assertRaises(ValueError):
            count_frames(StringIO(HEADER + "\n,4,3\n[HasHeaderRowAtEnd],1\n"))

    def test_dynamic_stat_columns_are_finalized_by_extended_header(self):
        frames = HEADER + "\n,4,3\n,5,4,1\n,6,5,2\n"
        self.assertEqual(count_frames(StringIO(frames + HEADER + ",LateStat\n[HasHeaderRowAtEnd],1\n")), 3)
        with self.assertRaises(ValueError):
            count_frames(StringIO(frames))
        with self.assertRaises(ValueError):
            count_frames(StringIO(frames + ",7,6\n" + HEADER + ",LateStat\n"))

    def test_cli_flags_short_capture(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "capture.csv"
            p.write_text(FULL, encoding="utf-8-sig")
            command = [sys.executable, Path(__file__).with_name("ue_csv_frame_check.py"), p, "--min-frames"]
            good = subprocess.run(command + ["2"], capture_output=True)
            short = subprocess.run(command + ["3"], capture_output=True)
            self.assertEqual(good.returncode, 0)
            self.assertEqual(short.returncode, 1)
            self.assertIn(b"short by 1", short.stdout)
