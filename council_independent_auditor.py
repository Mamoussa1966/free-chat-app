from __future__ import annotations

"""Application-owned post-generation checks for a single AI Council Request.

This module never calls a provider, performs network I/O, edits participant text,
or makes a general claim that an answer is scientifically true. It reports only
explicit deterministic rules and preserves visible uncertainty.
"""

from decimal import Decimal, InvalidOperation
import hashlib
import re
import unicodedata
from typing import Any

from council_deterministic_audit import audit_task_sources


SCHEMA = "ai-council-independent-auditor/v1"
MAX_SOURCES = 24
MAX_FINDINGS = 80
MAX_EXCERPT_CHARS = 260

CLAIM_LEDGER_SCHEMA = "ai-council-material-claim-ledger/v1"
MAX_CLAIM_SCAN_CHARS = 30_000
MAX_CLAIMS_PER_SOURCE = 18
MAX_TOTAL_CLAIMS = 96
MAX_CLAIM_EXCERPT_CHARS = 420
MAX_CLAIM_VALUES = 4

# Standard atomic weights rounded sufficiently for the engineering cross-check.
# The rule is a stoichiometric basis check, not a bath-specification validator.
_ATOMIC_NI = Decimal("58.6934")
_ATOMIC_S = Decimal("32.06")
_ATOMIC_O = Decimal("15.999")
_ATOMIC_H = Decimal("1.008")
_ATOMIC_CL = Decimal("35.45")
_WATER_MOLAR_MASS = Decimal("2") * _ATOMIC_H + _ATOMIC_O
_NISO4_6H2O_MOLAR_MASS = _ATOMIC_NI + _ATOMIC_S + Decimal("4") * _ATOMIC_O + Decimal("6") * _WATER_MOLAR_MASS
_NICL2_6H2O_MOLAR_MASS = _ATOMIC_NI + Decimal("2") * _ATOMIC_CL + Decimal("6") * _WATER_MOLAR_MASS
_NI_FRACTION_IN_NISO4_6H2O = _ATOMIC_NI / _NISO4_6H2O_MOLAR_MASS
_CL_FRACTION_IN_NICL2_6H2O = (Decimal("2") * _ATOMIC_CL) / _NICL2_6H2O_MOLAR_MASS

_NUMBER = r"(?:\d{1,6}(?:[.,]\d{1,4})?)"
_RANGE_RE = re.compile(
    rf"(?P<lo>{_NUMBER})\s*(?:–|—|−|-|\bto\b|إلى)\s*"
    rf"(?P<hi>{_NUMBER})\s*(?P<unit>mg\s*/\s*l|g\s*/\s*l|mg/l|g/l)\b",
    flags=re.IGNORECASE,
)
_NI_SALT_RE = re.compile(r"ni\s*so\s*4\s*(?:[·⋅.•*]\s*)?6\s*h\s*2\s*o", flags=re.IGNORECASE)
_NICL_SALT_RE = re.compile(r"ni\s*cl\s*2\s*(?:[·⋅.•*]\s*)?6\s*h\s*2\s*o", flags=re.IGNORECASE)
_NI_ION_RE = re.compile(
    r"(?:ni\s*2\s*\+|ni\s+ions?|nickel\s+ions?|free\s+nickel|ionic\s+nickel|"
    r"elemental\s+nickel|أيونات\s+النيكل|النيكل\s+الأيوني|النيكل\s+الحر|نيكل\s+حر)",
    flags=re.IGNORECASE,
)
_CHLORIDE_ION_RE = re.compile(
    r"(?:chloride\s+ions?|cl\s*[-−]|free\s+chloride|ionic\s+chloride|"
    r"أيونات\s+الكلوريد|الكلوريد\s+الأيوني)",
    flags=re.IGNORECASE,
)
_NEGATION_RE = re.compile(
    r"(?:\bnot\b|\bnever\b|\brather than\b|\bnot equal\b|"
    r"\bshould not\b|\bis not\b|\bincorrectly\b|ليس|ليست|"
    r"لا\s+يمثل|لا\s+يعني|لا\s+تساوي)",
    flags=re.IGNORECASE,
)
_URL_RE = re.compile(r"""https?://[^\s<>"']+""", flags=re.IGNORECASE)


def _normalise_text(value: Any) -> str:
    text = unicodedata.normalize("NFKC", str(value or ""))
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Cf")
    return text.replace("−", "-").replace("٫", ".").replace("٬", ",")


def _safe_excerpt(value: Any) -> str:
    text = str(value or "")
    text = re.sub(
        r"(?i)\b(api[_ -]?key|access[_ -]?token|refresh[_ -]?token|password|secret|authorization)\b\s*[:=]\s*[^\s,;]+",
        r"\1=[REDACTED]",
        text,
    )
    text = re.sub(r"(?i)\bBearer\s+[^\s,;]+", "Bearer [REDACTED]", text)
    text = re.sub(r"(?i)\b(?:sk-[A-Za-z0-9-]{8,}|gh[pousr]_[A-Za-z0-9_]{8,})\b", "[REDACTED]", text)
    return text[:MAX_EXCERPT_CHARS]


def _decimal(value: Any) -> Decimal | None:
    raw = str(value or "").strip()
    # A single comma followed by exactly three digits is ambiguous between
    # a thousands separator and a locale decimal separator. Do not guess.
    if "," in raw and "." not in raw and len(raw.rsplit(",", 1)[-1]) == 3:
        return None
    raw = raw.replace(",", ".")
    try:
        parsed = Decimal(raw)
    except (InvalidOperation, ValueError):
        return None
    return parsed if parsed.is_finite() else None


