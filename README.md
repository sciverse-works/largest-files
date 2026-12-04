# Largest Files

Find the files with the largest logical sizes in a directory and its subdirectories. Each line contains a byte count and a file path separated by a tab, largest first. The scan reads metadata and leaves file contents untouched.

```sh
python largest_files.py Downloads --limit 10
```

Python 3.10+ is sufficient. No third-party packages are needed. The default limit is 20. Symbolic links and Windows reparse points, including junctions, are skipped. Hard-linked file names are listed individually. Reported sizes can differ from allocated disk space, for example for sparse or compressed files.

Exit codes are 0 for a completed scan, 1 when some entries could not be scanned, and 2 for invalid arguments or an invalid root directory.
