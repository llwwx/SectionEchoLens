# SectionEchoLens

**Find repeated prompt sections without altering instructions.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Why

Index normalized explicit sections within each role and across roles. Report exact groups, locations, and redundant supplied token counts. Distinguish repeated mandatory prose from content deliberately marked reusable.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
sectionecholens examples/clean.json
sectionecholens examples/flagged.json --json
```

Or run without installing: `python sectionecholens.py examples/clean.json`.

## Input contract

sections: ordered unique id, role (system/developer/user/assistant), text, optional tokens (measured externally), reusable boolean. Normalization: Unicode NFC, collapse whitespace, preserve case. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from sectionecholens import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
sections: 2
duplicate_groups: 0
unapproved_groups: 0
redundant_known_tokens: 0
redundant_unknown_counts: 0
exit: 0
```
### Flagged fixture

```text
sections: 2
duplicate_groups: 1
unapproved_groups: 1
redundant_known_tokens: 4
redundant_unknown_counts: 0
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

Exact normalized equality, not semantic duplication. No auto-deletion. Mark intentional repeats reusable in every repeated occurrence.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.
