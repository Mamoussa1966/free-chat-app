from __future__ import annotations

"""Deterministic, narrowly scoped checks for recognized calculation tasks.

This module never calls a model or network service. It only reports CORRECT /
PARTIALLY_CORRECT / INCORRECT when a prompt and source response contain enough
structured evidence for one of the explicitly supported task families. Unknown
or ambiguous tasks remain UNVERIFIED.
"""

from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_HALF_UP
import ipaddress
import re
import unicodedata
from typing import Any


def _norm(value: Any) -> str:
    text = unicodedata.normalize("NFKC", str(value or "")).casefold()
    text = "".join(
        char for char in unicodedata.normalize("NFKD", text)
        if not unicodedata.combining(char)
    )
    text = text.translate(str.maketrans({
        "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",
        "ى": "ي", "ئ": "ي", "ؤ": "و", "ة": "ه",
        "ک": "ك", "ی": "ي",
    }))
    return re.sub(r"\s+", " ", text).strip()


def _number(value: str) -> Decimal | None:
    raw = unicodedata.normalize("NFKC", str(value or "")).strip()
    raw = raw.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    raw = raw.replace("−", "-").replace("٬", ",").replace("٫", ".")
    raw = re.sub(r"[^0-9,.\-+]", "", raw)
    if not raw or raw in {".", ",", "-", "+"}:
        return None
    if "," in raw and "." in raw:
        if raw.rfind(",") > raw.rfind("."):
            raw = raw.replace(".", "").replace(",", ".")
        else:
            raw = raw.replace(",", "")
    elif "," in raw:
        left, right = raw.rsplit(",", 1)
        raw = left.replace(",", "") + ("." + right if 1 <= len(right) <= 2 else right)
    elif "." in raw:
        left, right = raw.rsplit(".", 1)
        if len(right) == 3 and len(left.lstrip("+-")) >= 1:
            raw = left + right
    try:
        return Decimal(raw)
    except InvalidOperation:
        return None


def _case_sections(text: Any) -> dict[int, tuple[str, str]]:
    """Split numbered cases after removing presentation-only Unicode/Markdown noise.

    Provider responses may contain bidi controls, narrow no-break spaces, Markdown
    emphasis, blockquote/list prefixes, or headings that switch between Arabic and
    English. These are presentation differences, not missing case evidence.
    """
    lines = str(text or "").splitlines()
    found: list[tuple[int, int, str]] = []
    heading_re = re.compile(
        r"^(?:الحالة|case|cas|caso)\s*#?\s*(\d+)(?:\s*[-—–−:]\s*(.*?))?$",
        flags=re.IGNORECASE,
    )
    for index, raw_line in enumerate(lines):
        line = unicodedata.normalize("NFKC", str(raw_line or ""))
        # Strip invisible direction/format controls (LRM/RLM, isolates, BOM, etc.).
        line = "".join(char for char in line if unicodedata.category(char) != "Cf")
        line = re.sub(r"^\s{0,3}#{1,6}\s*", "", line)
        line = re.sub(r"^\s{0,3}>\s?", "", line)
        line = re.sub(r"^\s*(?:(?:[-*•])\s*|(?:\d+[.)])\s*)+", "", line)
        # Markdown wrappers can occur around the heading word, not only at edges.
        line = line.replace("**", "").replace("__", "").replace(chr(96), "")
        line = line.strip(" \t*_")
        match = heading_re.match(line)
        if match:
            found.append((int(match.group(1)), index, line))
    sections: dict[int, tuple[str, str]] = {}
    for position, (number, start, heading) in enumerate(found):
        end = found[position + 1][1] if position + 1 < len(found) else len(lines)
        sections[number] = (heading, "\n".join(lines[start + 1:end]).strip())
    return sections

def _clean_answer_line(value: Any) -> str:
    """Remove presentation-only Markdown and list prefixes before parsing evidence."""
    text = unicodedata.normalize("NFKC", str(value or ""))
    text = text.replace(chr(96), "").replace("**", "").replace("__", "")
    text = re.sub(r"^\s*(?:(?:[-*•])\s*|(?:\d+[.)])\s*)+", "", text)
    text = re.sub(r"^\s*#{1,6}\s*", "", text)
    return re.sub(r"\s+", " ", text).strip()


