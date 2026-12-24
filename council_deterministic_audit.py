from __future__ import annotations

"""Deterministic, narrowly scoped checks for recognized calculation tasks.

This module never calls a model or network service. It only reports CORRECT /
PARTIALLY_CORRECT / INCORRECT when a prompt and source response contain enough
structured evidence for one of the explicitly supported task families. Unknown
or ambiguous tasks remain UNVERIFIED.
"""

from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_HALF_UP
import ast
import ipaddress
import json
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
    # Support bare numbered title lines such as "1. Logistics — Arabic" without
    # treating ordinary numbered answer bullets as a new case.
    numbered_title_re = re.compile(r"^\s*(\d+)[.)]\s+(.{2,140}?[—–]\s*\S.*?)\s*$")
    for index, raw_line in enumerate(lines):
        line = unicodedata.normalize("NFKC", str(raw_line or ""))
        # Strip invisible direction/format controls (LRM/RLM, isolates, BOM, etc.).
        line = "".join(char for char in line if unicodedata.category(char) != "Cf")
        line = re.sub(r"^\s{0,3}#{1,6}\s*", "", line)
        line = re.sub(r"^\s{0,3}>\s?", "", line)
        # Markdown wrappers can occur around the heading word, not only at edges.
        line = line.replace("**", "").replace("__", "").replace(chr(96), "")
        line = line.strip(" \t*_")
        numbered_candidate = line
        line = re.sub(r"^\s*(?:(?:[-*•])\s*|(?:\d+[.)]\s*)+)+", "", line)
        match = heading_re.match(line)
        if match:
            found.append((int(match.group(1)), index, line))
        else:
            numbered_match = numbered_title_re.match(numbered_candidate)
            if numbered_match:
                found.append((int(numbered_match.group(1)), index, numbered_match.group(2).strip()))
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

def _label_value(
    section: str,
    aliases: tuple[str, ...],
    *,
    address: bool = False,
    stop_aliases: tuple[str, ...] = (),
) -> str | None:
    """Extract one field's value without consuming the next field on a shared line.

    Search from the end because many model answers repeat a rationale before a
    compact final-results table. When several labels share one row, the current
    field is bounded by the next recognized label from another field.
    """
    lines = str(section or "").splitlines()
    normalized_aliases = tuple(
        sorted((_norm(alias) for alias in aliases if alias), key=len, reverse=True)
    )
    normalized_stops = tuple(
        sorted(
            {_norm(alias) for alias in stop_aliases if alias and _norm(alias) not in normalized_aliases},
            key=len,
            reverse=True,
        )
    )
    for index in range(len(lines) - 1, -1, -1):
        line = _clean_answer_line(lines[index])
        normalized_line = _norm(line)
        matches: list[tuple[int, int, str]] = []
        for alias in normalized_aliases:
            offset = 0
            while True:
                position = normalized_line.find(alias, offset)
                if position < 0:
                    break
                matches.append((position, position + len(alias), alias))
                offset = position + 1
        if not matches:
            continue

        # Prefer the last explicit occurrence on this line.
        _start, end, _matched_alias = max(matches, key=lambda item: (item[0], len(item[2])))
        tail = normalized_line[end:]
        stop_positions = [
            position
            for alias in normalized_stops
            if (position := tail.find(alias)) >= 0
        ]
        has_following_field = bool(stop_positions)
        if stop_positions:
            tail = tail[:min(stop_positions)]

        if address:
            values = re.findall(r"(?<!\d)(?:\d{1,3}\.){3}\d{1,3}(?!\d)", tail)
            if values:
                return values[-1].translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
            if not tail.strip(" :=-—–") and not has_following_field and index + 1 < len(lines):
                next_line = _clean_answer_line(lines[index + 1])
                if re.fullmatch(r"(?:`)?(?:\d{1,3}\.){3}\d{1,3}(?:`)?", next_line):
                    return next_line.strip(chr(96))
            continue

        raw_value = _numeric_value_after_label(tail)
        if raw_value is not None:
            return raw_value

        # A label with no same-line value may be followed by one value line.
        # Never borrow the next field when multiple labels occupy the same row.
        if not tail.strip(" :=-—–") and not has_following_field and index + 1 < len(lines):
            next_line = _clean_answer_line(lines[index + 1])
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
    every_alias = tuple(alias for group in aliases.values() for alias in group)
    for key, target in expected.items():
        own_aliases = {_norm(alias) for alias in aliases[key]}
        stop_aliases = tuple(
            alias for alias in every_alias if _norm(alias) not in own_aliases
        )
        raw = _label_value(
            source_section,
            aliases[key],
            stop_aliases=stop_aliases,
        )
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