def _as_g_l(value: Decimal, unit: str) -> Decimal:
    return value / Decimal("1000") if str(unit).lower().replace(" ", "") == "mg/l" else value


def _range_rows(clause: str) -> list[dict[str, Any]]:
    rows = []
    for match in _RANGE_RE.finditer(clause):
        lo = _decimal(match.group("lo"))
        hi = _decimal(match.group("hi"))
        if lo is None or hi is None or lo < 0 or hi < lo:
            continue
        unit = match.group("unit").lower().replace(" ", "")
        rows.append({
            "start": match.start(),
            "end": match.end(),
            "lo_g_l": _as_g_l(lo, unit),
            "hi_g_l": _as_g_l(hi, unit),
            "original_lo": str(lo),
            "original_hi": str(hi),
            "original_unit": unit,
        })
    return rows


def _range_distance(row: dict[str, Any], position: int) -> int:
    return min(abs(int(row["start"]) - position), abs(int(row["end"]) - position))


def _associated_ranges(
    rows: list[dict[str, Any]],
    formula_position: int,
    species_position: int,
) -> tuple[dict[str, Any], dict[str, Any]] | None:
    """Pair distinct nearby ranges with the hydrate and species labels where possible."""
    if not rows:
        return None
    if len(rows) == 1:
        return rows[0], rows[0]
    pairs = [
        (
            _range_distance(salt_row, formula_position) + _range_distance(ion_row, species_position),
            salt_row,
            ion_row,
        )
        for salt_row in rows
        for ion_row in rows
        if salt_row is not ion_row
    ]
    if not pairs:
        return None
    _, salt_row, ion_row = min(pairs, key=lambda item: item[0])
    return salt_row, ion_row


def _range_is_close(observed: dict[str, Any], expected_lo: Decimal, expected_hi: Decimal) -> bool:
    tolerance = max(Decimal("0.20"), expected_hi * Decimal("0.025"))
    return (
        abs(observed["lo_g_l"] - expected_lo) <= tolerance
        and abs(observed["hi_g_l"] - expected_hi) <= tolerance
    )


def _format_decimal(value: Decimal) -> str:
    return str(value.quantize(Decimal("0.01")))


def _chemistry_basis_findings(text: str, *, provider: str, seat_key: str, response_sha256: str) -> list[dict[str, Any]]:
    """Detect explicitly co-located hydrated-salt/ionic-concentration basis mismatches."""
    findings: list[dict[str, Any]] = []
    normalised = _normalise_text(text)
    # A sentence/line is the unit of evidence. Decimal points are not sentence breaks.
    clauses = re.split(
        r"[\r\n;|]+|(?<=[.!?؟])\s+(?=[A-Za-z0-9\u0600-\u06FF])",
        normalised,
    )
    checks = (
        (
            "NICKEL_SULFATE_SALT_MASS_MISLABELED_AS_NI_ION",
            _NI_SALT_RE,
            _NI_ION_RE,
            _NI_FRACTION_IN_NISO4_6H2O,
            _NISO4_6H2O_MOLAR_MASS,
            "NiSO4·6H2O",
            "Ni2+",
            "nickel",
        ),
        (
            "NICKEL_CHLORIDE_SALT_MASS_MISLABELED_AS_CHLORIDE_ION",
            _NICL_SALT_RE,
            _CHLORIDE_ION_RE,
            _CL_FRACTION_IN_NICL2_6H2O,
            _NICL2_6H2O_MOLAR_MASS,
            "NiCl2·6H2O",
            "Cl-",
            "chloride",
        ),
    )
    for clause in clauses:
        if not clause.strip():
            continue
        rows = _range_rows(clause)
        if not rows:
            continue
        for code, formula_re, basis_re, fraction, molar_mass, formula, basis, element in checks:
            formula_match = formula_re.search(clause)
            if formula_match is None:
                continue
            basis_matches = list(basis_re.finditer(clause))
            for basis_match in basis_matches:
                negation_context = clause[max(0, basis_match.start() - 70):basis_match.start()]
                if _NEGATION_RE.search(negation_context):
                    continue
                associated = _associated_ranges(rows, formula_match.end(), basis_match.start())
                if associated is None:
                    continue
                salt_range, ion_range = associated
                expected_lo = salt_range["lo_g_l"] * fraction
                expected_hi = salt_range["hi_g_l"] * fraction
                if _range_is_close(ion_range, expected_lo, expected_hi):
                    continue
                # If the same range is closest to the salt formula and ion label,
                # the text is assigning salt mass directly to the ionic species.
                findings.append({
                    "finding_code": code,
                    "severity": "MATERIAL",
                    "provider": provider,
                    "seat_key": seat_key,
                    "response_sha256": response_sha256,
                    "claim_excerpt": _safe_excerpt(clause),
                    "message": (
                        f"The same local statement associates hydrated {formula} salt mass with "
                        f"{basis} concentration, but the stated range is not consistent with "
                        "the stoichiometric mass fraction of the named hydrate. "
                        "This is a salt-mass versus ionic-species basis warning; it does not "
                        "validate a particular plating-bath recipe or plant setpoint."
                    ),
                    "calculation": {
                        "salt_formula": formula,
                        "salt_molar_mass_g_mol": _format_decimal(molar_mass),
                        "target_species": basis,
                        "target_species_mass_fraction": _format_decimal(fraction),
                        "salt_range_g_l": [
                            _format_decimal(salt_range["lo_g_l"]),
                            _format_decimal(salt_range["hi_g_l"]),
                        ],
                        "derived_species_range_g_l": [
                            _format_decimal(expected_lo),
                            _format_decimal(expected_hi),
                        ],
                        "reported_species_range_g_l": [
                            _format_decimal(ion_range["lo_g_l"]),
                            _format_decimal(ion_range["hi_g_l"]),
                        ],
                        "relative_atomic_weights": {
                            "Ni": str(_ATOMIC_NI),
                            "S": str(_ATOMIC_S),
                            "O": str(_ATOMIC_O),
                            "H": str(_ATOMIC_H),
                            "Cl": str(_ATOMIC_CL),
                        },
                        "calculation_scope": "FORMULA_STOICHIOMETRY_ONLY",
                    },
                    "rule_scope": "Hydrated salt-to-element/ion mass conversion only; not a standard-range or bath-compatibility check.",
                })
                break
    return findings




