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



# Bounded material-claim extraction. These are text-span candidates only:
# the extractor does not judge truth, retrieve sources, or call an AI provider.
MAX_MATERIAL_CLAIMS = 160
MAX_MATERIAL_CLAIMS_PER_SOURCE = 24
MAX_MATERIAL_ANALYSIS_CHARS_PER_SOURCE = 50000
# Reserve part of each source's row budget for different technical claim classes.
# This prevents numeric-heavy answers from crowding out equations, standards,
# chemistry, and causal/process statements.
_MATERIAL_CLAIM_TYPE_LIMITS = {
    "NUMERIC_THRESHOLD": 6,
    "UNIT_OR_BASIS": 4,
    "CHEMICAL_FORMULA_OR_SPECIES": 4,
    "EQUATION_OR_NAMED_RELATION": 3,
    "STANDARD_OR_TEST_METHOD": 3,
    "CAUSAL_OR_PROCESS_ASSERTION": 4,
}

_MATERIAL_UNIT = (
    r"°\s*C|℃|µm|μm|um|microns?|micromet(?:er|re)s?|"
    r"A\s*/\s*dm(?:\^?2|[²2])|A\s*/\s*cm(?:\^?2|[²2])|"
    r"g\s*/\s*cm(?:\^?3|[³3])|mg\s*/\s*m(?:\^?3|[³3])|"
    r"m(?:\^?3|[³3])\s*/\s*h|l\s*/\s*min|ml\s*/\s*min|"
    r"mg\s*/\s*l|g\s*/\s*l|ppm|ppb|cP|mPa\s*\.?\s*s|"
    r"mol\s*/\s*l|g\s*/\s*mol|wt\s*%|%|kV|V|ms"
)
_MATERIAL_NUMERIC_RE = re.compile(
    rf"(?P<operator>≥|≤|>=|<=|>|<|≈|~|±)?\s*"
    rf"(?P<value>{_NUMBER})"
    rf"(?:\s*(?P<range_separator>–|—|−|-|\bto\b|إلى)\s*(?P<upper_value>{_NUMBER})"
    rf"|\s*:\s*(?P<ratio_denominator>{_NUMBER}))?"
    rf"\s*(?P<unit>{_MATERIAL_UNIT})?",
    flags=re.IGNORECASE,
)
_MATERIAL_PARAMETER_RE = re.compile(
    r"wire[\s‑-]*to[\s‑-]*wall|ratio|reynolds|\bRe\b|\bpH\b|"
    r"current\s*density|voltage|thickness|temperature|flow\s*rate|"
    r"كثافة\s*التيار|سمك|سماكة|حرارة|درجة\s*الحرارة|نسبة|معدل\s*التدفق",
    flags=re.IGNORECASE,
)
_MATERIAL_FORMULA_RE = re.compile(
    r"(?<![A-Za-z0-9])(?:"
    r"Ni\s*SO[₄4](?:\s*[·⋅]\s*6\s*H[₂2]O)?|"
    r"Ni\s*Cl[₂2](?:\s*[·⋅]\s*6\s*H[₂2]O)?|"
    r"H[₂2]\s*SO[₄4]|SO[₄4](?:[²2]\s*[−⁻-])?|"
    r"Ni[²2]\s*[+⁺]|Ni\s*\+\+|Cl\s*[−⁻-]|"
    r"Cu(?:[²2]\s*[+⁺]|\s*\+\+)|Zn[²2]\s*[+⁺]|"
    r"H\s*[+⁺]|OH\s*[−⁻-]|NaOH|HCl|H[₂2]O"
    r")(?![A-Za-z0-9])"
)
_MATERIAL_EQUATION_RE = re.compile(
    r"\bPirani\s+equation\b|"
    r"(?<!\w)(?:Δ\s*V|d\s*h\s*/\s*d\s*t|dh\s*/\s*dt|"
    r"J|Re|I|A|h|k_m|kD|v|ρ|η)\s*=\s*[^;\r\n]{2,110}",
    flags=re.IGNORECASE,
)
_MATERIAL_STANDARD_RE = re.compile(
    r"\bASTM\s+(?:[A-Z]\s*)?\d{2,5}[A-Z0-9.-]*\b|"
    r"\bISO\s+\d{3,6}(?:-\d+)?\b|\bEN\s+\d{3,6}(?:-\d+)?\b|"
    r"\bDIN\s+\d{3,6}(?:-\d+)?\b|\bAMS\s+\d{3,6}[A-Z0-9.-]*\b|"
    r"\bXRF\b|X[\s\-‐‑‒–—−]?RF\b|X[\s-]?ray\s+fluorescence|\bPIV\b|\bCFD\b|\bSCADA\b|"
    r"\bICP(?:-|\s)?OES\b",
    flags=re.IGNORECASE,
)
_MATERIAL_BASIS_RE = re.compile(
    r"\b(?:as\s+(?:free\s+)?(?:Ni[²2]\s*[+⁺]|Ni\s*\+\+|salt|"
    r"elemental\s+nickel|ionic\s+nickel|nickel\s+ions?|"
    r"Cl\s*[−⁻-]|chloride\s+ions?)|"
    r"expressed\s+as\s+(?:salt|nickel|Ni[²2]\s*[+⁺]|Cl\s*[−⁻-])|"
    r"reported\s+as\s+(?:salt|nickel|Ni[²2]\s*[+⁺]|Cl\s*[−⁻-])|"
    r"on\s+(?:a|the)\s+(?:salt|ionic|elemental)\s+basis)(?=\s|[,.;:)]|$)|"
    r"على\s+أساس\s+(?:أَيوني|أيو?نات|الملح|النيكل)|"
    r"باعتبار\s+(?:الملح|أيونات?\s+النيكل|النيكل\s+الأيوني)",
    flags=re.IGNORECASE,
)
_MATERIAL_CAUSAL_RE = re.compile(
    r"\b(?:causes?|caused\s+by|due\s+to|because|leads?\s+to|"
    r"results?\s+in|resulting\s+in|driven\s+by|attributable\s+to|"
    r"depends?\s+on|increases?|decreases?|reduces?|raises?|lowers?)\b|"
    r"بسبب|يؤدي(?:\s+إلى)?|تؤدي(?:\s+إلى)?|نتيجة|ينتج(?:\s+عن)?|"
    r"يزيد|يقلل|يرفع|يخفض|يعتمد\s+على|ناجم(?:ة)?\s+عن|يرجع\s+إلى",
    flags=re.IGNORECASE,
)
_MATERIAL_CLAUSE_BOUNDARY_RE = re.compile(
    r"[\r\n;|]+|(?<=[.!?؟])\s+(?=[A-Z0-9\u0600-\u06FF])"
)