def _audit_fleet_logistics_case(
    number: int, heading: str, task: str, source_id: str, answer: str
) -> dict | None:
    """Validate a fleet table's per-truck overload, total cost and average load."""
    normalized_task = _norm(str(heading or "") + "\n" + str(task or ""))
    if not any(token in normalized_task for token in ("logistic", "لوجستي")):
        return None
    if not (
        ("capacity" in normalized_task and "load" in normalized_task)
        or ("السعه" in normalized_task and "الحموله" in normalized_task)
    ):
        return None

    fleet_rows: dict[int, tuple[Decimal, Decimal, Decimal]] = {}
    for raw_line in str(task or "").splitlines():
        line = str(raw_line or "").strip()
        if not line:
            continue
        if "|" in line:
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            values = [_number(cell) for cell in cells]
        elif "\t" in line:
            values = [_number(cell) for cell in line.split("\t")]
        else:
            tokens = re.findall(
                r"(?<![\w])[-+]?\d+(?:[,.٬٫]\d{3})*(?:[,.٬٫]\d{1,2})?(?![\w])",
                line,
            )
            values = [_number(token) for token in tokens]
        values = [value for value in values if value is not None]
        if len(values) < 4:
            continue
        truck_value, capacity, load, cost = values[:4]
        if truck_value != truck_value.to_integral_value():
            continue
        truck_id = int(truck_value)
        if not 1 <= truck_id <= 25 or capacity <= 0 or load < 0 or cost < 0:
            continue
        fleet_rows[truck_id] = (capacity, load, cost)
    if len(fleet_rows) < 2:
        return None

    total_cost = sum((row[2] for row in fleet_rows.values()), Decimal("0"))
    total_load = sum((row[1] for row in fleet_rows.values()), Decimal("0"))
    average_load = total_load / Decimal(len(fleet_rows))
    budget_match = re.search(
        r"(?:حد(?:\s+الميزانيه)?|ميزانيه|budget(?:\s+(?:limit|cap))?|presupuesto)\s*[:=]?\s*([0-9٠-٩][0-9٠-٩,٬٫.]*)",
        str(task or ""),
        flags=re.IGNORECASE,
    )
    budget = _number(budget_match.group(1)) if budget_match else None
    expected = {
        "total_cost": _rounded(total_cost),
        "average_load": _rounded(average_load),
    }
    aliases = {
        "total_cost": (
            "total cost", "current total cost", "إجمالي التكلفة",
            "إجمالي الكلفة", "مجموع التكلفة", "المجموع الكلي للتكلفة",
        ),
        "average_load": (
            "average load", "average truck load", "متوسط الحمولة",
            "متوسط أحمال الشاحنات", "promedio de carga",
        ),
    }
    if budget is not None:
        expected["budget_remaining"] = _rounded(budget - total_cost)
        aliases["budget_remaining"] = (
            "remaining allowance", "remaining budget", "budget headroom",
            "remaining balance", "المتبقي من الميزانية", "المتبقي من الحد",
            "المبلغ المتبقي", "الفارق المتبقي",
        )
    aggregate = _evaluate_labeled_numbers(
        number, heading, source_id, answer, expected, aliases
    )

    def _reported_overload(truck_id: int) -> Decimal | None:
        aliases_for_truck = (
            f"overload for truck #{truck_id}", f"overload for truck {truck_id}",
            f"truck #{truck_id} overload", f"truck {truck_id} overload",
            f"truck #{truck_id} is overloaded", f"truck {truck_id} is overloaded",
            f"تجاوز سعه الشاحنه رقم {truck_id}", f"تجاوز سعه الشاحنه {truck_id}",
            f"تجاوز الشاحنه {truck_id}", f"الحموله الزائده للشاحنه {truck_id}",
        )
        digit_map = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
        answer_lines = str(answer or "").splitlines()
        for index, raw in enumerate(answer_lines):
            block = str(raw or "")
            if index + 1 < len(answer_lines) and answer_lines[index + 1].strip():
                block += " " + answer_lines[index + 1]
            normalized = _norm(block).translate(digit_map)
            matched = [
                (_norm(alias).translate(digit_map), normalized.find(_norm(alias).translate(digit_map)))
                for alias in aliases_for_truck
                if normalized.find(_norm(alias).translate(digit_map)) >= 0
            ]
            if not matched:
                continue
            alias, position = max(matched, key=lambda item: (item[1], len(item[0])))
            tail = normalized[position + len(alias):]
            direct = re.match(r"\s*[:=]\s*([-+]?\d[\d,٬٫.]*)", tail)
            if direct:
                return _number(direct.group(1))
            # Handle prose such as "The overload is 1,000-9,200 = 800".
            equation = re.search(r"=\s*([-+]?\d[\d,٬٫.]*)", tail)
            if equation:
                return _number(equation.group(1))
            labeled = re.search(
                r"(?:overload(?:ed)?|exceed(?:ed)?|by|مقدار|تجاوز|الحموله الزائده)\s*(?:is|by|:|=)?\s*([-+]?\d[\d,٬٫.]*)",
                tail,
                flags=re.IGNORECASE,
            )
            if labeled:
                return _number(labeled.group(1))
        return None

    mismatches: list[str] = []
    missing: list[str] = []
    for truck_id, (capacity, load, _cost) in sorted(fleet_rows.items()):
        expected_overload = max(load - capacity, Decimal("0"))
        observed = _reported_overload(truck_id)
        if observed is None:
            if expected_overload > 0:
                missing.append(f"truck_{truck_id}_overload")
            continue
        observed_overload = max(observed, Decimal("0"))
        if _rounded(observed_overload) != _rounded(expected_overload):
            mismatches.append(
                f"truck_{truck_id}_overload: expected {_rounded(expected_overload)}; "
                f"observed {_rounded(observed_overload)}"
            )

    aggregate_status = aggregate["accuracy_assessment"]
    if mismatches or aggregate_status == "INCORRECT":
        status = "INCORRECT"
    elif aggregate_status == "CORRECT" and not missing:
        status = "CORRECT"
    elif aggregate_status in {"CORRECT", "PARTIALLY_CORRECT"} or missing:
        status = "PARTIALLY_CORRECT"
    else:
        status = "UNVERIFIED"
    details = list(mismatches)
    if aggregate_status != "UNVERIFIED":
        details.append(aggregate["detail"])
    if missing:
        details.append("Missing explicit overload values for: " + ", ".join(missing))
    if not details:
        details.append("Fleet rows parsed, but no labeled result values were recognized.")
    return {
        "case_number": number,
        "case_heading": heading,
        "source_id": source_id,
        "validator": "FLEET_LOGISTICS_ARITHMETIC",
        "accuracy_assessment": status,
        "detail": "; ".join(details)[:700],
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
    all_expected = {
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
        "usable_hosts": (
            "nombre d'adresses hôtes utilisables", "nombre d adresses hotes utilisables",
            "nombre d'hôtes utilisables", "nombre d hotes utilisables",
            "number of usable hosts", "usable host addresses", "usable hosts",
        ),
    }
    normalized_task = _norm(task)
    explicitly_requested: set[str] = set()
    if any(token in normalized_task for token in ("masque", "subnet mask", "network mask")):
        explicitly_requested.add("subnet_mask")
    if any(token in normalized_task for token in ("adresse reseau", "network address")):
        explicitly_requested.add("network_address")
    if any(token in normalized_task for token in ("adresse de diffusion", "broadcast address", "adresse broadcast")):
        explicitly_requested.add("broadcast_address")
    if any(token in normalized_task for token in ("premiere adresse hote", "first usable host", "first host")):
        explicitly_requested.add("first_usable_host")
    if any(token in normalized_task for token in ("derniere adresse hote", "last usable host", "last host")):
        explicitly_requested.add("last_usable_host")
    if ("premiere" in normalized_task and "derniere" in normalized_task
            and "adresse hote" in normalized_task):
        explicitly_requested.update(("first_usable_host", "last_usable_host"))
    if any(token in normalized_task for token in (
        "nombre total d adresses", "nombre total d'adresses", "total addresses",
        "nombres d adresses",
    )):
        explicitly_requested.add("total_addresses")
    if any(token in normalized_task for token in (
        "nombre d hotes utilisables", "nombre d'hotes utilisables",
        "nombre d adresses hotes utilisables", "number of usable hosts",
        "usable host addresses", "usable hosts",
    )):
        explicitly_requested.add("usable_hosts")
    if not explicitly_requested:
        # Retain complete-parameter checking for legacy prompts that only name
        # a CIDR and do not declare a narrower set of requested outputs.
        explicitly_requested = set(all_expected)
    expected = {
        key: value for key, value in all_expected.items()
        if key in explicitly_requested
    }
    aliases = {key: value for key, value in aliases.items() if key in expected}

    matched = 0
    mismatches: list[str] = []
    missing: list[str] = []
    every_alias = tuple(alias for group in aliases.values() for alias in group)
    for key, target in expected.items():
        own_aliases = {_norm(alias) for alias in aliases[key]}
        stop_aliases = tuple(
            alias for alias in every_alias if _norm(alias) not in own_aliases
        )
        raw = _label_value(
            answer,
            aliases[key],
            address=key not in {"total_addresses", "usable_hosts"},
            stop_aliases=stop_aliases,
        )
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
    compact_task = re.sub(r"\s+", "", normalized_task).replace("'", '"')
    original_numbers_variant = all(
        marker in compact_task
        for marker in (
            "copy.copy(original)",
            "copy.deepcopy(original)",
            'original["numbers"].append(4)',
            'original["nested"]["b"].append(40)',
        )
    )
    original_items_variant = all(
        _norm(item) in normalized_task
        for item in (
            "copy.copy(original)",
            "copy.deepcopy(original)",
            'shallow["items"].append(3)',
            'shallow["meta"]["active"] = false',
        )
    )
    if not (original_numbers_variant or original_items_variant):
        return None

    raw_lines = str(answer or "").splitlines()
    lines = [_norm(_clean_answer_line(line)) for line in raw_lines]
    checks: dict[str, bool] = {}
    contradictions: list[str] = []
    expected_states = (
        {
            "original": {"numbers": [1, 2, 3, 4], "nested": {"a": 10, "b": [20, 30, 40]}},
            "shallow": {"numbers": [1, 2, 3, 4], "nested": {"a": 10, "b": [20, 30, 40]}},
            "deep": {"numbers": [1, 2, 3], "nested": {"a": 10, "b": [20, 30]}},
        }
        if original_numbers_variant else
        {
            "original": {"items": [1, 2, 3], "meta": {"active": False}},
            "shallow": {"items": [1, 2, 3], "meta": {"active": False}},
            "deep": {"items": [1, 2], "meta": {"active": True}},
        }
    )

    def _literal_after(line_index: int) -> dict | None:
        # Provider table rows may put a Python repr or JSON object after an Arabic
        # question label. Extract one balanced object and parse it without eval().
        candidate = chr(10).join(raw_lines[line_index:line_index + 8])
        start = candidate.find("{")
        if start < 0:
            return None
        depth = 0
        quote = ""
        escaped = False
        end = -1
        for position in range(start, len(candidate)):
            char = candidate[position]
            if quote:
                if escaped:
                    escaped = False
                elif char == chr(92):
                    escaped = True
                elif char == quote:
                    quote = ""
                continue
            if char in {"'", '"'}:
                quote = char
            elif char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    end = position + 1
                    break
        if end < 0:
            return None
        literal = candidate[start:end]
        for parser in (ast.literal_eval, json.loads):
            try:
                parsed = parser(literal)
            except (ValueError, SyntaxError, TypeError, json.JSONDecodeError):
                continue
            if isinstance(parsed, dict):
                return parsed
        return None

    def _state_after(label: str) -> tuple[bool, dict | None]:
        arabic_marker = _norm("الحالة النهائية للكائن")
        for index in range(len(raw_lines) - 1, -1, -1):
            normalized = lines[index]
            english_label = normalized.startswith(label + ":")
            marker_position = normalized.rfind(arabic_marker)
            arabic_label = False
            if marker_position >= 0:
                after_marker = normalized[marker_position + len(arabic_marker):].lstrip(" :：-.")
                arabic_label = (
                    after_marker == label
                    or after_marker.startswith(label + " ")
                    or after_marker.startswith(label + ".")
                    or after_marker.startswith(label + ":")
                )
            if english_label or arabic_label:
                return True, _literal_after(index)
        return False, None

    for label, expected in expected_states.items():
        found, observed = _state_after(label)
        correct = found and observed == expected
        checks[label + "_final_state"] = correct
        if found and observed is not None and not correct:
            contradictions.append(label + "_final_state")

    def _trailing_boolean(line: str) -> bool | None:
        match = re.search(
            r"(true|false|yes|no|نعم|لا|صحيح|خطا)\s*[.!؟?]*$",
            line,
            flags=re.IGNORECASE,
        )
        if not match:
            return None
        token = _norm(match.group(1))
        if token in {"true", "yes", "نعم", "صحيح"}:
            return True
        if token in {"false", "no", "لا", "خطا"}:
            return False
        return None

    identity_values: dict[str, bool] = {}
    for line in lines:
        if not line or "shallow" not in line and "deep" not in line:
            continue
        shallow_original = (
            "shallow" in line and "original" in line
            and ("نفس" in line or re.search(r"\bshallow\s+is\s+original\b", line))
            and not any(key in line for key in ("items", "numbers", "nested"))
        )
        shallow_items = (
            "shallow" in line and "original" in line and "items" in line
            and ("نفس" in line or re.search(r"\bshallow\s*\[", line))
        )
        deep_items = (
            "deep" in line and "original" in line and "items" in line
            and ("نفس" in line or re.search(r"\bdeep\s*\[", line))
        )
        shallow_numbers = (
            "shallow" in line and "original" in line and "numbers" in line
            and ("نفس" in line or re.search(r"\bshallow\s*\[", line))
        )
        deep_numbers = (
            "deep" in line and "original" in line and "numbers" in line
            and ("نفس" in line or re.search(r"\bdeep\s*\[", line))
        )
        shallow_nested_b = (
            "shallow" in line and "original" in line and "nested" in line and "b" in line
            and ("نفس" in line or re.search(r"\bshallow\s*\[", line))
        )
        deep_nested_b = (
            "deep" in line and "original" in line and "nested" in line and "b" in line
            and ("نفس" in line or re.search(r"\bdeep\s*\[", line))
        )
        relation_key = (
            "shallow_is_original" if shallow_original else
            "shallow_items_shared" if shallow_items else
            "deep_items_not_shared" if deep_items else
            "shallow_numbers_shared" if shallow_numbers else
            "deep_numbers_not_shared" if deep_numbers else
            "shallow_nested_b_shared" if shallow_nested_b else
            "deep_nested_b_not_shared" if deep_nested_b else
            ""
        )
        if relation_key:
            value = _trailing_boolean(line)
            if value is not None:
                identity_values[relation_key] = value

    expected_identity = (
        {
            "shallow_is_original": False,
            "shallow_numbers_shared": True,
            "shallow_nested_b_shared": True,
            "deep_numbers_not_shared": False,
            "deep_nested_b_not_shared": False,
        }
        if original_numbers_variant else
        {
            "shallow_is_original": False,
            "shallow_items_shared": True,
            "deep_items_not_shared": False,
        }
    )
    for key, expected in expected_identity.items():
        observed = identity_values.get(key)
        checks[key] = observed is expected
        if observed is not None and observed is not expected:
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
                _audit_fleet_logistics_case(number, heading, task, source_id, answer)
                or _audit_truck_case(number, heading, task, source_id, answer)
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

def audit_domain_claims(
    user_prompt: Any,
    source_manifest: Any,
    source_texts: Any,
) -> list[dict]:
    """Check narrow nickel/Watt-bath claims against the cited Nickel Institute table.

    This rule deliberately applies only when the task is about nickel plating and
    the participant itself discusses a conventional Watts bath. It does not infer
    the user's actual bath composition or validate a plant operating setpoint.
    """
    task = unicodedata.normalize("NFKC", str(user_prompt or "")).casefold()
    if not any(token in task for token in ("nickel", "نيكل", "النيكل")):
        return []
    if not any(token in task for token in ("plating", "electroplating", "طلاء", "ترسيب كهربائي")):
        return []
    manifest = source_manifest if isinstance(source_manifest, list) else []
    texts = source_texts if isinstance(source_texts, dict) else {}
    authority_url = (
        "https://nickelinstitute.org/media/lxxh1zwr/"
        "2023-nickelplatinghandbooka5_printablepdf.pdf"
    )
    authority_excerpt = (
        "Nickel Institute, Nickel Plating Handbook (2023), Table 2: "
        "nickel sulfate hexahydrate (NiSO4·6H2O) 240–300 g/L; "
        "nickel chloride hexahydrate (NiCl2·6H2O) 30–90 g/L; "
        "boric acid 30–45 g/L."
    )
    findings: list[dict] = []
    for item in manifest:
        if not isinstance(item, dict):
            continue
        source_id = str(item.get("source_id") or "").strip()
        text = unicodedata.normalize("NFKC", str(texts.get(source_id) or "")).casefold()
        if not source_id or not text:
            continue
        has_watts_context = any(term in text for term in ("watts bath", "watts", "حمام واتس"))
        if not has_watts_context:
            continue
        normalized = text.replace("–", "-").replace("—", "-").replace("−", "-")
        errors: list[tuple[str, str]] = []

        for match in re.finditer(
            r"(?<!\d)240\s*-\s*300\s*(?:g\s*/\s*l|g/l|grams?\s+per\s+lit(?:er|re))",
            normalized,
            flags=re.IGNORECASE,
        ):
            segment = normalized[max(0, match.start() - 180):match.end() + 180]
            assigns_to_ions = bool(re.search(
                r"(?:ni\s*(?:\^?\s*2\s*\+|²\s*\+)|ni\+\+|nickel\s+ions?|ionic\s+nickel|free\s+ni)",
                segment,
                flags=re.IGNORECASE,
            ))
            identifies_sulfate_salt = bool(re.search(
                r"(?:ni\s*so\s*4|nickel\s+sulph?ate|sulph?ate\s+hexahydrate)",
                segment,
                flags=re.IGNORECASE,
            ))
            if assigns_to_ions and not identifies_sulfate_salt:
                errors.append((
                    "WATTS_NICKEL_SULFATE_SALT_MISLABELED_AS_NI2",
                    "The 240–300 g/L Watts-bath range is the mass concentration of "
                    "NiSO4·6H2O salt, not free Ni2+ ion concentration.",
                ))
                break

        chloride_limit = re.compile(
            r"(?:chloride(?:\s+ions?)?|cl\s*[-−])[^.\n]{0,100}"
            r"(?:<=|≤|less\s+than|below|under|لا\s+يتجاوز|أقل\s+من)"
            r"\s*30\s*(?:mg\s*/\s*l|mg/l|ppm)",
            flags=re.IGNORECASE,
        )
        reverse_chloride_limit = re.compile(
            r"(?:<=|≤|less\s+than|below|under)\s*30\s*(?:mg\s*/\s*l|mg/l|ppm)"
            r"[^.\n]{0,100}(?:chloride|cl\s*[-−])",
            flags=re.IGNORECASE,
        )
        if chloride_limit.search(normalized) or reverse_chloride_limit.search(normalized):
            errors.append((
                "WATTS_CHLORIDE_SALT_UNIT_MISMATCH",
                "The cited conventional Watts formulation specifies nickel chloride "
                "hexahydrate at 30–90 g/L; a generic ≤30 mg/L chloride limit is not "
                "a valid substitute for the bath-specific salt formulation.",
            ))

        for code, detail in errors:
            findings.append({
                "case_number": None,
                "case_heading": "Nickel electroplating / conventional Watts bath",
                "source_id": source_id,
                "validator": "NICKEL_INSTITUTE_2023_WATTS_TABLE2",
                "accuracy_assessment": "INCORRECT",
                "code": code,
                "detail": detail,
                "authority_source_id": "authority:nickel-institute-2023-handbook",
                "authority_url": authority_url,
                "authority_excerpt": authority_excerpt,
                "applicability": "CONVENTIONAL_WATTS_REFERENCE_ONLY_NOT_USER_BATH_VALIDATION",
            })
    return findings
