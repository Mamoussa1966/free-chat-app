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


def _observability_rate(value: Any) -> float | str:
    if value is None:
        return "not_returned"
    number = _finite_number(value)
    return number if number is not None and 0 <= number <= 1 else "invalid"


def _observability_section(value: Any, *, traces: bool = False) -> dict[str, Any]:
    if value is None and traces:
        return {"status": "NOT_RETURNED"}
    if not isinstance(value, dict):
        return {"status": "UNVERIFIED_SECTION"}
    enabled = value.get("enabled")
    if not isinstance(enabled, bool) and not traces:
        status = "UNVERIFIED_ENABLED_NOT_RETURNED"
    elif enabled is not None and not isinstance(enabled, bool):
        status = "UNVERIFIED_ENABLED_INVALID"
    else:
        status = "PASS_READ"
    invocation_logs = value.get("invocation_logs")
    if invocation_logs is not None and not isinstance(invocation_logs, bool):
        status = "PARTIAL_UNVERIFIED"
    rate = _observability_rate(value.get("head_sampling_rate"))
    if rate == "invalid":
        status = "PARTIAL_UNVERIFIED"
    destinations = value.get("destinations")
    if destinations is not None and not isinstance(destinations, list):
        status = "PARTIAL_UNVERIFIED"
        destination_count: int | str = "invalid"
    elif isinstance(destinations, list):
        destination_count = sum(1 for item in destinations if isinstance(item, str))
        if destination_count != len(destinations):
            status = "PARTIAL_UNVERIFIED"
    else:
        destination_count = "not_returned"
    persist = value.get("persist")
    if persist is not None and not isinstance(persist, bool):
        status = "PARTIAL_UNVERIFIED"
    return {
        "status": status,
        "enabled": enabled if isinstance(enabled, bool) else "not_returned",
        "invocation_logs_enabled": invocation_logs if isinstance(invocation_logs, bool) else "not_returned",
        "persist": persist if isinstance(persist, bool) else "not_returned",
        "head_sampling_rate": rate,
        "destination_count": destination_count,
        "redact_query_string": (
            value.get("redact_query_string")
            if isinstance(value.get("redact_query_string"), bool)
            else "not_returned"
        ),
        "destination_names_or_urls_exported": False,
    }


def summarize_worker_observability_settings(settings: Any) -> dict[str, Any]:
    """Project the documented /settings observability object without exporting destinations."""
    if not isinstance(settings, dict) or settings.get("success") is not True:
        return {"status": "UNVERIFIED_SETTINGS_RESPONSE"}
    result = settings.get("result")
    if not isinstance(result, dict):
        return {"status": "UNVERIFIED_SETTINGS_RESPONSE"}
    observability = result.get("observability")
    if not isinstance(observability, dict):
        return {"status": "UNVERIFIED_OBSERVABILITY_NOT_RETURNED"}
    enabled = observability.get("enabled")
    if not isinstance(enabled, bool):
        return {"status": "UNVERIFIED_OBSERVABILITY_ENABLED_NOT_RETURNED"}
    if enabled is False:
        # An explicitly disabled root switch is a complete, observed state.
        # Nested logs/traces controls are irrelevant while the Worker-wide
        # Observability feature is off; do not misclassify omitted sub-objects.
        root_rate = _observability_rate(observability.get("head_sampling_rate"))
        if root_rate == "invalid":
            return {"status": "UNVERIFIED_OBSERVABILITY_RATE_INVALID"}
        return {
            "status": "PASS_READ",
            "enabled": False,
            "head_sampling_rate": root_rate,
            "logs": {"status": "NOT_CONFIGURED_WHILE_DISABLED"},
            "traces": {"status": "NOT_CONFIGURED_WHILE_DISABLED"},
            "agents": {"status": "NOT_CONFIGURED_WHILE_DISABLED"},
            "issues_enabled": "not_returned",
            "all_destinations_exported": False,
        }
    root_rate = _observability_rate(observability.get("head_sampling_rate"))
    if root_rate == "invalid":
        return {"status": "UNVERIFIED_OBSERVABILITY_RATE_INVALID"}
    logs = _observability_section(observability.get("logs"))
    traces = _observability_section(observability.get("traces"), traces=True)
    issues_value = observability.get("issues")
    issues_enabled: bool | str = (
        issues_value.get("enabled")
        if isinstance(issues_value, dict) and isinstance(issues_value.get("enabled"), bool)
        else "not_returned"
    )
    if isinstance(issues_value, dict) and issues_value.get("enabled") is not None and not isinstance(issues_value.get("enabled"), bool):
        issues_enabled = "invalid"
    agents = _observability_section(observability.get("agents"), traces=True)
    acceptable_optional_statuses = {"PASS_READ", "NOT_RETURNED"}
    complete = (
        logs.get("status") == "PASS_READ"
        and traces.get("status") in acceptable_optional_statuses
        and agents.get("status") in acceptable_optional_statuses
        and issues_enabled != "invalid"
    )
    return {
        "status": "PASS_READ" if complete else "PARTIAL_UNVERIFIED",
        "enabled": enabled,
        "head_sampling_rate": root_rate,
        "logs": logs,
        "traces": traces,
        "agents": agents,
        "issues_enabled": issues_enabled,
        "all_destinations_exported": False,
    }


