"""An offline inbox experiment. All identifiers and topic names are fictional."""
from contextlib import closing, contextmanager
from dataclasses import dataclass
from pathlib import Path
import sqlite3
import tempfile


@dataclass(frozen=True)
class Receipt:
    job: int
    topic: str
    new: bool


class Conflict(ValueError):
    """The sender repeated a key with a different request."""


@contextmanager
def transaction(file):
    # Each call has its own connection. This is not a lock in Python.
    with closing(sqlite3.connect(file, isolation_level=None, timeout=5)) as db:
        db.execute("PRAGMA synchronous=FULL")
        db.execute("BEGIN IMMEDIATE")
        try:
            yield db
            db.execute("COMMIT")
        except BaseException:
            if db.in_transaction:
                db.execute("ROLLBACK")
            raise


def create(file):
    with transaction(file) as db:
        db.execute("""
            CREATE TABLE jobs (
                job INTEGER PRIMARY KEY,
                sender TEXT NOT NULL,
                event TEXT NOT NULL,
                topic TEXT NOT NULL CHECK (topic IN ('quote', 'support')),
                UNIQUE(sender, event)
            )
        """)


def accept(file, sender, event, requested_topic):
    # Keep IDs exact. Normalize just the one business field in this example.
    if not all(isinstance(s, str) and s.strip() == s and 1 <= len(s) <= 64
               for s in (sender, event)):
        raise ValueError("IDs must be nonempty and free of surrounding spaces")
    if not isinstance(requested_topic, str) or len(requested_topic) > 64:
        raise ValueError("Expected a short topic")
    topic = requested_topic.strip().lower()
    if topic not in ("quote", "support"):
        raise ValueError("Expected quote or support")

    with transaction(file) as db:
        added = db.execute("""
            INSERT INTO jobs(sender, event, topic) VALUES (?, ?, ?)
            ON CONFLICT(sender, event) DO NOTHING
        """, (sender, event, topic)).rowcount
        job, stored = db.execute(
            "SELECT job, topic FROM jobs WHERE sender=? AND event=?",
            (sender, event),
        ).fetchone()
        if stored != topic:
            raise Conflict("Same sender and event, different topic")
    # By now the transaction has committed and the connection has closed.
    return Receipt(job, stored, bool(added))


def example():
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "demo.sqlite"
        create(file)
        print("First delivery:", accept(file, "blue", "q-14", "Quote"))
        print("Retry:", accept(file, "blue", "q-14", " quote "))
        try:
            accept(file, "blue", "q-14", "support")
        except Conflict:
            print("Changed topic: rejected without changing the job")
        print("Other sender:", accept(file, "green", "q-14", "support"))


if __name__ == "__main__":
    example()