_CLAIM_UNIT_TOKEN = (
    r"mg\s*/\s*l|g\s*/\s*l|mol\s*/\s*l|mmol\s*/\s*l|"
    r"a\s*/\s*dm(?:2|²)|a\s*/\s*cm(?:2|²)|"
    r"m3\s*/\s*h|m³\s*/\s*h|"
    r"ppm|ppb|wt\s*%|vol\s*%|%|"
    r"(?:µ|μ|u)?m(?:icrons?)?|mm|cm|"
    r"°\s*c|degrees?\s*c|"
    r"cp|mpa\s*s|pa\s*s|"
    r"v(?:olts?)?|"
    r"g\s*/\s*m(?:2|²)|kg\s*/\s*m(?:3|³)"
)
_CLAIM_UNIT_RE = re.compile(
    rf"(?<![A-Za-z])(?:{_CLAIM_UNIT_TOKEN})(?![A-Za-z])",
    flags=re.IGNORECASE,
)
_CLAIM_MEASURE_RE = re.compile(
    rf"(?P<operator>≥|≤|>=|<=|>|<|±|~)?\s*"
    rf"(?P<value1>{_NUMBER})"
    rf"(?:\s*(?P<range_sep>–|—|−|-|\bto\b|إلى)\s*(?P<value2>{_NUMBER}))?"
    rf"\s*(?P<unit>{_CLAIM_UNIT_TOKEN})(?![A-Za-z])",
    flags=re.IGNORECASE,
)
_CLAIM_RATIO_RE = re.compile(
    r"(?P<operator>≥|≤|>=|<=|>|<)?\s*(?P<left>\d{1,4})\s*:\s*(?P<right>\d{1,4})"
)
_CLAIM_SYMBOL_THRESHOLD_RE = re.compile(
    rf"(?P<symbol>(?<![A-Za-z])(?:Re|pH|J|ΔV|V|I)(?![A-Za-z]))\s*"
    rf"(?P<operator>≥|≤|>=|<=|>|<|±)\s*(?P<value>{_NUMBER})",
    flags=re.IGNORECASE,
)
_CLAIM_THRESHOLD_RE = re.compile(
    r"(?:≥|≤|>=|<=|(?<![A-Za-z])>|<|±|"
    r"\b(?:ratio|threshold|minimum|maximum|at least|no more than|greater than|less than|above|below|exceed(?:s|ed)?)\b|"
    r"نسبة|حد(?:\s+أدنى|\s+أقصى)?|على\s+الأقل|أكبر\s+من|أقل\s+من|لا\s+يتجاوز)",
    flags=re.IGNORECASE,
)
_CLAIM_BASIS_RE = re.compile(
    r"(?:\bas\s+(?:the\s+)?(?:salt|ions?|ion|Ni2\+|Cl-)\b|"
    r"\b(?:salt|ionic|elemental)\s+(?:mass\s+)?basis\b|"
    r"على\s+أساس\s+(?:الأيون|الملح|النيكل|الكلوريد))",
    flags=re.IGNORECASE,
)
_CLAIM_FORMULA_RE = re.compile(
    r"(?<![A-Za-z0-9])(?:"
    r"NiSO4(?:\s*[·⋅.]\s*6H2O)?|NiCl2(?:\s*[·⋅.]\s*6H2O)?|H2SO4|"
    r"SO4\s*(?:2[-−])?|"
    r"Ni\s*(?:2\+|²\+|²⁺|⁺⁺)|"
    r"Cl\s*[-−]|"
    r"Cu\s*(?:\+\+|2\+|²⁺)|"
    r"H\s*\+|OH\s*[-−]"
    r")(?![A-Za-z0-9])",
    flags=re.IGNORECASE,
)
_CLAIM_EQUATION_RE = re.compile(
    r"(?:\b[A-Za-z][A-Za-z0-9 _-]{0,28}\s+equation\b|"
    r"\bPirani\s+Equation\b|معادلة|"
    r"\b(?:Re|J|ΔV|dh\s*/\s*dt)\s*=|"
    r"\b(?:Re|J|ΔV)\s*=\s*[^.;\n]{2,})",
    flags=re.IGNORECASE,
)
_CLAIM_STANDARD_METHOD_RE = re.compile(
    r"(?:\b(?:ASTM|ISO|DIN|EN|IEC)\s*[A-Z]?\s*\d{2,6}(?:[-:]\d{2,4})?\b|"
    r"\bX[\s-]?RF\b|\bPIV\b|\bAAS\b|\bICP(?:-?OES|-?MS)?\b|"
    r"\btracer(?:\s+test)?\b|\bcurrent\s+mapper\b|"
    r"\bprofilometr\w*\b|\bmetallograph\w*\b)",
    flags=re.IGNORECASE,
)
_CLAIM_CAUSAL_RE = re.compile(
    r"(?:\b(?:cause[sd]?|because|due\s+to|lead[sd]?\s+to|result[sd]?\s+in|"
    r"increas(?:e|es|ed|ing)|decreas(?:e|es|ed|ing)|reduc(?:e|es|ed|ing)|"
    r"enhanc(?:e|es|ed|ing)|therefore|consequently|as\s+a\s+result)\b|"
    r"بسبب|يؤدي|تؤدي|تسبب|يسبب|نتيجة|يرفع|يخفض|يقلل|يزيد|ينتج\s+عن|وبالتالي)",
    flags=re.IGNORECASE,
)
_CLAIM_SENTENCE_BOUNDARY_RE = re.compile(
    r"(?<=[.!?؟])\s+(?=[A-Z0-9\u0600-\u06FF])"
)


