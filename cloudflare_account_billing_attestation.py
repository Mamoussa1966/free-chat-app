from __future__ import annotations

"""Privacy-preserving projections of Cloudflare Worker and billing read APIs.

Only allowlisted aggregate metadata is returned. Invoice identifiers, hosted
invoice URLs, billing addresses, names, emails, payment instruments, raw
subscription objects, and exact credit balances are never exported.
"""

from decimal import Decimal, InvalidOperation
import math
from typing import Any


def _result(payload: Any) -> dict[str, Any] | None:
    if not isinstance(payload, dict) or payload.get("success") is not True:
        return None
    result = payload.get("result")
    return result if isinstance(result, dict) else None


def _short_string(value: Any, maximum: int = 64) -> str:
    if isinstance(value, str) and 0 < len(value) <= maximum:
        return value
    return "not_returned"


def _bool_or_missing(source: dict[str, Any], key: str) -> bool | str:
    value = source.get(key)
    return value if isinstance(value, bool) else "not_returned"


def _finite_number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    try:
        number = float(value)
    except (OverflowError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _nonzero_decimal(value: Any) -> bool | str:
    if isinstance(value, bool) or value is None:
        return "not_returned"
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError):
        return "not_returned"
    if not amount.is_finite():
        return "not_returned"
    return amount != 0


def _date_present(value: Any) -> bool | str:
    if value is None:
        return "not_returned"
    if isinstance(value, str):
        return bool(value)
    return "unexpected_type"


def summarize_worker_usage_settings(payload: Any) -> dict[str, Any]:
    """Read the Worker execution usage_model without exporting raw settings."""
    result = _result(payload)
    if result is None:
        return {"status": "UNVERIFIED_SETTINGS_RESPONSE", "usage_model": "not_returned"}
    usage_model = result.get("usage_model")
    if isinstance(usage_model, str) and usage_model in {"standard", "bundled", "unbound"}:
        return {
            "status": "PASS",
            "usage_model": usage_model,
            "is_account_plan": False,
            "interpretation": "Worker execution usage model only; it does not establish the account's Workers Free or Paid plan.",
        }
    status = "UNVERIFIED_USAGE_MODEL_NOT_RETURNED" if usage_model is None else "UNVERIFIED_USAGE_MODEL_INVALID"
    return {"status": status, "usage_model": "not_returned", "is_account_plan": False}


def summarize_billing_profile(payload: Any) -> dict[str, Any]:
    """Retain only safe billing-profile status; omit personal/payment fields."""
    result = _result(payload)
    if result is None:
        return {"status": "UNVERIFIED_BILLING_PROFILE_RESPONSE"}

    account_type = _short_string(result.get("account_type"), 32)
    profile_state = _short_string(result.get("state"), 32)
    core_fields_complete = account_type != "not_returned" and profile_state != "not_returned"
    any_field_observed = any(
        result.get(key) is not None
        for key in ("account_type", "state", "is_partner", "next_bill_date", "balance")
    )
    if not any_field_observed:
        status = "UNVERIFIED_BILLING_PROFILE_FIELDS_NOT_RETURNED"
    elif not core_fields_complete:
        status = "PARTIAL_UNVERIFIED_BILLING_PROFILE_FIELDS"
    else:
        status = "PASS"

    return {
        "status": status,
        "account_type": account_type,
        "profile_state": profile_state,
        "is_partner": _bool_or_missing(result, "is_partner"),
        "next_bill_date_present": _date_present(result.get("next_bill_date")),
        "nonzero_balance_reported": _nonzero_decimal(result.get("balance")),
        "primary_email_exported": False,
        "payment_details_exported": False,
        "address_exported": False,
    }


def summarize_billing_credits(payload: Any) -> dict[str, Any]:
    """Report credit eligibility/consumption without exposing exact credit value."""
    result = _result(payload)
    if result is None:
        return {"status": "UNVERIFIED_BILLING_CREDITS_RESPONSE"}

    has_record = result.get("has_record")
    eligible = _bool_or_missing(result, "eligible")
    percent = _finite_number(result.get("percent_consumed"))
    days = result.get("days_remaining")
    currency = result.get("currency")

    if not any(result.get(key) is not None for key in (
        "has_record", "eligible", "percent_consumed", "days_remaining", "currency"
    )):
        status = "UNVERIFIED_BILLING_CREDITS_FIELDS_NOT_RETURNED"
    elif not isinstance(has_record, bool):
        status = "PARTIAL_UNVERIFIED_BILLING_CREDITS_FIELDS"
    elif has_record is False:
        # An explicitly returned false value establishes that no credit record
        # exists; it does not establish the account plan or absence of charges.
        status = "PASS"
    else:
        complete = (
            eligible != "not_returned"
            and percent is not None and 0 <= percent <= 100
            and isinstance(days, int) and not isinstance(days, bool) and days >= 0
            and isinstance(currency, str) and len(currency) == 3
        )
        status = "PASS" if complete else "PARTIAL_UNVERIFIED_BILLING_CREDITS_FIELDS"

    return {
        "status": status,
        "has_record": has_record if isinstance(has_record, bool) else "not_returned",
        "eligible": eligible,
        "percent_consumed": percent if percent is not None and 0 <= percent <= 100 else "not_returned",
        "days_remaining": days if isinstance(days, int) and not isinstance(days, bool) and days >= 0 else "not_returned",
        "currency": currency if isinstance(currency, str) and len(currency) == 3 else "not_returned",
        "exact_credit_balance_exported": False,
        "original_credit_amount_exported": False,
    }


def summarize_unpaid_invoices(payload: Any) -> dict[str, Any]:
    """Summarize unpaid invoices without emitting identifiers, URLs, or descriptions."""
    result = _result(payload)
    invoices = result.get("invoices") if result is not None else None
    if not isinstance(invoices, list):
        return {"status": "UNVERIFIED_UNPAID_INVOICES_RESPONSE"}
    valid = [item for item in invoices if isinstance(item, dict)]
    invalid_count = len(invoices) - len(valid)
    currencies = sorted({
        item.get("currency")
        for item in valid
        if isinstance(item.get("currency"), str) and len(item.get("currency")) == 3
    })
    statuses = sorted({
        item.get("status")
        for item in valid
        if isinstance(item.get("status"), str) and len(item.get("status")) <= 32
    })
    nonzero_due_values = [_nonzero_decimal(item.get("amount_to_pay")) for item in valid]
    nonzero_amount_due = any(value is True for value in nonzero_due_values)
    amount_due_known = all(value != "not_returned" for value in nonzero_due_values)
    status = (
        "UNVERIFIED_INVALID_INVOICE_RECORDS" if invalid_count
        else "PASS" if amount_due_known
        else "PARTIAL_UNVERIFIED_INVOICE_AMOUNT_FIELDS"
    )
    return {
        "status": status,
        "unpaid_invoice_count": len(valid),
        "invalid_record_count": invalid_count,
        "any_nonzero_amount_due": nonzero_amount_due if amount_due_known else "not_returned",
        "statuses": statuses,
        "currencies": currencies,
        "invoice_ids_exported": False,
        "hosted_invoice_urls_exported": False,
        "descriptions_exported": False,
        "exact_amounts_exported": False,
    }