def summarize_worker_usage_settings(payload: Any) -> dict[str, Any]:
    """Read Worker execution mode and observability without exporting raw settings."""
    result = _result(payload)
    if result is None:
        return {
            "status": "UNVERIFIED_SETTINGS_RESPONSE",
            "usage_model": "not_returned",
            "observability": {"status": "UNVERIFIED_SETTINGS_RESPONSE"},
        }
    usage_model = result.get("usage_model")
    usage_status = (
        "PASS"
        if isinstance(usage_model, str) and usage_model in {"standard", "bundled", "unbound"}
        else "UNVERIFIED_USAGE_MODEL_NOT_RETURNED" if usage_model is None
        else "UNVERIFIED_USAGE_MODEL_INVALID"
    )
    report = {
        "status": usage_status,
        "usage_model": usage_model if usage_status == "PASS" else "not_returned",
        "is_account_plan": False,
        "observability": summarize_worker_observability_settings(payload),
    }
    if usage_status == "PASS":
        report["interpretation"] = (
            "Worker execution usage model only; it does not establish the account's Workers Free or Paid plan."
        )
    return report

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


def summarize_spend_policies(payload: Any) -> dict[str, Any]:
    """Read Cloudflare spend-policy protection without exporting money or identity data.

    The policy list is account-wide. Only counts, enabled action flags and
    coarse state labels are retained; names, IDs, notification addresses,
    exact thresholds and exact balance values are deliberately excluded.
    An empty policy list means no spend policy is configured, not zero usage,
    no bill, or a Free account plan.
    """
    if not isinstance(payload, dict) or payload.get("success") is not True:
        return {"status": "UNVERIFIED_SPEND_POLICY_RESPONSE"}
    policies = payload.get("result")
    if not isinstance(policies, list):
        return {"status": "UNVERIFIED_SPEND_POLICY_RESPONSE"}

    allowed_products = {"workers", "durable_objects"}
    allowed_actions = {"notification", "usage_block"}
    allowed_states = {
        "disabled", "no_current_period", "unavailable",
        "below_limit", "approaching_limit", "limit_reached",
    }
    enabled_policy_count = 0
    workers_policy_count = 0
    durable_objects_policy_count = 0
    workers_usage_block_enabled = False
    durable_objects_usage_block_enabled = False
    workers_notification_enabled = False
    durable_objects_notification_enabled = False
    nonzero_balance_reported = False
    current_state_balance_count = 0
    current_state_statuses: set[str] = set()
    invalid_count = 0

    for policy in policies:
        if not isinstance(policy, dict):
            invalid_count += 1
            continue
        product = policy.get("product_id")
        action = policy.get("action")
        enabled = policy.get("enabled")
        threshold = policy.get("threshold_cents")
        if (
            product not in allowed_products
            or action not in allowed_actions
            or not isinstance(enabled, bool)
            or isinstance(threshold, bool)
            or not isinstance(threshold, int)
            or threshold <= 0
        ):
            invalid_count += 1
            continue

        if product == "workers":
            workers_policy_count += 1
            if enabled and action == "usage_block":
                workers_usage_block_enabled = True
            if enabled and action == "notification":
                workers_notification_enabled = True
        else:
            durable_objects_policy_count += 1
            if enabled and action == "usage_block":
                durable_objects_usage_block_enabled = True
            if enabled and action == "notification":
                durable_objects_notification_enabled = True

        if enabled:
            enabled_policy_count += 1

        current = policy.get("current_state")
        if current is not None:
            if not isinstance(current, dict):
                invalid_count += 1
                continue
            state = current.get("status")
            if state is not None:
                if state not in allowed_states:
                    invalid_count += 1
                else:
                    current_state_statuses.add(state)
            balance = current.get("balance_cents")
            if balance is not None:
                if isinstance(balance, bool) or not isinstance(balance, int):
                    invalid_count += 1
                else:
                    current_state_balance_count += 1
                    nonzero_balance_reported = nonzero_balance_reported or balance != 0

    status = "PASS_READ" if invalid_count == 0 else "UNVERIFIED_INVALID_SPEND_POLICY_RECORDS"
    return {
        "status": status,
        "policy_count": len(policies),
        "invalid_record_count": invalid_count,
        "enabled_policy_count": enabled_policy_count,
        "workers_policy_count": workers_policy_count,
        "durable_objects_policy_count": durable_objects_policy_count,
        "workers_usage_block_policy_enabled": workers_usage_block_enabled,
        "durable_objects_usage_block_policy_enabled": durable_objects_usage_block_enabled,
        "workers_notification_policy_enabled": workers_notification_enabled,
        "durable_objects_notification_policy_enabled": durable_objects_notification_enabled,
        "current_state_statuses": sorted(current_state_statuses),
        "current_state_balance_records": current_state_balance_count,
        "any_nonzero_balance_reported": (
            nonzero_balance_reported if current_state_balance_count else "not_returned"
        ),
        "policy_names_exported": False,
        "policy_ids_exported": False,
        "notification_emails_exported": False,
        "exact_thresholds_exported": False,
        "exact_balances_exported": False,
        "interpretation": (
            "A policy list is only spend-control configuration. It does not prove account plan, "
            "complete billable usage, or absence of charges."
        ),
    }


