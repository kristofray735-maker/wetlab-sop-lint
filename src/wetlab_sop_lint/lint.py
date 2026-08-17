"""Rule-based, offline checks for wet-lab SOP completeness.

The linter checks whether operational details are present. It does not decide
whether an experimental method is scientifically valid or safe.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import re
from typing import Iterable


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: str
    message: str
    suggestion: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


@dataclass(frozen=True)
class LintReport:
    score: int
    findings: tuple[Finding, ...]

    @property
    def passed(self) -> bool:
        return not any(item.severity == "error" for item in self.findings)

    def to_dict(self) -> dict[str, object]:
        return {
            "score": self.score,
            "passed": self.passed,
            "findings": [item.to_dict() for item in self.findings],
        }


def _contains(text: str, patterns: Iterable[str]) -> bool:
    return any(re.search(pattern, text, re.IGNORECASE | re.MULTILINE) for pattern in patterns)


def _finding(rule_id: str, severity: str, message: str, suggestion: str) -> Finding:
    return Finding(rule_id=rule_id, severity=severity, message=message, suggestion=suggestion)


def lint_protocol(text: str) -> LintReport:
    """Return a completeness report for Markdown or plain-text protocol content."""
    normalized = text.strip()
    findings: list[Finding] = []

    if not normalized:
        return LintReport(
            score=0,
            findings=(
                _finding(
                    "EMPTY",
                    "error",
                    "The protocol is empty.",
                    "Add the purpose, materials, ordered steps, controls, safety notes, and references.",
                ),
            ),
        )

    checks = (
        (
            "PURPOSE",
            "warning",
            (r"\b(purpose|objective|scope)\b", r"(目的|范围|适用范围)"),
            "No purpose or scope section was detected.",
            "State what the procedure does, its intended sample, and its boundaries.",
        ),
        (
            "MATERIALS",
            "error",
            (r"\b(materials?|reagents?|consumables?)\b", r"(材料|试剂|耗材)"),
            "No materials or reagents section was detected.",
            "List reagents, suppliers or identifiers when relevant, grades, and preparation details.",
        ),
        (
            "EQUIPMENT",
            "warning",
            (r"\b(equipment|instrument|centrifuge|incubator|reader)\b", r"(设备|仪器|离心机|培养箱|酶标仪)"),
            "No equipment section was detected.",
            "List required instruments and settings that can affect the result.",
        ),
        (
            "VOLUME_CONCENTRATION",
            "error",
            (r"\b\d+(?:\.\d+)?\s*(?:[µu]?l|ml|l|ng|[µu]?g|mg|mM|[µu]M|nM|%|x)\b", r"\d+(?:\.\d+)?\s*(?:微升|毫升|升|纳克|微克|毫克|摩尔|倍液|%)"),
            "No explicit volume, mass, concentration, or dilution was detected.",
            "Add exact quantities and final concentrations for every preparation and transfer.",
        ),
        (
            "TIME",
            "error",
            (r"\b\d+(?:\.\d+)?\s*(?:s|sec(?:ond)?s?|min(?:ute)?s?|h|hr|hours?|days?)\b", r"\d+(?:\.\d+)?\s*(?:秒|分钟|小时|天)"),
            "No explicit duration was detected.",
            "Add incubation, mixing, centrifugation, wash, and readout times.",
        ),
        (
            "TEMPERATURE",
            "error",
            (r"(?:-?\d+(?:\.\d+)?\s*°?\s*[CF])\b", r"(?:室温|冰上|冷藏|冷冻|液氮|\d+(?:\.\d+)?\s*(?:℃|摄氏度))"),
            "No temperature condition was detected.",
            "Specify temperatures for preparation, incubation, transport, and storage.",
        ),
        (
            "ORDERED_STEPS",
            "error",
            (r"(?m)^\s*(?:\d+[.)]|step\s+\d+)", r"(?m)^\s*(?:步骤\s*)?\d+[、.)．]"),
            "No numbered execution steps were detected.",
            "Write the procedure as an ordered sequence with one action per step.",
        ),
        (
            "CONTROLS",
            "warning",
            (r"\b(control|blank|negative|positive|vehicle)\b", r"(对照|空白|阴性|阳性|溶剂对照)"),
            "No control condition was detected.",
            "Describe applicable negative, positive, blank, or vehicle controls.",
        ),
        (
            "REPLICATES",
            "warning",
            (r"\b(replicates?|duplicates?|triplicates?|n\s*=\s*\d+)\b", r"(重复|复孔|平行样|样本量)"),
            "No replicate or sample-count information was detected.",
            "State biological and technical replicate counts where applicable.",
        ),
        (
            "SAFETY_WASTE",
            "warning",
            (r"\b(safety|hazard|ppe|waste|dispose|disposal)\b", r"(安全|危险|防护|废弃|废液|处置)"),
            "No safety or waste-disposal note was detected.",
            "Add experiment-specific hazards, PPE, containment, and disposal instructions.",
        ),
        (
            "STORAGE",
            "warning",
            (r"\b(store|storage|stable|stability|shelf life|freeze|refrigerat)\b", r"(保存|储存|稳定|有效期|冻存|冷藏)"),
            "No storage or stability instruction was detected.",
            "State storage temperature, container, light conditions, and usable lifetime.",
        ),
        (
            "REFERENCES",
            "warning",
            (r"\b(references?|citation|doi|manufacturer|manual)\b", r"(参考文献|引用|说明书|厂家手册)"),
            "No references or source manual were detected.",
            "Link the validated method, official manual, standard, or peer-reviewed source.",
        ),
        (
            "VERSION",
            "info",
            (r"\b(version|revision|effective date|approved by)\b", r"(版本|修订|生效日期|批准人)"),
            "No document-control metadata was detected.",
            "Add a version, date, author, reviewer, and change history for controlled use.",
        ),
    )

    for rule_id, severity, patterns, message, suggestion in checks:
        if not _contains(normalized, patterns):
            findings.append(_finding(rule_id, severity, message, suggestion))

    plate_context = _contains(
        normalized,
        (r"\b(?:6|12|24|48|96|384)[- ]?well\b", r"\bplate\b", r"(?:孔板|微孔板|酶标板|多孔板|\d+孔)"),
    )
    plate_map = _contains(
        normalized,
        (r"\bplate map\b", r"\bwell\s+[A-P]\d{1,2}\b", r"\|\s*A\s*\|", r"(?:板图|孔位|布局)"),
    )
    if plate_context and not plate_map:
        findings.append(
            _finding(
                "PLATE_MAP",
                "warning",
                "A multi-well plate is mentioned, but no plate map was detected.",
                "Add well assignments for samples, controls, standards, blanks, and replicates.",
            )
        )

    light_sensitive = _contains(
        normalized,
        (r"\b(fluorescen|photosensit|light-sensitive|lucifer)\w*\b", r"(荧光|光敏|发光|荧光素酶)"),
    )
    light_protection = _contains(normalized, (r"\b(protect(?:ed)? from light|in the dark)\b", r"(避光|暗处)"))
    if light_sensitive and not light_protection:
        findings.append(
            _finding(
                "LIGHT_PROTECTION",
                "warning",
                "A light-sensitive workflow may be present, but no light-protection instruction was detected.",
                "Confirm whether reagents or plates must be protected from light, then document the condition.",
            )
        )

    penalties = {"error": 12, "warning": 5, "info": 2}
    score = max(0, 100 - sum(penalties[item.severity] for item in findings))
    return LintReport(score=score, findings=tuple(findings))