def _numeric_value_after_label(value: str) -> str | None:
    """Read the labeled result, not an operand or a parenthetical explanation."""
    text = str(value or "")
    normalized = _norm(text)
    # A response may show a quotient/estimate and then state the rounded operational
    # answer ("therefore 5 trucks"). Prefer the value after that explicit conclusion.
    conclusion_markers = (
        "por lo tanto", "por tanto", "therefore", "entonces", "finalmente",
        "thus", "hence", "donc", "alors", "إذن", "وبالتالي", "لذلك",
    )
    for marker in conclusion_markers:
        position = normalized.rfind(marker)
        if position >= 0:
            # Slice the normalized string too: Unicode normalization may shift raw offsets.
            conclusion = normalized[position + len(marker):]
            values = re.findall(r"(?<![\w])[-+]?\d[\d.,٬٫]*(?![\w])", conclusion)
            if values:
                return values[-1]

    markers = list(re.finditer(r"(?:≈|≃|→|->|=)", text))
    candidate = text[markers[-1].end():] if markers else text
    # With a visible equation/approximation, the right-hand result is authoritative.
    # Without one, take the first number after the label so a rationale such as
    # "14 (16 - 2)" cannot replace the answer with its last operand.
    values = re.findall(r"(?<![\w])[-+]?\d[\d.,٬٫]*(?![\w])", candidate)
    if not values:
        return None
    return values[-1] if markers else values[0]

def _label_value(section: str, aliases: tuple[str, ...], *, address: bool = False) -> str | None:
    """Extract a value only from its own labeled line (or a standalone label's value line).

    Adjacent rows are not interchangeable: a subnet mask must never be inferred from
    the next row's network address, and a parenthetical derivation must not replace
    the labeled usable-host count.
    """
    lines = str(section or "").splitlines()
    normalized_aliases = tuple(sorted((_norm(alias) for alias in aliases if alias), key=len, reverse=True))
    for index, raw_line in enumerate(lines):
        line = _clean_answer_line(raw_line)
        normalized_line = _norm(line)
        matched_alias = next((alias for alias in normalized_aliases if alias in normalized_line), None)
        if not matched_alias:
            continue

        if address:
            values = re.findall(r"(?<!\d)(?:\d{1,3}\.){3}\d{1,3}(?!\d)", line)
            if values:
                return values[0].translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))

            # Allow a separate value line only when the label is genuinely standalone.
            alias_position = normalized_line.find(matched_alias)
            tail = normalized_line[alias_position + len(matched_alias):]
            if not tail.strip(" :=-—–") and index + 1 < len(lines):
                next_line = _clean_answer_line(lines[index + 1])
                if re.fullmatch(r"(?:\x60)?(?:\d{1,3}\.){3}\d{1,3}(?:\x60)?", next_line):
                    return next_line.strip(chr(96))
            # Do not borrow the adjacent field's IPv4 address. Look for a later,
            # explicit occurrence of this same label instead (e.g. "Masque : ...").
            continue

        alias_position = normalized_line.find(matched_alias)
        tail = normalized_line[alias_position + len(matched_alias):]
        raw_value = _numeric_value_after_label(tail)
        if raw_value is not None:
            return raw_value

        # Some providers place a formula on the line after a standalone label.
        if not tail.strip(" :=-—–") and index + 1 < len(lines):
            next_line = _clean_answer_line(lines[index + 1])
            # A following labeled field is not a continuation of this field.
            if next_line and not re.match(r"^.{1,80}:\s*\S", next_line):
                raw_value = _numeric_value_after_label(_norm(next_line))
                if raw_value is not None:
                    return raw_value
    return None

