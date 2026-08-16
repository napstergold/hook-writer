#!/usr/bin/env python3
"""Audit a JSON hook slate for structural diversity and obvious duplication.

Expected input:
{
  "candidates": [
    {
      "hook": "...",
      "angle": "hidden cost",
      "driver": "relevance",
      "disclosure_mode": "contradiction-first",
      "proof_mode": "dashboard",
      "modality": "spoken+visual"
    }
  ]
}
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

TOKEN_RE = re.compile(r"[\w’'-]+", re.UNICODE)
STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "for", "from", "i", "in", "is", "it",
    "of", "on", "or", "our", "that", "the", "this", "to", "was", "we", "with", "you", "your",
    "а", "без", "бы", "в", "во", "для", "до", "и", "из", "или", "к", "как", "мы", "на", "не", "но",
    "о", "по", "с", "со", "у", "что", "это", "я",
}
REQUIRED_FIELDS = ("hook", "angle", "driver", "disclosure_mode", "proof_mode", "modality")


@dataclass(frozen=True)
class SlateWarning:
    code: str
    severity: str
    candidates: list[int]
    message: str


def _tokens(text: str) -> set[str]:
    return {
        token.lower().strip("’'-")
        for token in TOKEN_RE.findall(text)
        if token.lower().strip("’'-") not in STOPWORDS and len(token.strip("’'-")) > 2
    }


def jaccard(a: str, b: str) -> float:
    ta, tb = _tokens(a), _tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def _normalize(text: str) -> str:
    return " ".join(token.lower().strip("’'-") for token in TOKEN_RE.findall(text))


def audit_slate(
    candidates: Sequence[Mapping[str, Any]],
    *,
    minimum_candidates: int = 8,
    minimum_disclosure_modes: int = 5,
    similarity_threshold: float = 0.72,
) -> list[SlateWarning]:
    warnings: list[SlateWarning] = []
    if len(candidates) < minimum_candidates:
        warnings.append(SlateWarning(
            "TOO_FEW_CANDIDATES", "medium", list(range(1, len(candidates) + 1)),
            f"Studio mode expects at least {minimum_candidates} candidates; found {len(candidates)}.",
        ))

    normalized_hooks: dict[str, int] = {}
    genomes: dict[tuple[str, ...], int] = {}
    disclosure_modes: set[str] = set()
    angles: set[str] = set()
    proof_modes: set[str] = set()
    modalities: set[str] = set()

    for idx, candidate in enumerate(candidates, start=1):
        if not isinstance(candidate, Mapping):
            warnings.append(SlateWarning("INVALID_CANDIDATE", "high", [idx], "Each candidate must be a JSON object."))
            continue
        missing = [field for field in REQUIRED_FIELDS if not isinstance(candidate.get(field), str) or not candidate.get(field, "").strip()]
        if missing:
            warnings.append(SlateWarning(
                "MISSING_FIELDS", "high", [idx], "Missing or empty fields: " + ", ".join(missing),
            ))
            continue

        hook = str(candidate["hook"]).strip()
        normalized = _normalize(hook)
        if normalized in normalized_hooks:
            warnings.append(SlateWarning(
                "EXACT_DUPLICATE", "high", [normalized_hooks[normalized], idx], "The hook text is an exact normalized duplicate.",
            ))
        else:
            normalized_hooks[normalized] = idx

        genome = tuple(str(candidate[field]).strip().lower() for field in ("angle", "driver", "disclosure_mode", "proof_mode", "modality"))
        if genome in genomes:
            warnings.append(SlateWarning(
                "DUPLICATE_GENOME", "medium", [genomes[genome], idx],
                "The candidates use the same angle, driver, disclosure, proof, and modality. Change an upstream structure, not only wording.",
            ))
        else:
            genomes[genome] = idx

        disclosure_modes.add(genome[2])
        angles.add(genome[0])
        proof_modes.add(genome[3])
        modalities.add(genome[4])

    for i, left in enumerate(candidates):
        if not isinstance(left, Mapping) or not isinstance(left.get("hook"), str):
            continue
        for j in range(i + 1, len(candidates)):
            right = candidates[j]
            if not isinstance(right, Mapping) or not isinstance(right.get("hook"), str):
                continue
            similarity = jaccard(str(left["hook"]), str(right["hook"]))
            if similarity >= similarity_threshold and _normalize(str(left["hook"])) != _normalize(str(right["hook"])):
                warnings.append(SlateWarning(
                    "NEAR_DUPLICATE", "medium", [i + 1, j + 1],
                    f"Hook token overlap is {similarity:.0%}. Check whether these are synonym variants rather than different information structures.",
                ))

    if len(disclosure_modes) < minimum_disclosure_modes and candidates:
        warnings.append(SlateWarning(
            "LOW_DISCLOSURE_DIVERSITY", "medium", [],
            f"Use at least {minimum_disclosure_modes} disclosure modes in Studio mode; found {len(disclosure_modes)}: {sorted(disclosure_modes)}.",
        ))
    if len(angles) < 3 and candidates:
        warnings.append(SlateWarning(
            "LOW_ANGLE_DIVERSITY", "medium", [],
            f"The slate uses only {len(angles)} angle(s). Mine different premises before rewriting sentences.",
        ))
    if len(proof_modes) < 2 and candidates:
        warnings.append(SlateWarning(
            "LOW_PROOF_DIVERSITY", "low", [],
            "All candidates rely on one proof mode. Consider data, artifact, demonstration, comparison, or first-hand evidence when supported.",
        ))
    if len(modalities) < 2 and candidates:
        warnings.append(SlateWarning(
            "LOW_MODALITY_DIVERSITY", "low", [],
            "All candidates use one modality pattern. Explore visual, spoken, overlay, title, thumbnail, or written-first structures when relevant.",
        ))

    order = {"high": 0, "medium": 1, "low": 2}
    return sorted(warnings, key=lambda item: (order.get(item.severity, 9), item.code, item.candidates))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_json")
    parser.add_argument("--minimum-candidates", type=int, default=8)
    parser.add_argument("--minimum-disclosure-modes", type=int, default=5)
    parser.add_argument("--similarity-threshold", type=float, default=0.72)
    parser.add_argument("--json", action="store_true", dest="as_json")
    parser.add_argument("--strict", action="store_true")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        payload = json.loads(Path(args.input_json).read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise SystemExit(f"File not found: {args.input_json}") from exc
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON: {exc}") from exc
    candidates = payload.get("candidates") if isinstance(payload, dict) else None
    if not isinstance(candidates, list):
        raise SystemExit("Input JSON must contain a 'candidates' array")

    warnings = audit_slate(
        candidates,
        minimum_candidates=args.minimum_candidates,
        minimum_disclosure_modes=args.minimum_disclosure_modes,
        similarity_threshold=args.similarity_threshold,
    )
    if args.as_json:
        print(json.dumps({"warnings": [asdict(item) for item in warnings]}, ensure_ascii=False, indent=2))
    elif not warnings:
        print("Hook slate: no deterministic diversity warnings.")
    else:
        print(f"Hook slate: {len(warnings)} warning(s)")
        for item in warnings:
            where = f" candidates={item.candidates}" if item.candidates else ""
            print(f"\n{item.severity.upper()} {item.code}{where}\n  {item.message}")
    return 1 if args.strict and any(item.severity == "high" for item in warnings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