def _material_claim_clause_span(text: str, start: int, end: int) -> tuple[int, int]:
    left = 0
    for boundary in _MATERIAL_CLAUSE_BOUNDARY_RE.finditer(text, 0, start):
        left = boundary.end()
    right_match = _MATERIAL_CLAUSE_BOUNDARY_RE.search(text, end)
    right = right_match.start() if right_match else len(text)
    while left < right and text[left].isspace():
        left += 1
    while right > left and text[right - 1].isspace():
        right -= 1
    return left, right


def _material_claim_excerpt(text: str, clause_start: int, clause_end: int, match_start: int, match_end: int) -> str:
    left, right = clause_start, clause_end
    if right - left > MAX_EXCERPT_CHARS:
        context = max(24, (MAX_EXCERPT_CHARS - max(1, match_end - match_start)) // 2)
        left = max(left, match_start - context)
        right = min(right, left + MAX_EXCERPT_CHARS)
        if right < match_end:
            right = match_end
            left = max(clause_start, right - MAX_EXCERPT_CHARS)
    return _safe_excerpt(text[left:right])


def build_material_claim_ledger(
    request_id: str,
    sources: Any,
    source_texts: Any,
    *,
    round_no: int | None = None,
) -> dict[str, Any]:
    """Extract bounded typed claim candidates from already-scoped participant outputs."""
    rid = str(request_id or "").strip()
    if not rid:
        raise ValueError("MATERIAL_CLAIM_REQUEST_ID_REQUIRED")
    source_rows = sources if isinstance(sources, list) else []
    text_map = source_texts if isinstance(source_texts, dict) else {}
    claims: list[dict[str, Any]] = []
    omitted = 0
    truncated_sources = 0
    analysed_sources = 0
    selected_sources = source_rows[:MAX_SOURCES]

    for source in selected_sources:
        if not isinstance(source, dict):
            continue
        source_id = str(source.get("source_id") or "").strip()[:40]
        content = text_map.get(source_id)
        if not source_id or not isinstance(content, str) or not content.strip():
            continue
        try:
            source_round = int(source.get("round") or 0)
        except (TypeError, ValueError):
            continue
        if round_no is not None and source_round != int(round_no):
            continue
        analysed_sources += 1
        if len(content) > MAX_MATERIAL_ANALYSIS_CHARS_PER_SOURCE:
            truncated_sources += 1
        analysed = content[:MAX_MATERIAL_ANALYSIS_CHARS_PER_SOURCE]
        provider = str(source.get("provider") or "Unknown")[:100]
        seat_key = str(source.get("seat_key") or "")[:80]
        response_sha = str(source.get("response_sha256") or "").lower()
        seen: set[tuple[Any, ...]] = set()
        local_count = 0
        local_type_counts: dict[str, int] = {}

        def add_claim(
            claim_type: str,
            match_start: int,
            match_end: int,
            matched_text: str,
            extracted_value: dict[str, Any],
            *,
            dimensions: list[str] | None = None,
            clause_span: tuple[int, int] | None = None,
            dedupe_key: tuple[Any, ...] | None = None,
        ) -> None:
            nonlocal omitted, local_count
            if match_start < 0 or match_end <= match_start:
                return
            key = dedupe_key or (claim_type, match_start, match_end)
            if key in seen:
                return
            seen.add(key)
            type_limit = _MATERIAL_CLAIM_TYPE_LIMITS.get(
                claim_type, MAX_MATERIAL_CLAIMS_PER_SOURCE
            )
            if (
                local_count >= MAX_MATERIAL_CLAIMS_PER_SOURCE
                or local_type_counts.get(claim_type, 0) >= type_limit
                or len(claims) >= MAX_MATERIAL_CLAIMS
            ):
                omitted += 1
                return
            clause_start, clause_end = clause_span or _material_claim_clause_span(
                analysed, match_start, match_end
            )
            match_excerpt = _safe_excerpt(matched_text)
            claim_excerpt = _material_claim_excerpt(
                analysed, clause_start, clause_end, match_start, match_end
            )
            fingerprint_seed = (
                f"{rid}|{source_round}|{seat_key}|{response_sha}|{claim_type}|"
                f"{match_start}|{match_end}|{matched_text}"
            )
            claims.append({
                "claim_id": hashlib.sha256(fingerprint_seed.encode("utf-8")).hexdigest()[:24],
                "request_id": rid,
                "round": source_round,
                "source_id": source_id,
                "provider": provider,
                "seat_key": seat_key,
                "claim_type": claim_type,
                "claim_dimensions": list(dict.fromkeys(dimensions or [claim_type]))[:4],
                "claim_excerpt": claim_excerpt,
                "matched_text": match_excerpt,
                "source_char_start": int(match_start),
                "source_char_end": int(match_end),
                "response_sha256": response_sha,
                "extracted_value": extracted_value,
                "verification_status": "NOT_VERIFIED",
                "review_status": "REQUIRES_SOURCE_REVIEW",
                "evidence_status": "NO_SOURCE_ATTACHED",
                "extraction_status": "PATTERN_MATCH_ONLY",
            })
            local_count += 1
            local_type_counts[claim_type] = local_type_counts.get(claim_type, 0) + 1

        for match in _MATERIAL_NUMERIC_RE.finditer(analysed):
            clause_start, clause_end = _material_claim_clause_span(
                analysed, match.start(), match.end()
            )
            clause = analysed[clause_start:clause_end]
            parameter = _MATERIAL_PARAMETER_RE.search(clause)
            unit = str(match.group("unit") or "").strip()
            operator = str(match.group("operator") or "").strip()
            ratio_denominator = str(match.group("ratio_denominator") or "").strip()
            if not unit and not operator and not ratio_denominator and parameter is None:
                continue
            if ratio_denominator:
                unit = "ratio"
            dimensions = ["NUMERIC_THRESHOLD"]
            if unit:
                dimensions.append("UNIT_OR_BASIS")
            extracted = {
                "value": str(match.group("value") or ""),
                "upper_value": str(match.group("upper_value") or ""),
                "ratio_denominator": ratio_denominator,
                "operator": operator,
                "range_separator": str(match.group("range_separator") or ""),
                "unit": unit,
                "parameter_hint": _safe_excerpt(parameter.group(0) or "")[:60] if parameter else "",
            }
            add_claim(
                "NUMERIC_THRESHOLD",
                match.start(),
                match.end(),
                match.group(0),
                extracted,
                dimensions=dimensions,
                clause_span=(clause_start, clause_end),
            )
        for match in _MATERIAL_FORMULA_RE.finditer(analysed):
            clause_start, clause_end = _material_claim_clause_span(
                analysed, match.start(), match.end()
            )
            add_claim(
                "CHEMICAL_FORMULA_OR_SPECIES",
                match.start(),
                match.end(),
                match.group(0),
                {"formula_or_species": match.group(0)},
                clause_span=(clause_start, clause_end),
            )

        for match in _MATERIAL_EQUATION_RE.finditer(analysed):
            clause_start, clause_end = _material_claim_clause_span(
                analysed, match.start(), match.end()
            )
            add_claim(
                "EQUATION_OR_NAMED_RELATION",
                match.start(),
                match.end(),
                match.group(0),
                {"equation_or_named_relation": _safe_excerpt(match.group(0))[:140]},
                clause_span=(clause_start, clause_end),
            )

        for match in _MATERIAL_STANDARD_RE.finditer(analysed):
            clause_start, clause_end = _material_claim_clause_span(
                analysed, match.start(), match.end()
            )
            add_claim(
                "STANDARD_OR_TEST_METHOD",
                match.start(),
                match.end(),
                match.group(0),
                {"standard_or_method": match.group(0)[:100]},
                clause_span=(clause_start, clause_end),
            )

        for match in _MATERIAL_BASIS_RE.finditer(analysed):
            clause_start, clause_end = _material_claim_clause_span(
                analysed, match.start(), match.end()
            )
            clause = analysed[clause_start:clause_end]
            units = [str(item.group(0)).strip() for item in _MATERIAL_NUMERIC_RE.finditer(clause) if item.group("unit")]
            add_claim(
                "UNIT_OR_BASIS",
                match.start(),
                match.end(),
                match.group(0),
                {"basis_phrase": _safe_excerpt(match.group(0))[:120], "nearby_units": units[:6]},
                dimensions=["UNIT_OR_BASIS"],
                clause_span=(clause_start, clause_end),
            )

        causal_clauses: set[tuple[int, int]] = set()
        for match in _MATERIAL_CAUSAL_RE.finditer(analysed):
            clause_start, clause_end = _material_claim_clause_span(
                analysed, match.start(), match.end()
            )
            clause_key = (clause_start, clause_end)
            if clause_key in causal_clauses:
                continue
            causal_clauses.add(clause_key)
            add_claim(
                "CAUSAL_OR_PROCESS_ASSERTION",
                match.start(),
                match.end(),
                match.group(0),
                {"relationship_marker": match.group(0)[:80]},
                clause_span=(clause_start, clause_end),
                dedupe_key=("CAUSAL_OR_PROCESS_ASSERTION", clause_start, clause_end),
            )

    claims.sort(key=lambda item: (
        int(str(item.get("source_id") or "source-0").split("-")[-1]),
        int(item.get("source_char_start") or 0),
        str(item.get("claim_type") or ""),
    ))
    counts: dict[str, int] = {}
    for item in claims:
        claim_type = str(item.get("claim_type") or "UNKNOWN")
        counts[claim_type] = counts.get(claim_type, 0) + 1
    return {
        "schema": "ai-council-material-claim-ledger/v1",
        "status": "CLAIMS_EXTRACTED_REQUIRING_SOURCE_REVIEW" if claims else "NO_CANDIDATES_EXTRACTED",
        "request_id": rid,
        "round": int(round_no) if round_no is not None else None,
        "extraction_method": "BOUNDED_DETERMINISTIC_TEXT_SPAN_EXTRACTION",
        "source_response_count": analysed_sources,
        "claim_count": len(claims),
        "counts_by_type": counts,
        "claims": claims,
        "omitted_claim_count": omitted,
        "truncated_source_count": truncated_sources,
        "max_claims": MAX_MATERIAL_CLAIMS,
        "max_claims_per_source": MAX_MATERIAL_CLAIMS_PER_SOURCE,
        "max_analysed_chars_per_source": MAX_MATERIAL_ANALYSIS_CHARS_PER_SOURCE,
        "verification_status": "NOT_VERIFIED",
        "review_status": "REQUIRES_SOURCE_REVIEW",
        "evidence_status": "NO_SOURCE_ATTACHED",
        "participant_outputs_modified": False,
        "additional_model_calls": 0,
        "network_requests": 0,
        "limitations": [
            "Pattern extraction locates candidate technical statements; it does not establish whether they are true, false, applicable or complete.",
            "No source is fetched or attached automatically. Participant URLs and bibliographic mentions are not treated as evidence.",
            "Numeric values are preserved as text with their local unit/operator context; no plant setpoint is recommended.",
            "The input scan is bounded per participant response; truncated scan coverage is recorded separately.",
        ],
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
    material_claim_ledger = build_material_claim_ledger(
        rid,
        source_manifest,
        source_texts,
        round_no=round_no,
    )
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
        "material_claim_ledger": material_claim_ledger,
        "coverage": {
            "typed_material_claim_extraction": "BOUNDED_PATTERN_MATCHES_REQUIRING_SOURCE_REVIEW",
            "deterministic_task_checks": rule_count,
            "nickel_hydrate_basis_checks": "APPLIED_TO_EXPLICIT_MATCHING_STATEMENTS",
            "general_semantic_relevance": "NOT_ASSESSED",
            "general_scientific_truth": "NOT_ASSESSED",
            "external_source_content": "NOT_FETCHED_BY_THIS_AUDIT",
        },
        "limitations": [
            "No rule triggered is not proof that the participant answer is factually correct.",
            "Only explicitly supported local rules are reported as deterministic findings.",
            "Participant-provided source links are counted but are not authenticated or content-verified here.",
            "The nickel checks cover hydrated salt-to-ion mass-basis consistency only; they do not validate bath family, process setpoints, plant data or standards compliance.",
            "The report does not rewrite, suppress, rank or replace participant outputs.",
            "Material-claim ledger rows are bounded extraction candidates only; NOT_VERIFIED means evidence is not attached, not that a claim is false.",
        ],
        "summary": (
            f"{source_count} participant response(s) assessed; {material_count} material finding(s), "
            f"{review_count} review finding(s); {rule_count} recognized deterministic task check(s); "
            f"{int(material_claim_ledger.get('claim_count') or 0)} material claim candidate(s) require source review."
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
    raw_ledger = raw_ledger if isinstance(raw_ledger, dict) else {}
    compact_claims = []
    for item in (raw_ledger.get("claims") or [])[:12]:
        if not isinstance(item, dict):
            continue
        extracted = item.get("extracted_value")
        compact_claims.append({
            "claim_id": str(item.get("claim_id") or "")[:32],
            "provider": str(item.get("provider") or "")[:100],
            "seat_key": str(item.get("seat_key") or "")[:80],
            "round": item.get("round"),
            "claim_type": str(item.get("claim_type") or "")[:64],
            "claim_dimensions": [str(value)[:40] for value in (item.get("claim_dimensions") or [])[:4]],
            "matched_text": str(item.get("matched_text") or "")[:140],
            "source_char_start": int(item.get("source_char_start") or 0),
            "source_char_end": int(item.get("source_char_end") or 0),
            "response_sha256": str(item.get("response_sha256") or "")[:64],
            "extracted_value": dict(extracted) if isinstance(extracted, dict) else {},
            "verification_status": "NOT_VERIFIED",
            "review_status": "REQUIRES_SOURCE_REVIEW",
            "evidence_status": "NO_SOURCE_ATTACHED",
        })
    compact_ledger = {
        "schema": str(raw_ledger.get("schema") or "ai-council-material-claim-ledger/v1"),
        "status": str(raw_ledger.get("status") or "NOT_AVAILABLE")[:80],
        "claim_count": int(raw_ledger.get("claim_count") or 0),
        "counts_by_type": {str(key)[:64]: max(0, int(value)) for key, value in (raw_ledger.get("counts_by_type") or {}).items() if isinstance(value, (int, float))},
        "claims_in_context": len(compact_claims),
        "omitted_from_context": max(0, int(raw_ledger.get("claim_count") or 0) - len(compact_claims)),
        "verification_status": "NOT_VERIFIED",
        "review_status": "REQUIRES_SOURCE_REVIEW",
        "evidence_status": "NO_SOURCE_ATTACHED",
        "participant_outputs_modified": False,
        "additional_model_calls": 0,
        "network_requests": 0,
        "claims": compact_claims,
        "instruction": (
            "These are candidate text spans only. Match them to the original source by seat and offsets; "
            "do not treat extraction, a missing source, or NOT_VERIFIED as proof of error or correctness."
        ),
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
