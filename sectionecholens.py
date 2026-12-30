"""Find repeated prompt sections without altering instructions."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _finite_float(value):
    parsed = float(value)
    if not math.isfinite(parsed):
        raise ValueError(f"number out of range: {value}")
    return parsed


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "SectionEchoLens"
TAGLINE = "Find repeated prompt sections without altering instructions."


def analyze(data, base_dir):
    import unicodedata
    from collections import defaultdict

    scope = data.get("scope", "prompt")
    if scope not in ("prompt", "role"):
        raise ValueError("scope must be prompt or role")
    groups = defaultdict(list)
    roles_by_text = defaultdict(set)
    seen = set()
    for r in rows(data, "sections"):
        k = r["id"]
        role = r["role"]
        s = r["text"]
        reusable = r.get("reusable", False)
        tok = r.get("tokens")
        if (
            not isinstance(k, str)
            or not k
            or k in seen
            or role not in ("system", "developer", "user", "assistant")
            or not isinstance(s, str)
            or not isinstance(reusable, bool)
        ):
            raise ValueError("invalid section")
        if tok is not None:
            integer(tok, 0, 10**9)
        seen.add(k)
        norm = " ".join(unicodedata.normalize("NFC", s).split())
        if not norm:
            raise ValueError("empty section")
        key = (norm, role if scope == "role" else None)
        groups[key].append({"id": k, "role": role, "tokens": tok, "reusable": reusable})
        if scope == "role":
            roles_by_text[norm].add(role)
    if not seen:
        raise ValueError("need sections")
    repeated = []
    bad = 0
    tokens = 0
    unknown = 0
    for (norm, _), g in groups.items():
        if len(g) < 2:
            continue
        intentional = all(x["reusable"] for x in g)
        extra = [x["tokens"] for x in g[1:]]
        if not intentional:
            bad += 1
            tokens += sum(v for v in extra if v is not None)
            unknown += sum(v is None for v in extra)
        repeated.append(
            {
                "digest": hashlib.sha256(norm.encode()).hexdigest(),
                "occurrences": g,
                "intentional": intentional,
                "roles": sorted({x["role"] for x in g}),
            }
        )
    result = report(
        not bad,
        {
            "sections": len(seen),
            "duplicate_groups": len(repeated),
            "unapproved_groups": bad,
            "redundant_known_tokens": tokens,
            "redundant_unknown_counts": unknown,
        },
        {"groups": repeated},
    )
    if scope == "role":
        cross = [
            {"digest": hashlib.sha256(norm.encode()).hexdigest(), "roles": sorted(roles)}
            for norm, roles in roles_by_text.items()
            if len(roles) > 1
        ]
        result["summary"]["cross_role_texts"] = len(cross)
        result["details"]["cross_role"] = cross
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
            parse_float=_finite_float,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, ArithmeticError, OSError, RecursionError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