def summarize_workers_ai_usage_analytics(payload: Any, *, utc_date: str) -> dict[str, Any]:
    """Summarize account-wide Workers AI adaptive analytics, not a billing meter.

    Cloudflare's aiInferenceAdaptiveGroups dataset exposes the totalNeurons
    aggregate. Values are adaptive Analytics estimates and must not be
    represented as invoice/billable quantities or proof of a Free plan.
    """
    if not isinstance(payload, dict):
        return {"status": "UNVERIFIED_GRAPHQL_RESPONSE"}
    errors = payload.get("errors")
    if isinstance(errors, list) and errors:
        return {
            "status": "UNVERIFIED_GRAPHQL_ERRORS",
            "graphql_error_count": len(errors),
            "utc_date": utc_date,
            "billing_meter": False,
        }
    data = payload.get("data")
    viewer = data.get("viewer") if isinstance(data, dict) else None
    accounts = viewer.get("accounts") if isinstance(viewer, dict) else None
    if not isinstance(accounts, list) or not accounts or not isinstance(accounts[0], dict):
        return {"status": "UNVERIFIED_GRAPHQL_RESPONSE", "utc_date": utc_date, "billing_meter": False}
    groups = accounts[0].get("aiInferenceAdaptiveGroups")
    if not isinstance(groups, list):
        return {"status": "UNVERIFIED_AI_INFERENCE_DATASET_NOT_RETURNED", "utc_date": utc_date, "billing_meter": False}
    if not groups:
        return {
            "status": "NO_ROWS_RETURNED_NOT_ZERO_USAGE",
            "utc_date": utc_date,
            "rows_returned": 0,
            "neurons_estimate": "not_returned",
            "inference_count_estimate": "not_returned",
            "billing_meter": False,
            "adaptive_analytics": True,
        }

    neurons_total = 0.0
    inference_total = 0.0
    neurons_seen = False
    inference_count_seen = False
    invalid_rows = 0
    for row in groups:
        if not isinstance(row, dict):
            invalid_rows += 1
            continue
        sums = row.get("sum")
        if not isinstance(sums, dict):
            invalid_rows += 1
            continue
        neurons = sums.get("totalNeurons")
        if (
            isinstance(neurons, bool)
            or not isinstance(neurons, (int, float))
            or not math.isfinite(float(neurons))
            or float(neurons) < 0
        ):
            invalid_rows += 1
        else:
            neurons_total += float(neurons)
            neurons_seen = True
        count = row.get("count")
        if count is not None:
            if (
                isinstance(count, bool)
                or not isinstance(count, (int, float))
                or not math.isfinite(float(count))
                or float(count) < 0
            ):
                invalid_rows += 1
            else:
                inference_total += float(count)
                inference_count_seen = True

    if invalid_rows or not neurons_seen:
        return {
            "status": "PARTIAL_UNVERIFIED",
            "utc_date": utc_date,
            "rows_returned": len(groups),
            "valid_neuron_rows": int(neurons_seen),
            "invalid_row_count": invalid_rows,
            "neurons_estimate": neurons_total if neurons_seen else "not_returned",
            "inference_count_estimate": inference_total if inference_count_seen else "not_returned",
            "billing_meter": False,
            "adaptive_analytics": True,
        }

    return {
        "status": "PASS_READ_ESTIMATE",
        "utc_date": utc_date,
        "rows_returned": len(groups),
        "neurons_estimate": neurons_total,
        "inference_count_estimate": inference_total if inference_count_seen else "not_returned",
        "billing_meter": False,
        "adaptive_analytics": True,
        "model_ids_exported": False,
        "request_sources_exported": False,
    }


