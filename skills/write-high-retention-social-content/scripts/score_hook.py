#!/usr/bin/env python3
"""Score a hook with the SCOPE+ editorial rubric.

SCOPE+ is a deterministic preflight filter, not a performance prediction.
The module exposes ``evaluate_hook`` for tests/automation and a CLI for human use.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Mapping, Sequence

DIMENSIONS = ("specificity", "consequence", "open_tension", "proof", "ease")
GATES = ("audience_fit", "platform_fit", "integrity")


@dataclass(frozen=True)
class HookEvaluation:
    raw_score: int
    effective_score: int
    max_score: int
    decision: str
    gates: dict[str, bool]
    scores: dict[str, int]
    caps: list[str]
    required_revisions: list[str]
    notes: list[str]


def _validate_score(name: str, value: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer from 0 to 3")
    if value < 0 or value > 3:
        raise ValueError(f"{name} must be from 0 to 3, got {value}")
    return value


def _validate_gate(name: str, value: bool) -> bool:
    if not isinstance(value, bool):
        raise ValueError(f"{name} must be true or false")
    return value


def evaluate_hook(
    scores: Mapping[str, int],
    gates: Mapping[str, bool],
    *,
    factual_claim: bool = False,
    bold_claim: bool = False,
) -> HookEvaluation:
    """Evaluate a hook using SCOPE+ and its hard gates/caps."""
    normalized_scores = {name: _validate_score(name, scores[name]) for name in DIMENSIONS}
    normalized_gates = {name: _validate_gate(name, gates[name]) for name in GATES}

    raw = sum(normalized_scores.values())
    effective = raw
    caps: list[str] = []
    revisions: list[str] = []
    notes: list[str] = []

    if (factual_claim or bold_claim) and normalized_scores["proof"] == 0:
        effective = min(effective, 9)
        caps.append("Factual or bold claim with Proof = 0: score capped at 9.")
        revisions.append("Add immediate evidence or reduce the force of the claim.")

    if normalized_scores["open_tension"] == 3 and normalized_scores["specificity"] <= 1:
        effective = min(effective, 9)
        caps.append("Open tension = 3 with Specificity <= 1: score capped at 9 for clickbait risk.")
        revisions.append("Reveal the subject and consequence; keep only one bounded element unresolved.")

    if normalized_scores["consequence"] <= 1:
        revisions.append("Move the audience-specific consequence or stake into the opening.")

    if normalized_scores["proof"] <= 1:
        notes.append("Plan the first proof for the next sentence, shot, or screen.")

    if not normalized_gates["integrity"]:
        decision = "BLOCK"
        revisions.append("Resolve the integrity or promise-match failure before publication.")
    elif normalized_scores["ease"] == 0:
        decision = "DISCARD"
        revisions.append("Rewrite for first-pass comprehension.")
    elif not normalized_gates["audience_fit"] or not normalized_gates["platform_fit"]:
        decision = "ADAPT"
        if not normalized_gates["audience_fit"]:
            revisions.append("Narrow or reframe the hook for the audience that values the payoff.")
        if not normalized_gates["platform_fit"]:
            revisions.append("Rebuild the opening for the actual placement, duration, and modality.")
    elif effective >= 13:
        decision = "TEST_CANDIDATE"
    elif effective >= 10:
        decision = "REVISE_THEN_TEST"
    elif effective >= 7:
        decision = "STRUCTURAL_REWRITE"
    else:
        decision = "DISCARD"

    notes.append("SCOPE+ filters drafts; it does not predict the winning variant.")

    return HookEvaluation(
        raw_score=raw,
        effective_score=effective,
        max_score=15,
        decision=decision,
        gates=normalized_gates,
        scores=normalized_scores,
        caps=caps,
        required_revisions=_dedupe(revisions),
        notes=_dedupe(notes),
    )


def _dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out


def _parse_bool(value: str) -> bool:
    lowered = value.strip().lower()
    if lowered in {"1", "true", "yes", "y", "pass"}:
        return True
    if lowered in {"0", "false", "no", "n", "fail"}:
        return False
    raise argparse.ArgumentTypeError(f"Expected true/false, got {value!r}")


def _load_json(path: str) -> dict:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise SystemExit(f"File not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON in {path}: {exc}") from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-json", help="JSON file with scores, gates, factual_claim, and bold_claim.")
    for name in DIMENSIONS:
        parser.add_argument(f"--{name.replace('_', '-')}", type=int)
    for name in GATES:
        parser.add_argument(f"--{name.replace('_', '-')}", type=_parse_bool)
    parser.add_argument("--factual-claim", action="store_true")
    parser.add_argument("--bold-claim", action="store_true")
    parser.add_argument("--json", action="store_true", dest="as_json")
    return parser


def _payload_from_args(args: argparse.Namespace) -> dict:
    if args.input_json:
        payload = _load_json(args.input_json)
        return payload

    missing = [name for name in DIMENSIONS + GATES if getattr(args, name) is None]
    if missing:
        raise SystemExit("Missing arguments: " + ", ".join(missing))
    return {
        "scores": {name: getattr(args, name) for name in DIMENSIONS},
        "gates": {name: getattr(args, name) for name in GATES},
        "factual_claim": args.factual_claim,
        "bold_claim": args.bold_claim,
    }


def _render(result: HookEvaluation) -> str:
    lines = [
        f"SCOPE+ {result.effective_score}/{result.max_score} "
        f"(raw {result.raw_score}) — {result.decision}",
        "Scores: " + ", ".join(f"{k}={v}" for k, v in result.scores.items()),
        "Gates: " + ", ".join(f"{k}={'PASS' if v else 'FAIL'}" for k, v in result.gates.items()),
    ]
    if result.caps:
        lines.append("Caps:")
        lines.extend(f"- {item}" for item in result.caps)
    if result.required_revisions:
        lines.append("Required revisions:")
        lines.extend(f"- {item}" for item in result.required_revisions)
    lines.append("Notes:")
    lines.extend(f"- {item}" for item in result.notes)
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    payload = _payload_from_args(args)
    try:
        result = evaluate_hook(
            payload["scores"],
            payload["gates"],
            factual_claim=bool(payload.get("factual_claim", False)),
            bold_claim=bool(payload.get("bold_claim", False)),
        )
    except (KeyError, ValueError, TypeError) as exc:
        raise SystemExit(f"Invalid SCOPE+ input: {exc}") from exc

    if args.as_json:
        print(json.dumps(asdict(result), ensure_ascii=False, indent=2))
    else:
        print(_render(result))
    return 1 if result.decision in {"BLOCK", "DISCARD"} else 0


if __name__ == "__main__":
    raise SystemExit(main())
