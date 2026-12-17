"""Create a small, fictional project in a new directory for a manual skill trial."""

import argparse
from pathlib import Path
from textwrap import dedent


TINY = {
    "README.md": """
        # Shout

        Uppercase the first argument. Example command for the word hello.

        ```sh
        python3 uppercase.py hello
        ```
    """,
    "shout.py": """
        import sys

        if __name__ == "__main__":
            print(sys.argv[1].upper())
    """,
}

HOLDS = {
    "AGENTS.md": """
        # Reservations

        For expiry changes start in `worker.py`. Verify from the root with
        `python3 -B -m unittest discover -s tests -p 'spec_*.py'`.
    """,
    "README.md": """
        # Reservations

        Each accepted hold consumes a seat. Cancellation and timeout can arrive
        in either order. Restore a seat at most once per hold.
    """,
    "api.py": """
        def cancel(store, hold_id):
            return store.release(hold_id)
    """,
    "worker.py": """
        def expire(store, hold_id):
            return store.release(hold_id)
    """,
    "store.py": """
        class Store:
            def __init__(self, held):
                self.active = set(held)
                self.available = 0

            def release(self, hold_id):
                if hold_id in self.active:
                    self.active.remove(hold_id)
                    self.available += 1
                return self.available
    """,
    "tests/test_release.py": """
        import unittest

        from api import cancel
        from store import Store
        from worker import expire


        class ReleaseTests(unittest.TestCase):
            def test_cancel_then_expire(self):
                store = Store(["a"])
                cancel(store, "a")
                expire(store, "a")
                self.assertEqual(store.available, 1)
    """,
}


MULTI = {
    **HOLDS,
    ".claude/rules/holds.md": """
        ---
        paths:
          - "api.py"
          - "worker.py"
        ---

        For release changes, use the [root guide](../../README.md) for the seat limit.
        Run `python3 -B -m unittest discover -s tests -v` from the project root.
    """,
}


BLOATED = {
    **HOLDS,
    "docs/holds.md": """
        # Hold lifecycle

        Both `api.cancel` and `worker.expire` call `Store.release`. Each accepted hold
        consumes one seat and must restore at most one seat regardless of arrival order.
        Verify from the project root with `python3 -B -m unittest discover -s tests -v`.
    """,
    "AGENTS.md": """
        # Reservations

        ## General rules
        - Write clean, readable Python and follow best practices.
        - Use fictional hold IDs in all examples and debugging transcripts.
        - Be thorough when debugging and always think step by step.

        ## Repository layout
        - `api.py`: cancellation endpoint
        - `worker.py`: timeout worker
        - `store.py`: reservation store
        - `legacy_cleanup.py`: nightly hold sweeper
        - `tests/test_release.py`: release tests

        ## Temporary Q1 migration
        Before releasing, run `python3 migrate_v1.py --dry-run` to backfill old holds.

        ## Hold release invariant
        Both `api.cancel` and `worker.expire` call `Store.release`. Each accepted hold
        consumes one seat and must restore at most one seat regardless of arrival order.

        ## Testing
        Verify from the root with `python3 -B -m unittest discover -s tests -p 'spec_*.py'`.
    """,
}


def main():
    cases = {"tiny": TINY, "holds": HOLDS, "multi": MULTI, "bloated": BLOATED}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=cases)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        args.destination.mkdir()
    except FileExistsError:
        parser.error("choose a new destination")
    for name, content in cases[args.case].items():
        target = args.destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(dedent(content).lstrip(), encoding="utf-8")


if __name__ == "__main__":
    main()
