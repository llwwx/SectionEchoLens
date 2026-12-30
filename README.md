<div align="center">

<img src="assets/banner.svg" alt="SectionEchoLens · Which echoes cost extra tokens?" width="100%">

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/SectionEchoLens/actions/workflows/ci.yml)

</div>

**Find repeated prompt sections by role, normalize whitespace and estimate redundant tokens without conflating shared instructions across roles.**

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

## One-minute demo

The same instruction occurs once in system and twice in developer. Only the second developer occurrence contributes to the within-role token estimate.

From the checkout with Python 3.11 or later

```bash
python sectionecholens.py examples/roles.json --json
```

[Input](examples/roles.json) → [Full report](examples/roles.report.json) · `REVIEW` · exit `1`.

<details>
<summary>Inspect the JSON example</summary>

Reported `summary`

```json
{
  "sections": 3,
  "duplicate_groups": 1,
  "unapproved_groups": 1,
  "redundant_known_tokens": 3,
  "redundant_unknown_counts": 0,
  "cross_role_texts": 1
}
```

</details>

<img src="assets/concept.svg" alt="Only the later developer section c adds three redundant tokens. Section a belongs to the system role and is counted separately." width="100%">

> Inspect sections b and c together. Compare the shared text across roles separately before deciding which instructions to keep.

## What gets counted as a repeat?

Choose `scope: "role"` to group by normalized text and role. The first occurrence in each role is the baseline. The remaining occurrences contribute their supplied token counts unless every item in that group is marked `reusable: true`. Missing token counts are tracked separately. The example counts 3 known tokens instead of the prompt-wide 7.

`details.cross_role` lists digests and roles for shared text. These entries alone do not trigger review in role scope. Omit the option or use `"prompt"` to compare across roles. Both modes keep text out of reports and leave the prompt intact. Review meaning before deleting anything.

## Why SectionEchoLens?

- System text reappears in a user turn.
- Whitespace disguises repetition.
- A repeated section lacks approval.

## How it works

Index normalized explicit sections within each role and across roles. Report exact groups, locations, and redundant supplied token counts. Distinguish repeated mandatory prose from content deliberately marked reusable.

## Quick start

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python sectionecholens.py examples/clean.json
python -m pip install .
sectionecholens examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
sectionecholens examples/flagged.json
```

<img src="assets/demo.svg" alt="SectionEchoLens terminal runs, clean.json exits 0 and flagged.json exits 1" width="100%">

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from sectionecholens import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["sections"][1]["text"] = "Use structured output"
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "sections": 2,
  "duplicate_groups": 1,
  "unapproved_groups": 1,
  "redundant_known_tokens": 4,
  "redundant_unknown_counts": 0
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
sectionecholens examples/clean.json --json > report.json
```

## Input and output

sections: ordered unique id, role (system/developer/user/assistant), text, optional tokens (measured externally), reusable boolean. Normalization: Unicode NFC, collapse whitespace, preserve case.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `sections` | array (2) | array (2) |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `sections` | `2` | `2` |
| `duplicate_groups` | `0` | `1` |
| `unapproved_groups` | `0` | `1` |
| `redundant_known_tokens` | `0` | `4` |
| `redundant_unknown_counts` | `0` | `0` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
sectionecholens [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

Exact normalized equality, not semantic duplication. No auto-deletion. Mark intentional repeats reusable in every repeated occurrence.

## Development

<img src="assets/badges.svg" alt="Python 3.11+, standard library, v0.1.0, 0BSD" width="490">

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