def _safe_material_excerpt(value: Any) -> tuple[str, bool]:
    """Keep a bounded source excerpt while redacting credential-shaped text."""
    text = str(value or "")
    text = re.sub(
        r"(?i)\b(api[_ -]?key|access[_ -]?token|refresh[_ -]?token|password|secret|authorization)\b\s*[:=]\s*[^\s,;]+",
        r"\1=[REDACTED]",
        text,
    )
    text = re.sub(r"(?i)\bBearer\s+[^\s,;]+", "Bearer [REDACTED]", text)
    text = re.sub(r"(?i)\b(?:sk-[A-Za-z0-9-]{8,}|gh[pousr]_[A-Za-z0-9_]{8,})\b", "[REDACTED]", text)
    return text[:MAX_CLAIM_EXCERPT_CHARS], len(text) > MAX_CLAIM_EXCERPT_CHARS


def _material_statement_spans(value: Any) -> tuple[list[tuple[int, int, str]], bool]:
    """Split bounded response text into sentence/line fragments while retaining offsets."""
    raw = str(value or "")
    scanned = raw[:MAX_CLAIM_SCAN_CHARS]
    spans: list[tuple[int, int, str]] = []
    for part_match in re.finditer(r"[^;\r\n|]+", scanned):
        part = part_match.group(0)
        cursor = 0
        for boundary in _CLAIM_SENTENCE_BOUNDARY_RE.finditer(part):
            left = cursor
            right = boundary.start()
            fragment = part[left:right]
            leading = len(fragment) - len(fragment.lstrip())
            trailing = len(fragment.rstrip())
            if trailing > leading:
                start = part_match.start() + left + leading
                end = part_match.start() + left + trailing
                statement = raw[start:end]
                if len(statement.strip()) >= 18:
                    spans.append((start, end, statement))
            cursor = boundary.end()
        fragment = part[cursor:]
        leading = len(fragment) - len(fragment.lstrip())
        trailing = len(fragment.rstrip())
        if trailing > leading:
            start = part_match.start() + cursor + leading
            end = part_match.start() + cursor + trailing
            statement = raw[start:end]
            if len(statement.strip()) >= 18:
                spans.append((start, end, statement))
    return spans, len(raw) > MAX_CLAIM_SCAN_CHARS


def _claim_extracted_values(normalised: str) -> list[dict[str, Any]]:
    values: list[dict[str, Any]] = []
    for match in _CLAIM_MEASURE_RE.finditer(normalised):
        if len(values) >= MAX_CLAIM_VALUES:
            break
        value_raw = str(match.group("value1") or "")
        upper_raw = str(match.group("value2") or "")
        operator = str(match.group("operator") or "")
        range_sep = str(match.group("range_sep") or "")
        first = _decimal(value_raw)
        second = _decimal(upper_raw) if upper_raw else None
        values.append({
            "raw": (operator + value_raw + (range_sep + upper_raw if upper_raw else "")).strip(),
            "value": str(first) if first is not None else None,
            "upper_value": str(second) if second is not None else None,
            "operator": operator,
            "unit": str(match.group("unit") or "").strip(),
        })
    for match in _CLAIM_RATIO_RE.finditer(normalised):
        if len(values) >= MAX_CLAIM_VALUES:
            break
        values.append({
            "raw": (str(match.group("operator") or "") + match.group("left") + ":" + match.group("right")).strip(),
            "value": str(match.group("left")),
            "upper_value": str(match.group("right")),
            "operator": str(match.group("operator") or ""),
            "unit": "ratio",
        })
    for match in _CLAIM_SYMBOL_THRESHOLD_RE.finditer(normalised):
        if len(values) >= MAX_CLAIM_VALUES:
            break
        raw_value = str(match.group("value") or "")
        if any(item.get("value") == raw_value and not item.get("unit") for item in values):
            continue
        parsed = _decimal(raw_value)
        values.append({
            "raw": f"{match.group('symbol')} {match.group('operator')} {raw_value}",
            "value": str(parsed) if parsed is not None else None,
            "upper_value": None,
            "operator": str(match.group("operator") or ""),
            "unit": "",
            "symbol": str(match.group("symbol") or ""),
        })
    return values