def _rounded(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _evaluate_labeled_numbers(
    case_number: int,
    heading: str,
    source_id: str,
    source_section: str,
    expected: dict[str, Decimal],
    aliases: dict[str, tuple[str, ...]],
) -> dict:
    matched = 0
    mismatches: list[str] = []
    missing: list[str] = []
    for key, target in expected.items():
        raw = _label_value(source_section, aliases[key])
        observed = _number(raw) if raw is not None else None
        if observed is None:
            missing.append(key)
            continue
        matched += 1
        if abs(_rounded(observed) - _rounded(target)) > Decimal("0.01"):
            mismatches.append(f"{key}: expected {_rounded(target)}; observed {_rounded(observed)}")
    if mismatches:
        status = "INCORRECT"
    elif not missing and matched == len(expected):
        status = "CORRECT"
    elif matched:
        status = "PARTIALLY_CORRECT"
    else:
        status = "UNVERIFIED"
    detail = "; ".join(mismatches) if mismatches else (
        "All recognized required values match the independent calculation."
        if status == "CORRECT"
        else ("Recognized values: " + str(matched) + "/" + str(len(expected)) +
              "; missing: " + ", ".join(missing))
    )
    return {
        "case_number": case_number,
        "case_heading": heading,
        "source_id": source_id,
        "validator": "LOCAL_DECIMAL_ARITHMETIC",
        "accuracy_assessment": status,
        "detail": detail[:700],
    }


def _audit_truck_case(number: int, heading: str, task: str, source_id: str, answer: str) -> dict | None:
    if not any(token in _norm(task) for token in ("طن", "ton", "tonne")):
        return None
    inputs = re.findall(r"(?<![\w])\d+(?:[.,]\d+)?", task)
    if len(inputs) < 2:
        return None
    weight, capacity = _number(inputs[0]), _number(inputs[1])
    if weight is None or capacity is None or capacity <= 0:
        return None
    trucks = (weight / capacity).to_integral_value(rounding="ROUND_CEILING")
    last_load = weight - (trucks - 1) * capacity
    total_capacity = trucks * capacity
    unused = total_capacity - weight
    utilization = weight / total_capacity * Decimal("100")
    expected = {
        "truck_count": trucks,
        "last_truck_load": _rounded(last_load),
        "total_capacity": _rounded(total_capacity),
        "unused_capacity": _rounded(unused),
        "capacity_utilization_percent": _rounded(utilization),
    }
    aliases = {
        "truck_count": ("أقل عدد من الشاحنات", "عدد الشاحنات", "minimum number of trucks", "number of trucks"),
        "last_truck_load": ("حمولة الشاحنة الأخيرة", "حمولة الشاحنة الاخيرة", "last truck load", "final truck load"),
        "total_capacity": ("إجمالي السعة المتاحة", "اجمالي السعه المتاحه", "total available capacity", "total capacity"),
        "unused_capacity": ("السعة غير المستغلة", "السعه غير المستغله", "unused capacity", "unutilized capacity"),
        "capacity_utilization_percent": ("نسبة استغلال السعة", "نسبه استغلال السعه", "capacity utilization", "utilization rate"),
    }
    return _evaluate_labeled_numbers(number, heading, source_id, answer, expected, aliases)


def _audit_ipv4_case(number: int, heading: str, task: str, source_id: str, answer: str) -> dict | None:
    cidrs = re.findall(r"(?<![\w])(?:\d{1,3}\.){3}\d{1,3}/\d{1,2}(?!\w)", task)
    if not cidrs:
        return None
    try:
        network = ipaddress.ip_network(cidrs[0], strict=False)
    except ValueError:
        return None
    first_host = network.network_address + 1 if network.num_addresses > 2 else network.network_address
    last_host = network.broadcast_address - 1 if network.num_addresses > 2 else network.broadcast_address
    expected = {
        "subnet_mask": str(network.netmask),
        "network_address": str(network.network_address),
        "broadcast_address": str(network.broadcast_address),
        "first_usable_host": str(first_host),
        "last_usable_host": str(last_host),
        "total_addresses": str(network.num_addresses),
        "usable_hosts": str(max(0, network.num_addresses - (2 if network.version == 4 else 0))),
    }
    aliases = {
        "subnet_mask": ("masque", "subnet mask", "network mask"),
        "network_address": ("adresse réseau", "adresse reseau", "network address"),
        "broadcast_address": ("adresse de diffusion", "broadcast address", "adresse broadcast"),
        "first_usable_host": ("première adresse hôte", "premiere adresse hote", "first usable host", "first host"),
        "last_usable_host": ("dernière adresse hôte", "derniere adresse hote", "last usable host", "last host"),
        "total_addresses": ("nombre total d'adresses", "nombre total d adresses", "total addresses"),
        "usable_hosts": ("nombre d'adresses hôtes utilisables", "nombre d adresses hotes utilisables", "usable host addresses", "usable hosts"),
    }
    matched = 0
    mismatches: list[str] = []
    missing: list[str] = []
    for key, target in expected.items():
        raw = _label_value(answer, aliases[key], address=key not in {"total_addresses", "usable_hosts"})
        if raw is None:
            missing.append(key)
            continue
        matched += 1
        if key in {"total_addresses", "usable_hosts"}:
            observed = _number(raw)
            correct = observed is not None and observed == Decimal(target)
        else:
            correct = raw == target
        if not correct:
            mismatches.append(f"{key}: expected {target}; observed {raw}")
    status = "INCORRECT" if mismatches else (
        "CORRECT" if not missing and matched == len(expected)
        else "PARTIALLY_CORRECT" if matched else "UNVERIFIED"
    )
    detail = "; ".join(mismatches) if mismatches else (
        "All recognized subnet parameters match Python's ipaddress calculation."
        if status == "CORRECT"
        else ("Recognized values: " + str(matched) + "/" + str(len(expected)) +
              "; missing: " + ", ".join(missing))
    )
    return {
        "case_number": number,
        "case_heading": heading,
        "source_id": source_id,
        "validator": "PYTHON_IPADDRESS",
        "accuracy_assessment": status,
        "detail": detail[:700],
    }


def _audit_interest_case(number: int, heading: str, task: str, source_id: str, answer: str) -> dict | None:
    normalized_task = _norm(str(heading or "") + "\n" + str(task or ""))
    if not any(token in normalized_task for token in ("interes compuesto", "interes simple y compuesto", "compound interest", "simple and compound interest", "interet compose")):
        return None
    inputs = re.findall(r"(?<![\w])\d+(?:[.,]\d+)?", task)
    if len(inputs) < 3:
        return None
    principal, rate_percent, years = (_number(item) for item in inputs[:3])
    if principal is None or rate_percent is None or years is None:
        return None
    rate = rate_percent / Decimal("100")
    compound_amount = _rounded(principal * ((Decimal("1") + rate) ** int(years)))
    compound_interest = _rounded(compound_amount - principal)
    simple_interest = _rounded(principal * rate * years)
    simple_amount = _rounded(principal + simple_interest)
    difference = _rounded(compound_interest - simple_interest)
    expected = {
        "compound_final_amount": compound_amount,
        "compound_interest_total": compound_interest,
        "simple_interest_total": simple_interest,
        "simple_final_amount": simple_amount,
        "interest_difference": difference,
    }
    aliases = {
        "compound_final_amount": ("monto final compuesto", "monto final con interes compuesto", "compound final amount", "final amount with compound interest"),
        "compound_interest_total": ("interes compuesto total", "interes compuesto acumulado", "total compound interest", "compound interest total"),
        "simple_interest_total": ("interes simple total", "total simple interest", "simple interest total"),
        "simple_final_amount": ("monto final simple", "monto con interes simple", "simple final amount", "final amount with simple interest"),
        "interest_difference": ("diferencia", "difference", "difference between compound and simple interest"),
    }
    return _evaluate_labeled_numbers(number, heading, source_id, answer, expected, aliases)


def _audit_python_copy_case(number: int, heading: str, task: str, source_id: str, answer: str) -> dict | None:
    normalized_task = _norm(task)
    required_operations = (
        "copy.copy(original)",
        "copy.deepcopy(original)",
        'shallow["items"].append(3)',
        'shallow["meta"]["active"] = false',
    )
    if not all(_norm(item) in normalized_task for item in required_operations):
        return None

    # Real provider answers commonly number each requested value and wrap variable
    # names or expressions in Markdown inline-code markers. Normalize presentation
    # before checking the six semantic facts.
    lines = [_norm(_clean_answer_line(line)) for line in str(answer or "").splitlines()]
    checks: dict[str, bool] = {}
    contradictions: list[str] = []

    def labeled_line(prefix: str) -> str:
        return next((line for line in lines if line.startswith(prefix + ":")), "")

    for label in ("original", "shallow"):
        line = labeled_line(label)
        correct = (
            bool(line)
            and "[1, 2, 3]" in line
            and re.search(r"active\s*['\"]?\s*:\s*false", line) is not None
        )
        checks[label + "_final_state"] = correct
        if line and not correct:
            contradictions.append(label + "_final_state")

    deep_line = labeled_line("deep")
    deep_correct = (
        bool(deep_line)
        and "[1, 2]" in deep_line
        and "[1, 2, 3]" not in deep_line
        and re.search(r"active\s*['\"]?\s*:\s*true", deep_line) is not None
    )
    checks["deep_final_state"] = deep_correct
    if deep_line and not deep_correct:
        contradictions.append("deep_final_state")

    identity_patterns = {
        "shallow_is_original": (
            r"\bshallow\s+is\s+original\s*:\s*false",
            r"\bshallow\s+is\s+original\s*:\s*true",
        ),
        "shallow_items_shared": (
            r"\bshallow\s*\[\s*['\"]items['\"]\s*\]\s+is\s+original\s*\[\s*['\"]items['\"]\s*\]\s*:\s*true",
            r"\bshallow\s*\[\s*['\"]items['\"]\s*\]\s+is\s+original\s*\[\s*['\"]items['\"]\s*\]\s*:\s*false",
        ),
        "deep_items_not_shared": (
            r"\bdeep\s*\[\s*['\"]items['\"]\s*\]\s+is\s+original\s*\[\s*['\"]items['\"]\s*\]\s*:\s*false",
            r"\bdeep\s*\[\s*['\"]items['\"]\s*\]\s+is\s+original\s*\[\s*['\"]items['\"]\s*\]\s*:\s*true",
        ),
    }
    answer_text = " ".join(lines)
    for key, (correct_pattern, wrong_pattern) in identity_patterns.items():
        correct = re.search(correct_pattern, answer_text) is not None
        wrong = re.search(wrong_pattern, answer_text) is not None
        checks[key] = correct
        if wrong:
            contradictions.append(key)

    matched = sum(checks.values())
    if contradictions:
        status = "INCORRECT"
    elif matched == len(checks):
        status = "CORRECT"
    elif matched:
        status = "PARTIALLY_CORRECT"
    else:
        status = "UNVERIFIED"
    detail = (
        "Contradictory Python copy semantics: " + ", ".join(contradictions)
        if contradictions
        else f"Recognized semantic checks passed: {matched}/{len(checks)}."
    )
    return {
        "case_number": number,
        "case_heading": heading,
        "source_id": source_id,
        "validator": "PYTHON_COPY_SEMANTICS",
        "accuracy_assessment": status,
        "detail": detail[:700],
    }

def audit_task_sources(
    user_prompt: Any,
    source_manifest: Any,
    source_texts: Any,
) -> list[dict]:
    """Audit recognized numbered cases independently for each exact source slot."""
    task_sections = _case_sections(user_prompt)
    manifest = source_manifest if isinstance(source_manifest, list) else []
    texts = source_texts if isinstance(source_texts, dict) else {}
    results: list[dict] = []
    for number, (heading, task) in task_sections.items():
        for item in manifest:
            if not isinstance(item, dict):
                continue
            source_id = str(item.get("source_id") or "")
            source_sections = _case_sections(texts.get(source_id, ""))
            source_match = source_sections.get(number)
            if not source_match:
                results.append({
                    "case_number": number,
                    "case_heading": heading,
                    "source_id": source_id,
                    "coverage": "UNCLEAR",
                    "validator": "CASE_SECTION_NOT_FOUND",
                    "accuracy_assessment": "UNVERIFIED",
                    "detail": "The exact numbered case section was not found in this source.",
                })
                continue
            _, answer = source_match
            coverage = "ADDRESSED" if str(answer or "").strip() else "UNCLEAR"
            result = (
                _audit_truck_case(number, heading, task, source_id, answer)
                or _audit_python_copy_case(number, heading, task, source_id, answer)
                or _audit_ipv4_case(number, heading, task, source_id, answer)
                or _audit_interest_case(number, heading, task, source_id, answer)
            )
            if result is None:
                result = {
                    "case_number": number,
                    "case_heading": heading,
                    "source_id": source_id,
                    "validator": "NO_SUPPORTED_DETERMINISTIC_RULE",
                    "accuracy_assessment": "UNVERIFIED",
                    "detail": "No deterministic validator is registered for this task type.",
                }
            result["coverage"] = coverage
            results.append(result)
    return results
