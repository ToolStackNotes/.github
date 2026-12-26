"""No server or service accounts. Run with python -B -m unittest -v."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from threading import Barrier
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from receiver import Conflict, Receipt, accept, create, transaction


class TestInbox(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.file = Path(temp.name) / "synthetic.sqlite"
        create(self.file)

    def records(self):
        with closing(sqlite3.connect(self.file)) as db:
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
            return db.execute("SELECT sender, event, topic FROM jobs ORDER BY job").fetchall()

    def test_retry_after_lost_response(self):
        # End the receiving process after COMMIT, before the receipt is delivered.
        cmd = (
            "import sys; from receiver import accept; "
            "accept(sys.argv[1], 'blue', 'q-14', 'Quote')"
        )
        run = subprocess.run(
            [sys.executable, "-B", "-c", cmd, str(self.file)],
            cwd=Path(__file__).resolve().parent, check=True, timeout=20, capture_output=True,
        )
        self.assertEqual(run.stdout, b"")
        replay = accept(self.file, "blue", "q-14", " quote ")
        self.assertEqual(replay, Receipt(1, "quote", False))
        self.assertEqual(self.records(), [("blue", "q-14", "quote")])

    def test_key_is_scoped_to_source(self):
        one = accept(self.file, "blue", "q-14", "quote")
        two = accept(self.file, "green", "q-14", "support")
        self.assertNotEqual(one.job, two.job)
        self.assertTrue(one.new and two.new)
        self.assertEqual(len(self.records()), 2)

    def test_distinct_id_preserves_case(self):
        a = accept(self.file, "blue", "a7", "quote")
        b = accept(self.file, "blue", "A7", "quote")
        self.assertNotEqual(a.job, b.job)
        self.assertEqual(len(self.records()), 2)

    def test_conflict_leaves_original_intact(self):
        accept(self.file, "blue", "q-14", "quote")
        with self.assertRaises(Conflict):
            accept(self.file, "blue", "q-14", "support")
        self.assertEqual(self.records(), [("blue", "q-14", "quote")])

    def test_bad_inputs_do_not_create_a_job(self):
        for args in [
            ("", "q", "quote"), ("blue", "  ", "support"),
            ("blue", "q ", "quote"), ("blue", "q", "neither"),
            ("blue", "q", ""), ("blue", None, "quote"),
            ("blue", "q", None), ("blue", "q" * 65, "quote"),
        ]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                accept(self.file, *args)
        self.assertEqual(self.records(), [])

    def test_error_before_commit(self):
        with self.assertRaises(RuntimeError):
            with transaction(self.file) as db:
                db.execute("INSERT INTO jobs(sender,event,topic) VALUES ('blue','x','quote')")
                raise RuntimeError("stop before commit")
        self.assertEqual(self.records(), [])
        self.assertTrue(accept(self.file, "blue", "x", "quote").new)

    def parallel(self, topics):
        gate = Barrier(len(topics), timeout=10)

        def receive(topic):
            gate.wait()
            try:
                return accept(self.file, "blue", "q-14", topic)
            except Conflict:
                return None

        with ThreadPoolExecutor(max_workers=len(topics)) as pool:
            return list(pool.map(receive, topics))

    def test_eight_simultaneous_copies(self):
        results = self.parallel(["quote", " Quote "] * 4)
        self.assertEqual(sum(r.new for r in results), 1)
        self.assertEqual({r.job for r in results}, {1})
        self.assertEqual(self.records(), [("blue", "q-14", "quote")])

    def test_conflicting_race(self):
        # Either topic can acquire the first write. Both must never be accepted.
        results = self.parallel(["support", "quote"] * 4)
        saved = [r for r in results if r is not None]
        self.assertEqual(len(saved), 4)
        self.assertEqual(sum(r.new for r in saved), 1)
        self.assertEqual({r.topic for r in saved}, {saved[0].topic})
        self.assertEqual(self.records(), [("blue", "q-14", saved[0].topic)])


if __name__ == "__main__":
    unittest.main()