def _material_claim_specs(statement: str) -> list[dict[str, Any]]:
    normalised = _normalise_text(statement)
    values = _claim_extracted_values(normalised)
    specs: list[dict[str, Any]] = []

    if _CLAIM_THRESHOLD_RE.search(normalised):
        specs.append({
            "claim_type": "NUMERIC_THRESHOLD",
            "detected_terms": [
                match.group(0)[:80]
                for match in list(_CLAIM_SYMBOL_THRESHOLD_RE.finditer(normalised))[:8]
            ] + [match.group(0)[:80] for match in list(_CLAIM_RATIO_RE.finditer(normalised))[:4]],
            "extracted_values": values,
        })

    units = [match.group(0)[:40] for match in list(_CLAIM_UNIT_RE.finditer(normalised))[:8]]
    basis = [match.group(0)[:100] for match in list(_CLAIM_BASIS_RE.finditer(normalised))[:4]]
    if units or basis:
        specs.append({
            "claim_type": "UNIT_OR_CONCENTRATION_BASIS",
            "detected_terms": list(dict.fromkeys(units + basis))[:10],
            "extracted_values": values,
        })

    formulas = [match.group(0)[:80] for match in list(_CLAIM_FORMULA_RE.finditer(normalised))[:12]]
    if formulas:
        specs.append({
            "claim_type": "CHEMICAL_SPECIES_OR_FORMULA",
            "detected_terms": list(dict.fromkeys(formulas))[:12],
            "extracted_values": [],
        })

    equations = [match.group(0)[:100] for match in list(_CLAIM_EQUATION_RE.finditer(normalised))[:6]]
    if equations:
        specs.append({
            "claim_type": "EQUATION_OR_MODEL",
            "detected_terms": list(dict.fromkeys(equations))[:6],
            "extracted_values": values,
        })

    standards = [match.group(0)[:100] for match in list(_CLAIM_STANDARD_METHOD_RE.finditer(normalised))[:10]]
    if standards:
        specs.append({
            "claim_type": "STANDARD_OR_TEST_METHOD",
            "detected_terms": list(dict.fromkeys(standards))[:10],
            "extracted_values": values,
        })

    causal = [match.group(0)[:100] for match in list(_CLAIM_CAUSAL_RE.finditer(normalised))[:8]]
    if causal:
        specs.append({
            "claim_type": "CAUSAL_PROCESS_ASSERTION",
            "detected_terms": list(dict.fromkeys(causal))[:8],
            "extracted_values": values,
        })
    return specs