def summarize_billable_usage_v2(payload: Any, *, metric: str) -> dict[str, Any]:
    """Project Cloudflare's read-only Billable Usage v2 response into safe aggregates.

    The v2 POST endpoint supports both metered quantities and rated costs. It
    includes metered usage covered by free allowances. Empty cost results can
    mean that the account's data source does not provide cost rows; empty
    results are therefore never treated as proof of zero usage or zero cost.
    """
    normalized_metric = str(metric or "").strip().lower()
    if normalized_metric not in {"usage", "cost"}:
        return {"status": "UNVERIFIED_INVALID_METRIC", "metric": "not_returned"}
    if not isinstance(payload, dict) or payload.get("success") is not True:
        return {
            "status": "UNVERIFIED_BILLABLE_USAGE_V2_RESPONSE",
            "metric": normalized_metric,
        }
    errors = payload.get("errors")
    if isinstance(errors, list) and errors:
        return {
            "status": "UNVERIFIED_BILLABLE_USAGE_V2_ERRORS",
            "metric": normalized_metric,
            "api_error_count": len(errors),
            "raw_api_errors_exported": False,
        }
    rows = payload.get("result")
    if not isinstance(rows, list):
        return {
            "status": "UNVERIFIED_BILLABLE_USAGE_V2_RESULT_SHAPE",
            "metric": normalized_metric,
        }
    if not rows:
        return {
            "status": (
                "NO_ROWS_RETURNED_NOT_ZERO_USAGE"
                if normalized_metric == "usage"
                else "NO_ROWS_RETURNED_NOT_ZERO_COST"
            ),
            "metric": normalized_metric,
            "record_count": 0,
            "billing_account_identifiers_exported": False,
            "invoice_identifiers_or_urls_exported": False,
            "raw_rows_exported": False,
            "interpretation": (
                "No rows were returned. This is not proof of zero usage, zero cost, "
                "a Free account plan, or the absence of charges."
            ),
        }

    invalid_rows = 0
    workers_ai_rows = 0
    if normalized_metric == "usage":
        usage_totals: dict[tuple[str, str], dict[str, float | int]] = {}
        workers_ai_totals: dict[str, dict[str, float | int]] = {}
        for row in rows:
            if not isinstance(row, dict):
                invalid_rows += 1
                continue
            family = _short_string(row.get("x_ProductFamilyName"), 64)
            metric_name = _short_string(row.get("x_BillableMetricName"), 80)
            unit = _short_string(row.get("ConsumedUnit"), 32)
            quantity = _finite_number(row.get("ConsumedQuantity"))
            if (
                family == "not_returned"
                or unit == "not_returned"
                or quantity is None
                or quantity < 0
            ):
                invalid_rows += 1
                continue
            key = (family, unit)
            aggregate = usage_totals.setdefault(
                key, {"record_count": 0, "consumed_quantity_total": 0.0}
            )
            aggregate["record_count"] += 1
            aggregate["consumed_quantity_total"] += quantity

            is_workers_ai = (
                "workers ai" in family.lower()
                or "workers ai" in metric_name.lower()
            )
            if is_workers_ai:
                workers_ai_rows += 1
                ai_aggregate = workers_ai_totals.setdefault(
                    unit, {"record_count": 0, "consumed_quantity_total": 0.0}
                )
                ai_aggregate["record_count"] += 1
                ai_aggregate["consumed_quantity_total"] += quantity

        valid_count = sum(int(value["record_count"]) for value in usage_totals.values())
        status = (
            "PASS_READ_USAGE_ROWS"
            if invalid_rows == 0 and valid_count == len(rows)
            else "PARTIAL_UNVERIFIED"
        )
        return {
            "status": status,
            "metric": "usage",
            "record_count": len(rows),
            "valid_record_count": valid_count,
            "invalid_record_count": invalid_rows,
            "product_families": sorted({family for family, _ in usage_totals}),
            "usage_by_product_family_and_unit": [
                {
                    "product_family": family,
                    "consumed_unit": unit,
                    "record_count": int(values["record_count"]),
                    "consumed_quantity_total": round(float(values["consumed_quantity_total"]), 8),
                }
                for (family, unit), values in sorted(usage_totals.items())
            ],
            "workers_ai_usage_status": (
                "PASS_READ" if workers_ai_rows
                else "NO_WORKERS_AI_RECORDS_IN_RETURNED_ROWS_NOT_ZERO_USAGE"
            ),
            "workers_ai_record_count": workers_ai_rows,
            "workers_ai_consumed_quantity_by_unit": {
                unit: {
                    "record_count": int(values["record_count"]),
                    "consumed_quantity_total": round(float(values["consumed_quantity_total"]), 8),
                }
                for unit, values in sorted(workers_ai_totals.items())
            },
            "billing_account_identifiers_exported": False,
            "invoice_identifiers_or_urls_exported": False,
            "raw_rows_exported": False,
            "interpretation": (
                "Returned metered quantities include usage that may be covered by free-tier allowances; "
                "these quantities are not a bill or an account-plan classification."
            ),
        }

    billed_by_currency: dict[str, float] = {}
    effective_by_currency: dict[str, float] = {}
    workers_ai_billed_by_currency: dict[str, float] = {}
    workers_ai_effective_by_currency: dict[str, float] = {}
    effective_missing_count = 0
    workers_ai_record_count = 0
    valid_count = 0
    for row in rows:
        if not isinstance(row, dict):
            invalid_rows += 1
            continue
        family = _short_string(row.get("x_ProductFamilyName"), 64)
        metric_name = _short_string(row.get("x_BillableMetricName"), 80)
        currency = row.get("BillingCurrency")
        currency = currency.upper() if isinstance(currency, str) and len(currency) == 3 and currency.isalpha() else "not_returned"
        billed = _finite_number(row.get("BilledCost"))
        effective = _finite_number(row.get("EffectiveCost"))
        if family == "not_returned" or currency == "not_returned" or billed is None:
            invalid_rows += 1
            continue
        valid_count += 1
        billed_by_currency[currency] = billed_by_currency.get(currency, 0.0) + billed
        if effective is None:
            effective_missing_count += 1
        else:
            effective_by_currency[currency] = effective_by_currency.get(currency, 0.0) + effective
        is_workers_ai = (
            "workers ai" in family.lower()
            or "workers ai" in metric_name.lower()
        )
        if is_workers_ai:
            workers_ai_record_count += 1
            workers_ai_billed_by_currency[currency] = workers_ai_billed_by_currency.get(currency, 0.0) + billed
            if effective is not None:
                workers_ai_effective_by_currency[currency] = workers_ai_effective_by_currency.get(currency, 0.0) + effective

    return {
        "status": (
            "PASS_READ_COST_ROWS"
            if invalid_rows == 0 and valid_count == len(rows)
            else "PARTIAL_UNVERIFIED"
        ),
        "metric": "cost",
        "record_count": len(rows),
        "valid_record_count": valid_count,
        "invalid_record_count": invalid_rows,
        "billed_cost_by_currency": {
            currency: round(value, 8) for currency, value in sorted(billed_by_currency.items())
        },
        "effective_cost_by_currency": {
            currency: round(value, 8) for currency, value in sorted(effective_by_currency.items())
        },
        "effective_cost_missing_record_count": effective_missing_count,
        "workers_ai_cost_status": (
            "PASS_READ_COST_ROWS" if workers_ai_record_count
            else "NO_WORKERS_AI_COST_ROWS_NOT_ZERO_CHARGES"
        ),
        "workers_ai_record_count": workers_ai_record_count,
        "workers_ai_billed_cost_by_currency": {
            currency: round(value, 8) for currency, value in sorted(workers_ai_billed_by_currency.items())
        },
        "workers_ai_effective_cost_by_currency": {
            currency: round(value, 8) for currency, value in sorted(workers_ai_effective_by_currency.items())
        },
        "billing_account_identifiers_exported": False,
        "invoice_identifiers_or_urls_exported": False,
        "billing_addresses_or_payment_details_exported": False,
        "raw_rows_exported": False,
        "interpretation": (
            "Cost fields are reported only for cost rows returned by Cloudflare. The v2 cost metric "
            "may return no rows when the underlying data source does not support cost; an empty result "
            "is not proof of zero cost or absence of charges."
        ),
    }


