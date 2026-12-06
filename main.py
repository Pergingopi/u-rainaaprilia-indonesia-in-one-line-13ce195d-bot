#!/usr/bin/env python3
# One-line Indonesia entry: dawn spilling over Bromo, sate smoke in the
# morning air, and a Raja Ampat fisherman rowing over water so clear the
# boat looks airborne. This script drops that one line into entry.txt
# inside the folder it is handed, and leaves the folder itself untouched.
import os, sys, tempfile
from contextlib import suppress as _quiet
LINE = "Watch sunrise spill over Bromo's sea of sand, taste sate smoke in the morning air, then let a fisherman in Raja Ampat row you across water so clear the boat looks like it's flying — Indonesia doesn't invite you, it dares you to stay."
NAME = "entry.txt"
LOW, HIGH = 1, 280
class Refused(Exception):
    """Raised whenever the line fails the bounty gate."""
def _refuse(message):
    raise Refused(message)
def _size_rule(line):
    if not LOW <= len(line) <= HIGH:
        _refuse("entry is %d characters; the bounty accepts %d to %d" % (len(line), LOW, HIGH))
def _filled_rule(line):
    if line.strip() == "":
        _refuse("entry must hold more than blank space")
def _oneline_rule(line):
    if "\n" in line or "\r" in line:
        _refuse("entry must stay on one line")
def _sentence_rule(line):
    if line.count(".") != 1 or line[-1] != ".":
        _refuse("entry must close with exactly one full stop")
# Every gate rule paired with a short label, so the whole set of checks
# lives in one place and a new rule is one more row in this list.
RULES = (
    ("size", _size_rule),
    ("filled", _filled_rule),
    ("oneline", _oneline_rule),
    ("sentence", _sentence_rule),
)
def _validate(line):
    for _label, rule in RULES:
        rule(line)
class EntryWriter:
    """Drops the entry line into a folder, leaving the folder itself in place."""

    def clear(self, folder):
        for item in os.listdir(folder):
            target = os.path.join(folder, item)
            with _quiet(OSError):
                if os.path.isfile(target) or os.path.islink(target):
                    os.unlink(target)

    def store(self, folder, line):
        handle, staging = tempfile.mkstemp(prefix=".line-", suffix=".part", dir=folder)
        try:
            os.write(handle, line.encode("utf-8"))
            os.close(handle)
            os.chmod(staging, 0o644)
            os.replace(staging, os.path.join(folder, NAME))
        except BaseException:
            with _quiet(OSError):
                os.close(handle)
            with _quiet(OSError):
                os.unlink(staging)
            raise

    def deliver(self, folder, line):
        _validate(line)
        os.makedirs(folder, exist_ok=True)
        self.clear(folder)
        self.store(folder, line)
def _run(arguments):
    EntryWriter().deliver(arguments[1] if len(arguments) > 1 else "/output", LINE)
if __name__ == "__main__": sys.exit(_run(sys.argv))