def _extract_material_claim_rows(
    content: str,
    *,
    request_id: str,
    round_no: int,
    provider: str,
    seat_key: str,
    response_sha256: str,
    source_id: str,
    max_claims: int,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    claims: list[dict[str, Any]] = []
    candidate_count = 0
    spans, scan_truncated = _material_statement_spans(content)
    limit_reached = False
    for start, end, statement in spans:
        for spec in _material_claim_specs(statement):
            candidate_count += 1
            if len(claims) >= max(0, int(max_claims)):
                limit_reached = True
                break
            excerpt, excerpt_truncated = _safe_material_excerpt(statement)
            identity = "|".join((
                request_id, str(round_no), seat_key, response_sha256,
                str(start), spec["claim_type"], hashlib.sha256(statement.encode("utf-8")).hexdigest(),
            ))
            claims.append({
                "claim_id": "claim-" + hashlib.sha256(identity.encode("utf-8")).hexdigest()[:20],
                "request_id": request_id,
                "source_id": source_id,
                "provider": provider[:100],
                "seat_key": seat_key[:80],
                "round": int(round_no),
                "response_sha256": response_sha256,
                "claim_type": spec["claim_type"],
                "claim_excerpt": excerpt,
                "excerpt_sha256": hashlib.sha256(statement.encode("utf-8")).hexdigest(),
                "excerpt_truncated": excerpt_truncated,
                "detected_terms": spec["detected_terms"][:12],
                "extracted_values": spec["extracted_values"][:MAX_CLAIM_VALUES],
                "verification_status": "NOT_VERIFIED",
                "review_status": "REQUIRES_SOURCE_REVIEW",
                "evidence_status": "NO_SOURCE_ATTACHED",
            })
        if limit_reached:
            break
    return claims, {
        "candidate_count_lower_bound": candidate_count,
        "limit_reached": limit_reached,
        "scan_truncated": scan_truncated,
    }


def _termination_is_truncated(row: dict[str, Any]) -> bool:
    finish = str(row.get("provider_finish_reason") or "").strip().lower()
    termination = str(row.get("generation_termination_status") or "").strip().upper()
    status = str(row.get("status") or "").strip().upper()
    return (
        finish in {"length", "max_tokens", "max_output_tokens", "max_completion_tokens"}
        or termination == "TRUNCATED"
        or (status == "PARTIAL" and bool(str(row.get("content") or "").strip()))
    )


def build_independent_auditor_report(
    user_prompt: Any,
    results: Any,
    *,
    request_id: str,
    round_no: int | None = None,
) -> dict[str, Any]:
    """Build an app-owned report for the exact Request/Round without model or network calls."""
    rid = str(request_id or "").strip()
    if not rid:
        raise ValueError("AUDITOR_REQUEST_ID_REQUIRED")
    source_rows = results if isinstance(results, list) else []
    scoped_rows = []
    for row in source_rows:
        if not isinstance(row, dict):
            continue
        if str(row.get("request_id") or "").strip() != rid:
            continue
        try:
            source_round = int(row.get("round") or 0)
        except (TypeError, ValueError):
            continue
        if round_no is not None and source_round != int(round_no):
            continue
        scoped_rows.append(row)

    participant_assessments: list[dict[str, Any]] = []
    source_manifest: list[dict[str, Any]] = []
    source_texts: dict[str, str] = {}
    findings: list[dict[str, Any]] = []
    material_claims: list[dict[str, Any]] = []
    material_claim_scan_truncated_sources = 0
    material_claim_limit_reached = False
    material_claim_sources_scanned = 0
    unverified_url_count = 0
    successful_count = 0
    partial_count = 0
    truncated_count = 0

    for row in scoped_rows[:MAX_SOURCES]:
        seat_key = str(row.get("seat") or row.get("seat_key") or "").strip()[:80]
        provider = str(row.get("name") or row.get("provider") or seat_key or "Unknown")[:100]
        model = str(row.get("executed_model") or row.get("model") or "")[:160]
        status = str(row.get("status") or "UNKNOWN").strip().upper()
        content = str(row.get("content") or "")
        digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
        finish_reason = str(row.get("provider_finish_reason") or "").strip().upper()
        termination = str(row.get("generation_termination_status") or "UNCONFIRMED").strip().upper()
        links = _URL_RE.findall(content)
        unverified_url_count += len(links)

        participant_assessments.append({
            "provider": provider,
            "seat_key": seat_key,
            "model": model,
            "status": status,
            "response_sha256": digest,
            "response_chars": len(content),
            "provider_finish_reason": finish_reason,
            "generation_termination_status": termination,
            "source_link_count": len(links),
            "source_links_verified": False,
        })

        if status in {"SUCCESS", "PARTIAL"} and content.strip() and seat_key:
            source_id = f"source-{len(source_manifest) + 1}"
            source_manifest.append({
                "source_id": source_id,
                "provider": provider,
                "seat_key": seat_key,
                "model": model,
                "round": int(row.get("round") or 0),
                "participant_context_mode": str(row.get("participant_context_mode") or "UNCONFIRMED"),
                "participant_stage": str(row.get("participant_stage") or "STANDARD_RESPONSE"),
                "source_status": status,
                "provider_finish_reason": finish_reason,
                "response_sha256": digest,
                "content_chars": len(content),
            })
            source_texts[source_id] = content
            material_claim_sources_scanned += 1
            remaining_claim_capacity = min(
                MAX_CLAIMS_PER_SOURCE,
                max(0, MAX_TOTAL_CLAIMS - len(material_claims)),
            )
            if remaining_claim_capacity > 0:
                extracted_claims, claim_metrics = _extract_material_claim_rows(
                    content,
                    request_id=rid,
                    round_no=int(row.get("round") or 0),
                    provider=provider,
                    seat_key=seat_key,
                    response_sha256=digest,
                    source_id=source_id,
                    max_claims=remaining_claim_capacity,
                )
                material_claims.extend(extracted_claims)
                material_claim_scan_truncated_sources += int(bool(claim_metrics.get("scan_truncated")))
                material_claim_limit_reached = (
                    material_claim_limit_reached or bool(claim_metrics.get("limit_reached"))
                )
            else:
                material_claim_limit_reached = True
            if status == "SUCCESS":
                successful_count += 1
            if status == "PARTIAL":
                partial_count += 1

            if _termination_is_truncated(row):
                truncated_count += 1
                findings.append({
                    "finding_code": "PARTICIPANT_OUTPUT_TRUNCATED_OR_PARTIAL",
                    "severity": "REVIEW",
                    "provider": provider,
                    "seat_key": seat_key,
                    "response_sha256": digest,
                    "claim_excerpt": _safe_excerpt(content[-MAX_EXCERPT_CHARS:]),
                    "message": (
                        "The application/provider completion metadata marks this response as partial "
                        "or stopped at an output limit. Use the visible text only; do not assume "
                        "the answer includes its complete conclusion or requested deliverables."
                    ),
                })

            findings.extend(
                _chemistry_basis_findings(
                    content,
                    provider=provider,
                    seat_key=seat_key,
                    response_sha256=digest,
                )
            )

    deterministic_checks = audit_task_sources(
        str(user_prompt or ""),
        source_manifest,
        source_texts,
    )
    for check in deterministic_checks:
        assessment = str(check.get("accuracy_assessment") or "UNVERIFIED").upper()
        if assessment not in {"INCORRECT", "PARTIALLY_CORRECT"}:
            continue
        source = next(
            (item for item in source_manifest if item.get("source_id") == check.get("source_id")),
            {},
        )
        findings.append({
            "finding_code": "SUPPORTED_DETERMINISTIC_TASK_RULE_" + assessment,
            "severity": "MATERIAL" if assessment == "INCORRECT" else "REVIEW",
            "provider": str(source.get("provider") or ""),
            "seat_key": str(source.get("seat_key") or ""),
            "response_sha256": str(source.get("response_sha256") or ""),
            "case_number": check.get("case_number"),
            "validator": check.get("validator"),
            "message": str(check.get("detail") or "A supported deterministic check reported a discrepancy.")[:700],
            "rule_scope": "Only the exact deterministic task family named by the validator.",
        })

    findings = findings[:MAX_FINDINGS]
    rule_count = len(deterministic_checks)
    material_count = sum(1 for item in findings if item.get("severity") == "MATERIAL")
    review_count = sum(1 for item in findings if item.get("severity") == "REVIEW")
    response_record_count = len(participant_assessments)
    source_count = len(source_manifest)
    material_claim_counts: dict[str, int] = {}
    for claim in material_claims:
        claim_type = str(claim.get("claim_type") or "UNCLASSIFIED")
        material_claim_counts[claim_type] = material_claim_counts.get(claim_type, 0) + 1
    material_claim_ledger_status = (
        "EXTRACTION_BOUNDED_REQUIRES_SOURCE_REVIEW"
        if material_claims and (material_claim_limit_reached or material_claim_scan_truncated_sources)
        else "EXTRACTION_BOUNDED_NO_CLAIMS_DETECTED"
        if material_claim_limit_reached or material_claim_scan_truncated_sources
        else "EXTRACTED_REQUIRES_SOURCE_REVIEW"
        if material_claims
        else "NO_MATERIAL_CLAIMS_DETECTED"
    )
    material_claim_ledger = {
        "schema": CLAIM_LEDGER_SCHEMA,
        "status": material_claim_ledger_status,
        "request_id": rid,
        "round": int(round_no) if round_no is not None else None,
        "claim_count": len(material_claims),
        "counts_by_type": material_claim_counts,
        "claims": material_claims,
        "participant_sources_scanned": material_claim_sources_scanned,
        "scan_truncated_source_count": material_claim_scan_truncated_sources,
        "claim_limit_reached": material_claim_limit_reached,
        "verification_status": "NOT_VERIFIED",
        "review_status": "REQUIRES_SOURCE_REVIEW",
        "source_support_status": "NOT_ASSESSED",
        "factual_verification": "NOT_PROVEN",
        "additional_model_calls": 0,
        "network_requests": 0,
    }
    report_status = (
        "NOT_ENOUGH_PARTICIPANT_OUTPUTS" if not source_count
        else "COMPLETED_WITH_FINDINGS" if findings
        else "COMPLETED_NO_RULE_TRIGGERED"
    )
    report = {
        "schema": SCHEMA,
        "status": report_status,
        "request_id": rid,
        "round": int(round_no) if round_no is not None else None,
        "method": "APPLICATION_OWNED_DETERMINISTIC_POST_GENERATION_AUDIT",
        "application_owned": True,
        "participant_outputs_modified": False,
        "additional_model_calls": 0,
        "network_requests": 0,
        "participant_count": source_count,
        "response_record_count": response_record_count,
        "successful_participant_count": successful_count,
        "partial_participant_count": partial_count,
        "truncated_participant_count": truncated_count,
        "material_finding_count": material_count,
        "review_finding_count": review_count,
        "unverified_source_link_count": unverified_url_count,
        "source_links_verified": False,
        "participant_assessments": participant_assessments,
        "deterministic_rule_assessments": deterministic_checks,
        "findings": findings,
        "coverage": {
            "deterministic_task_checks": rule_count,
            "nickel_hydrate_basis_checks": "APPLIED_TO_EXPLICIT_MATCHING_STATEMENTS",
            "general_semantic_relevance": "NOT_ASSESSED",
            "general_scientific_truth": "NOT_ASSESSED",
            "external_source_content": "NOT_FETCHED_BY_THIS_AUDIT",
            "material_claim_ledger": material_claim_ledger_status,
            "material_claims_extracted": len(material_claims),
        },
        "material_claim_ledger": material_claim_ledger,
        "limitations": [
            "No rule triggered is not proof that the participant answer is factually correct.",
            "Only explicitly supported local rules are reported as deterministic findings.",
            "Participant-provided source links are counted but are not authenticated or content-verified here.",
            "The nickel checks cover hydrated salt-to-ion mass-basis consistency only; they do not validate bath family, process setpoints, plant data or standards compliance.",
            "The report does not rewrite, suppress, rank or replace participant outputs.",
            "The material-claim ledger records extracted candidate statements only; every entry remains NOT_VERIFIED and REQUIRES_SOURCE_REVIEW until claim-specific evidence is assessed.",
            "Claim extraction is bounded and offline. No source is fetched and no claim is classified as true or false by extraction alone.",
        ],
        "summary": (
            f"{source_count} participant response(s) assessed; {material_count} material finding(s), "
            f"{review_count} review finding(s); {rule_count} recognized deterministic task check(s); "
            f"{len(material_claims)} material claim candidate(s) queued for source review."
        ),
    }
    return report


def add_chairman_confidence_review(report: Any, chairman_result: Any) -> dict[str, Any]:
    """Preserve the model's stated confidence and expose auditor/model disagreement separately."""
    output = dict(report) if isinstance(report, dict) else {}
    chairman = chairman_result if isinstance(chairman_result, dict) else {}
    confidence = str(chairman.get("confidence_level") or "").strip().upper()
    material_codes = [
        str(item.get("finding_code") or "")
        for item in (output.get("findings") or [])
        if isinstance(item, dict) and str(item.get("severity") or "").upper() == "MATERIAL"
    ]
    if not confidence:
        status = "CHAIRMAN_CONFIDENCE_NOT_AVAILABLE"
    elif confidence == "HIGH" and material_codes:
        status = "HIGH_MODEL_CONFIDENCE_CONFLICTS_WITH_AUDITOR_FINDINGS"
    elif confidence == "HIGH":
        status = "HIGH_MODEL_CONFIDENCE_NOT_INDEPENDENTLY_CERTIFIED"
    else:
        status = "MODEL_CONFIDENCE_RETAINED_NOT_INDEPENDENTLY_CALIBRATED"
    output["chairman_confidence_review"] = {
        "model_reported_confidence": confidence or "UNASSESSED",
        "assessment_status": status,
        "material_finding_codes": material_codes,
        "model_confidence_changed": False,
        "explanation": (
            "The auditor preserves the Chairman's own confidence label. This application-owned "
            "assessment is displayed separately and does not impose a global confidence cap."
        ),
    }
    return output


def chairman_audit_context(report: Any) -> dict[str, Any]:
    """Return compact post-generation audit and metadata-discovery context to the one Chairman call."""
    data = report if isinstance(report, dict) else {}
    findings = []
    for item in (data.get("findings") or [])[:20]:
        if not isinstance(item, dict):
            continue
        findings.append({
            "finding_code": str(item.get("finding_code") or "")[:100],
            "severity": str(item.get("severity") or "INFO")[:24],
            "provider": str(item.get("provider") or "")[:100],
            "seat_key": str(item.get("seat_key") or "")[:80],
            "validator": str(item.get("validator") or "")[:100],
            "case_number": item.get("case_number"),
            "message": str(item.get("message") or "")[:700],
            "calculation": dict(item.get("calculation") or {}) if isinstance(item.get("calculation"), dict) else {},
        })
    raw_discovery = data.get("external_evidence_discovery")
    discovery = raw_discovery if isinstance(raw_discovery, dict) else {}
    candidates = []
    for item in (discovery.get("results") or [])[:5]:
        if not isinstance(item, dict):
            continue
        candidates.append({
            "title": str(item.get("title") or "")[:320],
            "authors": [str(author)[:140] for author in (item.get("authors") or [])[:8]],
            "year": str(item.get("year") or "")[:4],
            "publisher": str(item.get("publisher") or "")[:180],
            "container_title": str(item.get("container_title") or "")[:180],
            "doi": str(item.get("doi") or "")[:180],
            "doi_url": str(item.get("doi_url") or "")[:260],
            "evidence_status": "METADATA_CANDIDATE_NOT_CLAIM_VERIFICATION",
        })
    external_discovery = {
        "status": str(discovery.get("status") or "NOT_REQUESTED")[:80],
        "provider": str(discovery.get("provider") or "Crossref REST API public pool")[:100],
        "topic": str(discovery.get("topic") or "")[:180],
        "result_count": len(candidates),
        "metadata_only": True,
        "claim_support_status": "NOT_ASSESSED",
        "factual_verification": "NOT_PROVEN",
        "network_requests": int(discovery.get("network_requests") or 0),
        "automatic_retries": 0,
        "results": candidates,
    }
    raw_ledger = data.get("material_claim_ledger")
    ledger = raw_ledger if isinstance(raw_ledger, dict) else {}
    compact_claims = []
    for item in (ledger.get("claims") or [])[:48]:
        if not isinstance(item, dict):
            continue
        values = []
        for value in (item.get("extracted_values") or [])[:MAX_CLAIM_VALUES]:
            if not isinstance(value, dict):
                continue
            values.append({
                "raw": str(value.get("raw") or "")[:60],
                "value": str(value.get("value") or "")[:40],
                "upper_value": str(value.get("upper_value") or "")[:40],
                "operator": str(value.get("operator") or "")[:12],
                "unit": str(value.get("unit") or "")[:32],
                "symbol": str(value.get("symbol") or "")[:16],
            })
        compact_claims.append({
            "claim_id": str(item.get("claim_id") or "")[:32],
            "claim_type": str(item.get("claim_type") or "UNCLASSIFIED")[:80],
            "provider": str(item.get("provider") or "")[:100],
            "seat_key": str(item.get("seat_key") or "")[:80],
            "round": item.get("round"),
            "response_sha256": str(item.get("response_sha256") or "")[:64],
            "extracted_values": values,
            "verification_status": "NOT_VERIFIED",
            "review_status": "REQUIRES_SOURCE_REVIEW",
            "evidence_status": "NO_SOURCE_ATTACHED",
        })
    raw_counts = ledger.get("counts_by_type")
    compact_counts = {
        str(key)[:80]: int(value or 0)
        for key, value in list(raw_counts.items())[:8]
    } if isinstance(raw_counts, dict) else {}
    compact_ledger = {
        "schema": CLAIM_LEDGER_SCHEMA,
        "status": str(ledger.get("status") or "NOT_AVAILABLE")[:80],
        "claim_count": int(ledger.get("claim_count") or 0),
        "counts_by_type": compact_counts,
        "claims": compact_claims,
        "verification_status": "NOT_VERIFIED",
        "review_status": "REQUIRES_SOURCE_REVIEW",
        "source_support_status": "NOT_ASSESSED",
        "factual_verification": "NOT_PROVEN",
        "additional_model_calls": 0,
        "network_requests": 0,
        "excerpts_included": False,
    }
    return {
        "schema": SCHEMA,
        "status": str(data.get("status") or "NOT_AVAILABLE"),
        "method": str(data.get("method") or "APPLICATION_OWNED_DETERMINISTIC_POST_GENERATION_AUDIT"),
        "summary": str(data.get("summary") or "")[:500],
        "findings": findings,
        "material_claim_ledger": compact_ledger,
        "external_evidence_discovery": external_discovery,
        "limitations": [str(item)[:350] for item in (data.get("limitations") or [])[:8]],
        "source_links_verified": False,
        "additional_model_calls": 0,
        "network_requests": int(external_discovery.get("network_requests") or 0),
    }