def summarize_billable_usage_v1_info(payload: Any) -> dict[str, Any]:
    """Project V1 account coverage/subscription metadata without identifiers."""
    result = _result(payload)
    if result is None:
        return {"status": "UNVERIFIED_BILLABLE_USAGE_V1_INFO_RESPONSE"}
    covered = result.get("covered")
    subscriptions = result.get("subscriptions")
    if not isinstance(covered, bool) or not isinstance(subscriptions, list):
        return {
            "status": "PARTIAL_UNVERIFIED_BILLABLE_USAGE_V1_INFO",
            "covered": covered if isinstance(covered, bool) else "not_returned",
            "subscription_count": len(subscriptions) if isinstance(subscriptions, list) else "not_returned",
            "active_subscription_count": "not_returned",
            "cancelled_subscription_count": "not_returned",
            "subscription_identifiers_exported": False,
            "subscription_timestamps_exported": False,
            "interpretation": "Coverage is a billable-usage dataset eligibility flag; it does not identify the Free/Paid account plan or classify the Workers plan.",
        }
    valid = [item for item in subscriptions if isinstance(item, dict)]
    invalid_count = len(subscriptions) - len(valid)
    active_count = sum(
        1 for item in valid
        if not isinstance(item.get("end_timestamp"), str) or not item.get("end_timestamp")
    )
    return {
        "status": "PASS_READ" if invalid_count == 0 else "PARTIAL_UNVERIFIED_BILLABLE_USAGE_V1_INFO",
        "covered": covered,
        "subscription_count": len(subscriptions),
        "valid_subscription_count": len(valid),
        "invalid_subscription_count": invalid_count,
        "active_subscription_count": active_count,
        "cancelled_subscription_count": len(valid) - active_count,
        "subscription_identifiers_exported": False,
        "subscription_timestamps_exported": False,
        "interpretation": (
            "covered indicates availability/coverage for the V1 billable-usage dataset. "
            "It does not identify the Free/Paid account plan, including Workers plan entitlement, or establish zero charges."
        ),
    }


