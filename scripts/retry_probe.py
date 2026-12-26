"""Check two interrupted creates using synthetic aliases from an isolated test."""
import argparse
import json
import sys


CASES = {
    "before_save": [
        ("Disconnect before commit", 0),
        ("Retry successfully", 1),
    ],
    "lost_reply": [
        ("Commit once and drop the reply", 1),
        ("Retry successfully", 1),
        ("Restart and replay the same operation", 1),
        ("Deliberately create again with identical content", 2),
    ],
}


def unique_keys(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError
    return data


def is_alias(value):
    return isinstance(value, str) and bool(value) and value.strip() == value


def valid_trace(data):
    if not isinstance(data, dict) or data.keys() != CASES.keys():
        return False
    for key, steps in CASES.items():
        trace = data[key]
        if not isinstance(trace, list) or len(trace) != len(steps):
            return False
        for snapshot in trace:
            if not isinstance(snapshot, list) or not all(
                is_alias(alias) for alias in snapshot
            ):
                return False
    return True


def first_mismatch(data):
    for key, steps in CASES.items():
        for index, (event, expected) in enumerate(steps):
            ids = data[key][index]
            label = f"{key}[{index}] {event}."
            if len(ids) != expected:
                return f"{label} Expected {expected} records, saw {len(ids)}."
            if len(set(ids)) != expected:
                return f"{label} Repeated identity in a single snapshot."
            if key == "lost_reply" and index and data[key][0][0] not in ids:
                return f"{label} Count matches but the original identity disappeared."
    return None


def opened_mismatch(trace, opened):
    # Each completed action should open the post tied to that intent.
    original = trace["lost_reply"][0][0]
    second = next(alias for alias in trace["lost_reply"][3] if alias != original)
    steps = ("before_save[1]", "lost_reply[1]", "lost_reply[2]", "lost_reply[3]")
    expected = (trace["before_save"][1][0], original, original, second)
    for step, target, seen in zip(steps, expected, opened):
        if target != seen:
            reason = "Nothing opened." if seen is None else "Opened a different post."
            return f"{step} {reason}"
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true", help="check JSON snapshots from standard input")
    modes.add_argument("--check-opened", action="store_true",
                       help="also check the post opened after each of the four successful actions")
    args = parser.parse_args()
    if args.check or args.check_opened:
        try:
            trace = json.load(sys.stdin, object_pairs_hook=unique_keys)
            if args.check_opened:
                opened = trace.pop("opened", None) if isinstance(trace, dict) else None
                if not isinstance(opened, list) or len(opened) != 4 or not all(
                    alias is None or is_alias(alias) for alias in opened
                ):
                    parser.exit(2, "Provide four opened aliases. Use null when nothing opened.\n")
            if not valid_trace(trace):
                raise ValueError
        except (ValueError, RecursionError, OSError):
            parser.exit(2, "Incomplete or invalid trace. Provide both runs with 2 and 4 alias lists.\n")
        problem = first_mismatch(trace)
        if not problem and args.check_opened:
            problem = opened_mismatch(trace, opened)
        if problem:
            print("Mismatch.", problem)
            return 1
        if args.check_opened:
            print("Six snapshots and four opened posts match. Verify ownership separately.")
        else:
            print("Six snapshots match. Check the UI and ownership separately.")
        return 0

    print("Two runs. Reset to an empty fixture before each. Observe persisted record IDs.")
    for key, steps in CASES.items():
        for index, (event, expected) in enumerate(steps):
            print(f"{key}[{index}] {event} -> {expected}")
    sample = {"before_save": [[], ["X"]], "lost_reply": [["A"], ["B"], ["B"], ["B", "C"]]}
    print("Synthetic example. Every count matches. Can you spot the replacement?")
    print(json.dumps(sample))
    print(first_mismatch(sample))
    return 0


if __name__ == "__main__":
    sys.exit(main())
