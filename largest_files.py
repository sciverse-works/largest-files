"""List the largest regular files in a directory tree."""

import argparse
import heapq
import os
from pathlib import Path
import stat
import sys


def is_link(info: os.stat_result) -> bool:
    attributes = getattr(info, "st_file_attributes", 0)
    return stat.S_ISLNK(info.st_mode) or bool(
        attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")
    try:
        root = args.directory.lstat()
        if is_link(root) or not stat.S_ISDIR(root.st_mode):
            parser.error("directory must be a regular directory")
    except OSError as error:
        parser.error(str(error))

    largest: list[tuple[int, str]] = []
    error_count = 0

    def report_error(error: OSError) -> None:
        nonlocal error_count
        error_count += 1
        print(f"Scan warning: {error}", file=sys.stderr)

    for directory, folders, names in os.walk(args.directory, onerror=report_error):
        pending = []
        for name in folders:
            try:
                if not is_link((Path(directory) / name).lstat()):
                    pending.append(name)
            except OSError as error:
                report_error(error)
        folders[:] = pending
        for name in names:
            path = Path(directory) / name
            try:
                info = path.lstat()
            except OSError as error:
                report_error(error)
                continue
            if is_link(info) or not stat.S_ISREG(info.st_mode):
                continue
            entry = (info.st_size, str(path))
            if len(largest) < args.limit:
                heapq.heappush(largest, entry)
            elif entry > largest[0]:
                heapq.heapreplace(largest, entry)

    for size, path in sorted(largest, reverse=True):
        print(f"{size}\t{path}")
    return int(error_count > 0)


if __name__ == "__main__":
    raise SystemExit(main())
