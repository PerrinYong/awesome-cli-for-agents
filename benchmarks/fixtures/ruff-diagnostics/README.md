# Ruff diagnostic capture

The input in `source.txt` is a deliberately invalid, synthetic Python fixture.
`full.txt` and `json.txt` are stdout from the real Ruff commands recorded in
`provenance.json`. Both commands exit 1 because the fixture contains lint
errors. Capture normalizes line endings to LF and passes the source over stdin
so filenames do not contain local paths.

The benchmark reads the committed captures without invoking Ruff or accessing
the network. It projects JSON to filename, line, column, code and message.
The projection discards fixes, ranges and other metadata, so it is intended
for diagnostic triage.

To recapture with the recorded Ruff version, run from the repository root:

```sh
python3 benchmarks/capture_ruff_fixture.py
python3 benchmarks/measure_cli_compaction.py
python3 -m unittest discover -s benchmarks -p test_measure_cli_compaction.py
```

Use `--ruff PATH` to select a particular Ruff executable.
