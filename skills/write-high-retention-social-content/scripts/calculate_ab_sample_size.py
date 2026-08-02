#!/usr/bin/env python3
"""Approximate per-variant sample size for a two-proportion A/B test.

Uses a normal approximation for equal allocation and a two-sided test by default.
This is planning support, not a substitute for experiment-specific statistical advice.
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import asdict, dataclass
from statistics import NormalDist
from typing import Sequence


@dataclass(frozen=True)
class SampleSizePlan:
    baseline_rate: float
    variant_rate: float
    absolute_effect: float
    relative_effect: float
    alpha: float
    power: float
    two_sided: bool
    sample_per_variant: int
    total_sample: int


def calculate_sample_size(
    baseline_rate: float,
    effect: float,
    *,
    effect_type: str = "relative",
    alpha: float = 0.05,
    power: float = 0.80,
    two_sided: bool = True,
) -> SampleSizePlan:
    """Return an approximate equal-allocation sample-size plan."""
    if not 0 < baseline_rate < 1:
        raise ValueError("baseline_rate must be between 0 and 1")
    if effect == 0:
        raise ValueError("effect must be non-zero")
    if not 0 < alpha < 1:
        raise ValueError("alpha must be between 0 and 1")
    if not 0 < power < 1:
        raise ValueError("power must be between 0 and 1")
    if effect_type not in {"relative", "absolute"}:
        raise ValueError("effect_type must be 'relative' or 'absolute'")

    if effect_type == "relative":
        variant_rate = baseline_rate * (1 + effect)
    else:
        variant_rate = baseline_rate + effect

    if not 0 < variant_rate < 1:
        raise ValueError(f"variant_rate must be between 0 and 1, got {variant_rate:.6f}")

    absolute_effect = variant_rate - baseline_rate
    if absolute_effect == 0:
        raise ValueError("effect produces no difference")

    tail_alpha = alpha / 2 if two_sided else alpha
    z_alpha = NormalDist().inv_cdf(1 - tail_alpha)
    z_power = NormalDist().inv_cdf(power)
    p_bar = (baseline_rate + variant_rate) / 2

    numerator = (
        z_alpha * math.sqrt(2 * p_bar * (1 - p_bar))
        + z_power
        * math.sqrt(
            baseline_rate * (1 - baseline_rate)
            + variant_rate * (1 - variant_rate)
        )
    ) ** 2
    denominator = absolute_effect**2
    n = math.ceil(numerator / denominator)

    return SampleSizePlan(
        baseline_rate=baseline_rate,
        variant_rate=variant_rate,
        absolute_effect=absolute_effect,
        relative_effect=(variant_rate / baseline_rate) - 1,
        alpha=alpha,
        power=power,
        two_sided=two_sided,
        sample_per_variant=n,
        total_sample=2 * n,
    )


def _rate(value: str) -> float:
    parsed = float(value)
    if parsed > 1:
        parsed /= 100
    return parsed


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", required=True, type=_rate, help="Baseline rate (0.05 or 5).")
    parser.add_argument("--effect", required=True, type=float, help="Relative decimal (0.10 = +10%%) or absolute points.")
    parser.add_argument("--effect-type", choices=("relative", "absolute"), default="relative")
    parser.add_argument("--alpha", type=float, default=0.05)
    parser.add_argument("--power", type=float, default=0.80)
    parser.add_argument("--one-sided", action="store_true")
    parser.add_argument("--json", action="store_true", dest="as_json")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = calculate_sample_size(
            args.baseline,
            args.effect,
            effect_type=args.effect_type,
            alpha=args.alpha,
            power=args.power,
            two_sided=not args.one_sided,
        )
    except ValueError as exc:
        raise SystemExit(f"Invalid experiment assumptions: {exc}") from exc

    if args.as_json:
        print(json.dumps(asdict(result), indent=2))
    else:
        print(f"Baseline: {result.baseline_rate:.4%}")
        print(f"Variant target: {result.variant_rate:.4%}")
        print(f"Absolute effect: {result.absolute_effect:+.4%}")
        print(f"Relative effect: {result.relative_effect:+.2%}")
        print(f"Alpha: {result.alpha:.3f}; power: {result.power:.3f}; two-sided: {result.two_sided}")
        print(f"Approximate sample per variant: {result.sample_per_variant:,}")
        print(f"Approximate total sample: {result.total_sample:,}")
        print("Planning approximation only; verify assumptions and platform allocation before launch.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