def summarize_billable_usage_v1(payload: Any) -> dict[str, Any]:
    """Aggregate V1 current-billing-period usage costs without exporting PII or IDs."""
    if not isinstance(payload, dict) or payload.get("success") is not True:
        return {"status": "UNVERIFIED_BILLABLE_USAGE_V1_RESPONSE"}
    rows = payload.get("result")
    if not isinstance(rows, list):
        return {"status": "UNVERIFIED_BILLABLE_USAGE_V1_RESULT_SHAPE"}
    if not rows:
        return {
            "status": "NO_ROWS_RETURNED_NOT_ZERO_USAGE_OR_COST",
            "record_count": 0,
            "billed_cost_by_currency": {},
            "effective_cost_by_currency": {},
            "all_billed_cost_records_zero": "not_returned",
            "workers_ai_cost_status": "NO_WORKERS_AI_ROWS_NOT_ZERO_COST",
            "billing_account_identifiers_exported": False,
            "subscription_identifiers_exported": False,
            "invoice_identifiers_or_urls_exported": False,
            "raw_rows_exported": False,
            "interpretation": (
                "No V1 usage rows were returned for the current billing period. "
                "No rows are not proof of zero usage, zero cost, or a Free plan."
            ),
        }

    billed_by_currency: dict[str, float] = {}
    effective_by_currency: dict[str, float] = {}
    workers_ai_billed_by_currency: dict[str, float] = {}
    workers_ai_effective_by_currency: dict[str, float] = {}
    product_families: set[str] = set()
    workers_ai_rows = 0
    invalid_rows = 0
    effective_missing_count = 0
    all_billed_cost_records_zero = True

    for row in rows:
        if not isinstance(row, dict):
            invalid_rows += 1
            continue
        billed = _finite_number(row.get("BilledCost"))
        currency_value = row.get("BillingCurrency")
        currency = (
            currency_value.upper()
            if isinstance(currency_value, str) and len(currency_value) == 3 and currency_value.isalpha()
            else "not_returned"
        )
        if billed is None or currency == "not_returned":
            invalid_rows += 1
            continue
        billed_by_currency[currency] = billed_by_currency.get(currency, 0.0) + billed
        if billed != 0:
            all_billed_cost_records_zero = False

        effective = _finite_number(row.get("EffectiveCost"))
        if effective is None:
            effective_missing_count += 1
        else:
            effective_by_currency[currency] = effective_by_currency.get(currency, 0.0) + effective

        family = _short_string(row.get("ServiceFamilyName"), 64)
        service = _short_string(row.get("ServiceName"), 80)
        if family != "not_returned":
            product_families.add(family)
        if "workers ai" in family.lower() or "workers ai" in service.lower():
            workers_ai_rows += 1
            workers_ai_billed_by_currency[currency] = workers_ai_billed_by_currency.get(currency, 0.0) + billed
            if effective is not None:
                workers_ai_effective_by_currency[currency] = workers_ai_effective_by_currency.get(currency, 0.0) + effective

    valid_count = len(rows) - invalid_rows
    return {
        "status": (
            "PASS_READ_CURRENT_BILLING_PERIOD_ROWS"
            if invalid_rows == 0 and valid_count == len(rows)
            else "PARTIAL_UNVERIFIED"
        ),
        "scope": "CURRENT_BILLING_PERIOD_USAGE_BASED_CHARGES_ONLY",
        "fixed_fee_subscriptions_included": False,
        "record_count": len(rows),
        "valid_record_count": valid_count,
        "invalid_record_count": invalid_rows,
        "product_families": sorted(product_families),
        "billed_cost_by_currency": {
            currency: round(value, 8) for currency, value in sorted(billed_by_currency.items())
        },
        "effective_cost_by_currency": {
            currency: round(value, 8) for currency, value in sorted(effective_by_currency.items())
        },
        "effective_cost_missing_record_count": effective_missing_count,
        "all_billed_cost_records_zero": all_billed_cost_records_zero if invalid_rows == 0 else "not_returned",
        "workers_ai_cost_status": "PASS_READ" if workers_ai_rows else "NO_WORKERS_AI_ROWS_NOT_ZERO_COST",
        "workers_ai_record_count": workers_ai_rows,
        "workers_ai_billed_cost_by_currency": {
            currency: round(value, 8) for currency, value in sorted(workers_ai_billed_by_currency.items())
        },
        "workers_ai_effective_cost_by_currency": {
            currency: round(value, 8) for currency, value in sorted(workers_ai_effective_by_currency.items())
        },
        "billing_account_identifiers_exported": False,
        "subscription_identifiers_exported": False,
        "invoice_identifiers_or_urls_exported": False,
        "billing_addresses_or_payment_details_exported": False,
        "raw_rows_exported": False,
        "interpretation": (
            "BilledCost aggregates returned usage-based rows for the current billing period. "
            "This endpoint excludes fixed-fee subscriptions; zero usage-based cost does not by itself "
            "prove a Free account plan or zero total account charges."
        ),
    }
