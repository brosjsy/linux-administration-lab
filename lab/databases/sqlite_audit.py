"""Reconcile a synthetic access review and verify a SQLite backup."""
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

EXPECTED = [("acct01", "reports"), ("acct02", "archive")]


def audit(work):
    with closing(sqlite3.connect(work / "access.db")) as source:
        source.execute("PRAGMA foreign_keys=ON")
        source.executescript("""
            CREATE TABLE approved (account TEXT PRIMARY KEY, role TEXT NOT NULL);
            CREATE TABLE actual (account TEXT PRIMARY KEY, role TEXT NOT NULL);
        """)
        with source:
            source.executemany("INSERT INTO approved VALUES (?, ?)", EXPECTED)
            source.executemany("INSERT INTO actual VALUES (?, ?)",
                               [EXPECTED[0], ("acct02", "reports"), ("acct03", "archive")])
        query = "SELECT * FROM actual EXCEPT SELECT * FROM approved ORDER BY account"
        missing = "SELECT * FROM approved EXCEPT SELECT * FROM actual ORDER BY account"
        extra = source.execute(query).fetchall()
        absent = source.execute(missing).fetchall()
        print("Unexpected grants:", extra, "Missing approvals in actual:", absent)
        if extra != [("acct02", "reports"), ("acct03", "archive")] or absent != [EXPECTED[1]]:
            raise RuntimeError("Reconciliation mismatch")
        with closing(sqlite3.connect(work / "review.db")) as snapshot:
            source.backup(snapshot)
        # Rehearse a correction without approving any real changes.
        source.execute("UPDATE actual SET role=? WHERE account=?", ("archive", "acct02"))
        source.rollback()
        if source.execute(query).fetchall() != extra:
            raise RuntimeError("Rollback failed")
    with closing(sqlite3.connect(f"file:{work}/review.db?mode=ro", uri=True)) as restored:
        if restored.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise RuntimeError("Backup integrity failed")
        if restored.execute(query).fetchall() != extra or restored.execute(missing).fetchall() != absent:
            raise RuntimeError("Evidence changed")
    print("PASS SQLite: 2 unexpected grants, 1 missing grant, rollback and backup verified")


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        audit(Path(directory))
