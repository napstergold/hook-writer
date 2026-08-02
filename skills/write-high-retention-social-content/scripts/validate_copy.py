#!/usr/bin/env python3
"""Deterministic warning pass for hooks, drafts, and multimodal openings.

This tool does not judge creativity or predict performance. It flags patterns that
need editorial review: empty suspense, weak orientation, unsupported claims,
modality duplication, hook echo, fake scarcity, generic AI phrasing, and CTA sprawl.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence


@dataclass(frozen=True)
class WarningItem:
    code: str
    severity: str
    field: str
    line: int
    excerpt: str
    message: str


GENERIC_OPENERS: tuple[tuple[str, str], ...] = (
    (r"^something (?:big|huge|important|crazy) is happening", "Open with the event, result, or conflict instead of announcing importance."),
    (r"^you (?:won't|will not) believe", "Replace disbelief bait with the specific fact worth believing."),
    (r"^stop scrolling", "State the subject and consequence instead of ordering the audience to stop."),
    (r"^here(?:'s| is) the thing", "Delete the meta-introduction and begin with the thing itself."),
    (r"^i (?:need|want|wanted) to (?:talk|share|tell)", "Begin with the useful observation rather than the intention to speak."),
    (r"^this changes everything", "Name exactly what changes and for whom."),
    (r"^in today(?:'s|’s) (?:fast-paced|rapidly changing) world", "Remove generic context and lead with a current concrete fact."),
    (r"^в этом видео я (?:расскажу|покажу)", "Начните с факта, конфликта или результата, а не с анонса видео."),
    (r"^вы не поверите", "Замените обещание удивления на конкретный факт."),
    (r"^происходит (?:кое-что|что-то) (?:большое|важное|невероятное)", "Назовите событие и его ставку вместо пустой интриги."),
)

EMPTY_SUSPENSE_PATTERNS: tuple[str, ...] = (
    r"what (?:happened|comes) next",
    r"the truth (?:will|might) shock you",
    r"almost nobody (?:knows|noticed|is talking about)",
    r"before it(?:'s| is) too late",
    r"you need to see this",
    r"wait (?:for|until) (?:the end|it)",
    r"the story (?:gets|got) (?:even )?more interesting",
    r"дальше произошло неожиданное",
    r"почти никто (?:не знает|не заметил|не говорит)",
    r"пока не стало поздно",
    r"досмотри(?:те)? до конца",
)

AI_CLICHES: tuple[str, ...] = (
    "game-changing",
    "game changing",
    "revolutionary",
    "unlock your potential",
    "unlock the power",
    "delve into",
    "let's dive in",
    "in today's fast-paced world",
    "this changes everything",
    "the key takeaway",
    "here's the twist",
    "here's the crazy part",
    "it is important to understand",
    "стоит отметить",
    "ключевой момент",
    "важно понимать",
    "давайте погрузимся",
    "меняет правила игры",
)

HYPE_TERMS: tuple[str, ...] = (
    "best",
    "first-ever",
    "first ever",
    "only",
    "most powerful",
    "ultimate",
    "unmatched",
    "unprecedented",
    "revolutionary",
    "game-changing",
    "лучший",
    "первый в мире",
    "единственный",
    "самый мощный",
    "революционный",
)

GUARANTEE_PATTERNS: tuple[str, ...] = (
    r"\bguarantee(?:d|s)?\b",
    r"\brisk[- ]free\b",
    r"\bno downside\b",
    r"\bworks? for everyone\b",
    r"\bгарантир(?:ует|ован|овано|ую|уем)\b",
    r"\bбез риск(?:а|ов)\b",
    r"\bподходит всем\b",
)

PASSIVE_INCOME_PATTERNS: tuple[str, ...] = (
    r"\bpassive income\b",
    r"\bearn while you sleep\b",
    r"\bпассивн(?:ый|ого|ому|ым|ом) доход\b",
    r"\bзарабатыва(?:й|йте) во сне\b",
)

SCARCITY_PATTERNS: tuple[str, ...] = (
    r"\bonly\s+\d+[\s-]+(?:spots?|places?|seats?)\b",
    r"\b(?:last|final)\s+\d+[\s-]+(?:spots?|places?|seats?)\b",
    r"\b(?:last chance|final chance|ends? (?:today|tonight|soon))\b",
    r"\balmost (?:full|gone|sold out)\b",
    r"\blimited (?:spots?|places?|access|time)\b",
    r"\bостал(?:ось|ись)\s+\d+\s+мест",
    r"\bпоследн(?:ий|ие|яя) шанс",
    r"\bпочти (?:заполнено|закончились|распродано)\b",
    r"\bограниченн(?:ое|ый|ая) (?:число мест|доступ|время)\b",
)

NUMBER_CLAIM_RE = re.compile(
    r"(?<!\w)(?:[$€£₽₾]\s?\d[\d,.]*|\d[\d,.]*\s?(?:%|percent|процент(?:а|ов)?|x\b|times\b|млн\b|million\b|billion\b))",
    re.IGNORECASE,
)
YEAR_RE = re.compile(r"\b(?:19|20)\d{2}\b")
GENERIC_CTA_RE = re.compile(
    r"^(?:thoughts\??|what do you think\??|agree\??|like,? follow,? (?:and )?share|"
    r"like (?:if|and)|follow for more|comment (?:yes|below)|click the link now|"
    r"мысли\??|что думаете\??|согласны\??|ставьте лайк|подписывайтесь|пишите в комментариях)$",
    re.IGNORECASE,
)
CTA_VERBS = (
    "like", "follow", "share", "comment", "subscribe", "click", "dm", "save",
    "лайк", "подпис", "делит", "коммент", "пишите", "сохран", "перейд",
)

TOKEN_RE = re.compile(r"[\w’'-]+", re.UNICODE)
STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "for", "from", "had",
    "has", "have", "he", "her", "his", "i", "in", "is", "it", "its", "of", "on", "or",
    "our", "she", "that", "the", "their", "they", "this", "to", "was", "we", "were", "will",
    "with", "you", "your", "a", "а", "без", "бы", "был", "была", "были", "в", "во", "для", "до",
    "его", "ее", "её", "и", "из", "или", "к", "как", "мы", "на", "не", "но", "о", "он", "она",
    "они", "от", "по", "с", "со", "то", "у", "что", "это", "я",
}
MULTIMODAL_FIELDS = ("title", "thumbnail_text", "spoken", "overlay", "visual", "caption")


def _line_number(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def _excerpt(line: str, limit: int = 160) -> str:
    clean = " ".join(line.strip().split())
    return clean if len(clean) <= limit else clean[: limit - 1] + "…"


def _nonempty_lines(text: str) -> list[tuple[int, str]]:
    return [(idx, line.strip()) for idx, line in enumerate(text.splitlines(), start=1) if line.strip()]


def _tokens(line: str) -> list[str]:
    return [token.lower().strip("’'-") for token in TOKEN_RE.findall(line) if token.strip("’'-")]


def _content_tokens(line: str) -> set[str]:
    return {token for token in _tokens(line) if token not in STOPWORDS and len(token) > 2}


def _similarity(a: str, b: str) -> float:
    ta, tb = _content_tokens(a), _content_tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def _add(
    warnings: list[WarningItem],
    *,
    code: str,
    severity: str,
    field: str,
    line: int,
    excerpt: str,
    message: str,
) -> None:
    key = (code, field, line, _excerpt(excerpt))
    if any((w.code, w.field, w.line, w.excerpt) == key for w in warnings):
        return
    warnings.append(WarningItem(code, severity, field, line, _excerpt(excerpt), message))


def lint_text(text: str, *, field: str = "body") -> list[WarningItem]:
    """Return deterministic review warnings for one text field."""
    warnings: list[WarningItem] = []
    lines = _nonempty_lines(text)
    if not lines:
        return [WarningItem("EMPTY_DRAFT", "high", field, 1, "", "The draft contains no non-empty text.")]

    hook_line_no, hook = lines[0]
    hook_lower = hook.lower().replace("’", "'")
    hook_words = _tokens(hook)

    if len(hook_words) > 28 or len(hook) > 180:
        _add(
            warnings,
            code="HOOK_TOO_LONG",
            severity="medium",
            field=field,
            line=hook_line_no,
            excerpt=hook,
            message="The opening may contain setup, proof, and payoff at once. Test a shorter first beat and move detail forward.",
        )

    for pattern, message in GENERIC_OPENERS:
        if re.search(pattern, hook_lower, flags=re.IGNORECASE):
            _add(warnings, code="GENERIC_META_OPEN", severity="medium", field=field, line=hook_line_no, excerpt=hook, message=message)
            break

    if any(re.search(pattern, hook_lower, flags=re.IGNORECASE) for pattern in EMPTY_SUSPENSE_PATTERNS):
        _add(
            warnings,
            code="EMPTY_SUSPENSE",
            severity="medium",
            field=field,
            line=hook_line_no,
            excerpt=hook,
            message="The opening asks for attention without enough subject, stake, or proof. Reveal the category and consequence; veil only one useful element.",
        )

    if re.match(r"^(?:this|that|it|something|these|those|это|такое|кое-что|что-то)\b", hook_lower):
        _add(
            warnings,
            code="VAGUE_REFERENCE",
            severity="low",
            field=field,
            line=hook_line_no,
            excerpt=hook,
            message="The opening may depend on unseen context. Confirm that the subject is obvious in the first screen or frame.",
        )

    first_three = " ".join(line for _, line in lines[:3])
    if first_three.count("?") >= 3:
        _add(
            warnings,
            code="STACKED_QUESTIONS",
            severity="medium",
            field=field,
            line=hook_line_no,
            excerpt=first_three,
            message="Several questions open competing loops before value is delivered. Keep one central question and begin answering it.",
        )

    lower_text = text.lower().replace("’", "'")
    splitlines = text.splitlines()

    for phrase in AI_CLICHES:
        pos = lower_text.find(phrase)
        if pos >= 0:
            line_no = _line_number(lower_text, pos)
            line_text = splitlines[line_no - 1] if splitlines else phrase
            _add(
                warnings,
                code="AI_CLICHE",
                severity="low",
                field=field,
                line=line_no,
                excerpt=line_text,
                message=f"Review generic phrase “{phrase}”. Replace it with the concrete event, decision, proof, or consequence.",
            )

    for pattern in GUARANTEE_PATTERNS:
        match = re.search(pattern, lower_text, flags=re.IGNORECASE)
        if match:
            line_no = _line_number(lower_text, match.start())
            _add(
                warnings,
                code="GUARANTEE",
                severity="high",
                field=field,
                line=line_no,
                excerpt=splitlines[line_no - 1],
                message="A guarantee or risk-free claim needs exceptional evidence and may create legal, policy, and trust risk. Rewrite with precise scope and uncertainty.",
            )

    for pattern in PASSIVE_INCOME_PATTERNS:
        match = re.search(pattern, lower_text, flags=re.IGNORECASE)
        if match:
            line_no = _line_number(lower_text, match.start())
            _add(
                warnings,
                code="PASSIVE_INCOME",
                severity="high",
                field=field,
                line=line_no,
                excerpt=splitlines[line_no - 1],
                message="Passive-income language usually overstates effort, uncertainty, or financial risk. Describe the actual mechanism and limitations.",
            )

    for pattern in SCARCITY_PATTERNS:
        match = re.search(pattern, lower_text, flags=re.IGNORECASE)
        if match:
            line_no = _line_number(lower_text, match.start())
            _add(
                warnings,
                code="SCARCITY_VERIFY",
                severity="high",
                field=field,
                line=line_no,
                excerpt=splitlines[line_no - 1],
                message="Verify that scarcity is real, current, measurable, and updated when conditions change. Remove it without a live source.",
            )

    for line_no, line in lines:
        if NUMBER_CLAIM_RE.search(line):
            _add(
                warnings,
                code="CLAIM_VERIFY",
                severity="medium",
                field=field,
                line=line_no,
                excerpt=line,
                message="Verify the number, denominator, period, source, exclusions, and whether it is observed, reported, simulated, or forecast.",
            )
        elif YEAR_RE.search(line) and re.search(r"\b(?:returned|grew|fell|rose|generated|earned|lost|result|revenue|profit|cost|вернул|вырос|упал|результат|выручк|прибыл|стоимост)\w*\b", line, re.IGNORECASE):
            _add(
                warnings,
                code="CLAIM_VERIFY",
                severity="medium",
                field=field,
                line=line_no,
                excerpt=line,
                message="A dated performance claim needs a source, period definition, and status such as live, reported, backtest, simulation, or forecast.",
            )

    for term in HYPE_TERMS:
        pattern = re.compile(rf"(?<!\w){re.escape(term)}(?!\w)", re.IGNORECASE)
        match = pattern.search(text)
        if match:
            line_no = _line_number(text, match.start())
            _add(
                warnings,
                code="SUPERLATIVE_VERIFY",
                severity="medium",
                field=field,
                line=line_no,
                excerpt=splitlines[line_no - 1],
                message=f"Review “{term}”. Define the comparison set and evidence, or replace it with a specific advantage.",
            )

    if len(lines) >= 2:
        second_line_no, second = lines[1]
        first_tokens = _content_tokens(hook)
        second_tokens = _content_tokens(second)
        if first_tokens and second_tokens:
            overlap = len(first_tokens & second_tokens) / max(1, min(len(first_tokens), len(second_tokens)))
            if overlap >= 0.70 and len(second_tokens) >= 4:
                _add(
                    warnings,
                    code="HOOK_ECHO",
                    severity="medium",
                    field=field,
                    line=second_line_no,
                    excerpt=second,
                    message="The first body beat closely repeats the hook. Add the first new fact, proof, mechanism, or consequence instead.",
                )

    last_line_no, last_line = lines[-1]
    normalized_last = re.sub(r"[.!…]+$", "", last_line.strip())
    if GENERIC_CTA_RE.match(normalized_last):
        _add(
            warnings,
            code="GENERIC_CTA",
            severity="low",
            field=field,
            line=last_line_no,
            excerpt=last_line,
            message="Use no CTA or ask for one specific, useful next action instead of a generic engagement prompt.",
        )

    tail = " ".join(line for _, line in lines[-3:]).lower()
    cta_hits = sum(1 for verb in CTA_VERBS if verb in tail)
    if cta_hits >= 3:
        start_line = lines[-3][0] if len(lines) >= 3 else last_line_no
        _add(
            warnings,
            code="MULTI_CTA",
            severity="low",
            field=field,
            line=start_line,
            excerpt=" / ".join(line for _, line in lines[-3:]),
            message="The close asks for several actions. Choose the one action that matches the objective.",
        )

    short_run = 0
    short_run_start = 0
    for line_no, line in lines:
        if len(_tokens(line)) <= 5 and not line.startswith(("#", "-", "*")):
            if short_run == 0:
                short_run_start = line_no
            short_run += 1
            if short_run >= 4:
                _add(
                    warnings,
                    code="SLOGAN_STACK",
                    severity="low",
                    field=field,
                    line=short_run_start,
                    excerpt=" / ".join(item for no, item in lines if short_run_start <= no <= line_no),
                    message="Several short fragments can create templated AI cadence. Confirm that each fragment advances the idea.",
                )
                break
        else:
            short_run = 0

    return _sort_warnings(warnings)


def lint_multimodal(payload: Mapping[str, Any]) -> list[WarningItem]:
    """Review a multimodal opening represented as JSON fields."""
    warnings: list[WarningItem] = []
    text_fields: dict[str, str] = {}
    for field in MULTIMODAL_FIELDS:
        value = payload.get(field)
        if value is None:
            continue
        if not isinstance(value, str):
            warnings.append(WarningItem("INVALID_FIELD", "high", field, 1, repr(value), "Multimodal fields must be strings."))
            continue
        if value.strip():
            text_fields[field] = value.strip()
            # Visual descriptions are not copy, so skip generic text lint.
            if field != "visual":
                warnings.extend(lint_text(value, field=field))

    if not text_fields:
        return [WarningItem("EMPTY_MULTIMODAL", "high", "multimodal", 1, "", "No usable multimodal fields were supplied.")]

    comparable = [field for field in ("title", "thumbnail_text", "spoken", "overlay") if field in text_fields]
    for i, left in enumerate(comparable):
        for right in comparable[i + 1 :]:
            sim = _similarity(text_fields[left], text_fields[right])
            left_norm = " ".join(_tokens(text_fields[left]))
            right_norm = " ".join(_tokens(text_fields[right]))
            exact_or_contained = left_norm == right_norm or (
                min(len(left_norm), len(right_norm)) >= 18
                and (left_norm in right_norm or right_norm in left_norm)
            )
            if exact_or_contained or sim >= 0.72:
                _add(
                    warnings,
                    code="MODALITY_DUPLICATION",
                    severity="medium",
                    field=f"{left}+{right}",
                    line=1,
                    excerpt=f"{text_fields[left]} / {text_fields[right]}",
                    message="These channels repeat nearly the same information. Let one state the claim and the other add proof, category, contrast, or consequence.",
                )

    if "visual" in text_fields:
        visual_lower = text_fields["visual"].lower()
        if any(phrase in visual_lower for phrase in ("pointing at text", "creator points at text", "logo animation", "walking into frame", "generic b-roll")):
            _add(
                warnings,
                code="WEAK_VISUAL_HOOK",
                severity="low",
                field="visual",
                line=1,
                excerpt=text_fields["visual"],
                message="The visual appears decorative or duplicative. Use a meaningful state, artifact, action, contrast, or consequence in frame one.",
            )

    return _sort_warnings(warnings)


def _sort_warnings(warnings: list[WarningItem]) -> list[WarningItem]:
    severity_order = {"high": 0, "medium": 1, "low": 2}
    return sorted(warnings, key=lambda item: (item.field, item.line, severity_order.get(item.severity, 9), item.code))


def _read(path: str) -> tuple[str, str]:
    if path == "-":
        return "<stdin>", sys.stdin.read()
    file_path = Path(path)
    try:
        return str(file_path), file_path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise SystemExit(f"File not found: {file_path}") from exc
    except UnicodeDecodeError as exc:
        raise SystemExit(f"File is not valid UTF-8: {file_path}") from exc


def _render_text(name: str, warnings: Sequence[WarningItem]) -> str:
    if not warnings:
        return f"{name}: no deterministic warnings. Human editorial review is still required."
    counts = {severity: sum(1 for item in warnings if item.severity == severity) for severity in ("high", "medium", "low")}
    out = [f"{name}: {len(warnings)} warning(s) [high={counts['high']}, medium={counts['medium']}, low={counts['low']}]" ]
    for item in warnings:
        out.append(f"\n{item.field} L{item.line} {item.severity.upper()} {item.code}")
        if item.excerpt:
            out.append(f"  {item.excerpt}")
        out.append(f"  {item.message}")
    return "\n".join(out)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", default=["-"], help="UTF-8 draft or JSON file(s). Use '-' or omit for stdin.")
    parser.add_argument("--multimodal", action="store_true", help="Parse each input as a multimodal JSON object.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit machine-readable JSON.")
    parser.add_argument("--strict", action="store_true", help="Exit 1 when any high-severity warning is found.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    results: list[dict[str, Any]] = []
    has_high = False

    for path in args.files:
        name, raw = _read(path)
        use_multimodal = args.multimodal or (path != "-" and Path(path).suffix.lower() == ".json")
        if use_multimodal:
            try:
                payload = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise SystemExit(f"Invalid JSON in {name}: {exc}") from exc
            if not isinstance(payload, dict):
                raise SystemExit(f"Multimodal JSON in {name} must be an object")
            warnings = lint_multimodal(payload)
        else:
            warnings = lint_text(raw)
        has_high = has_high or any(item.severity == "high" for item in warnings)
        results.append({"file": name, "warnings": [asdict(item) for item in warnings]})

    if args.as_json:
        print(json.dumps({"results": results}, ensure_ascii=False, indent=2))
    else:
        for index, result in enumerate(results):
            if index:
                print()
            warnings = [WarningItem(**item) for item in result["warnings"]]
            print(_render_text(result["file"], warnings))

    return 1 if args.strict and has_high else 0


if __name__ == "__main__":
    raise SystemExit(main())
