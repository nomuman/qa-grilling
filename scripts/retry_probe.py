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


def valid_trace(data):
    if not isinstance(data, dict) or data.keys() != CASES.keys():
        return False
    for key, steps in CASES.items():
        trace = data[key]
        if not isinstance(trace, list) or len(trace) != len(steps):
            return False
        for snapshot in trace:
            if not isinstance(snapshot, list) or not all(
                isinstance(alias, str) and alias and alias.strip() == alias for alias in snapshot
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check JSON snapshots from standard input")
    if parser.parse_args().check:
        try:
            trace = json.load(sys.stdin, object_pairs_hook=unique_keys)
            if not valid_trace(trace):
                raise ValueError
        except (ValueError, RecursionError, OSError):
            parser.exit(2, "Incomplete or invalid trace. Provide both runs with 2 and 4 alias lists.\n")
        problem = first_mismatch(trace)
        if problem:
            print("Mismatch.", problem)
            return 1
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
