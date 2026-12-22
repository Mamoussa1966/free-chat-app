from __future__ import annotations

from cloudflare_account_billing_attestation import (
    summarize_billable_usage_v1,
    summarize_billable_usage_v1_info,
    summarize_billable_usage_v2,
    summarize_billing_credits,
    summarize_billing_profile,
    summarize_spend_policies,
    summarize_unpaid_invoices,
    summarize_workers_ai_usage_analytics,
    summarize_worker_usage_settings,
)


def test_worker_usage_model_is_not_mislabeled_as_account_plan() -> None:
    result = summarize_worker_usage_settings({"success": True, "result": {"usage_model": "standard"}})
    assert result["status"] == "PASS"
    assert result["usage_model"] == "standard"
    assert result["is_account_plan"] is False
    assert "does not establish" in result["interpretation"]


def test_worker_usage_model_missing_or_invalid_fails_closed() -> None:
    assert summarize_worker_usage_settings({"success": True, "result": {}})["status"] == "UNVERIFIED_USAGE_MODEL_NOT_RETURNED"
    assert summarize_worker_usage_settings({"success": True, "result": {"usage_model": "paid"}})["status"] == "UNVERIFIED_USAGE_MODEL_INVALID"
    assert summarize_worker_usage_settings({"success": False, "result": {"usage_model": "standard"}})["status"] == "UNVERIFIED_SETTINGS_RESPONSE"


def test_billing_profile_projection_excludes_private_fields() -> None:
    result = summarize_billing_profile({
        "success": True,
        "result": {
            "account_type": "standard",
            "state": "active",
            "is_partner": False,
            "next_bill_date": "2026-12-31T00:00:00Z",
            "balance": "0",
            "primary_email": "private@example.test",
            "card_number": "4111111111111111",
            "address": "private address",
        },
    })
    assert result == {
        "status": "PASS",
        "account_type": "standard",
        "profile_state": "active",
        "is_partner": False,
        "next_bill_date_present": True,
        "nonzero_balance_reported": False,
        "primary_email_exported": False,
        "payment_details_exported": False,
        "address_exported": False,
    }
    assert "private@example.test" not in repr(result)
    assert "4111111111111111" not in repr(result)
    assert "private address" not in repr(result)


def test_billing_profile_partial_fields_are_not_pass() -> None:
    result = summarize_billing_profile({"success": True, "result": {"balance": "0"}})
    assert result["status"] == "PARTIAL_UNVERIFIED_BILLING_PROFILE_FIELDS"
    assert result["account_type"] == "not_returned"
    assert result["profile_state"] == "not_returned"
    assert result["nonzero_balance_reported"] is False
    assert result["next_bill_date_present"] == "not_returned"


def test_billing_profile_missing_response_is_unverified() -> None:
    assert summarize_billing_profile({"success": False})["status"] == "UNVERIFIED_BILLING_PROFILE_RESPONSE"
    assert summarize_billing_profile({"success": True, "result": {}})["status"] == "UNVERIFIED_BILLING_PROFILE_FIELDS_NOT_RETURNED"


def test_billing_credits_projection_omits_exact_balance() -> None:
    result = summarize_billing_credits({
        "success": True,
        "result": {
            "has_record": True,
            "eligible": True,
            "percent_consumed": 25.5,
            "days_remaining": 10,
            "currency": "USD",
            "confirmed_balance_cents": 5000,
            "original_amount_cents": 10000,
        },
    })
    assert result["status"] == "PASS"
    assert result["has_record"] is True
    assert result["percent_consumed"] == 25.5
    assert result["days_remaining"] == 10
    assert result["currency"] == "USD"
    assert result["exact_credit_balance_exported"] is False
    assert result["original_credit_amount_exported"] is False
    assert "5000" not in repr(result)


def test_billing_credits_partial_fields_are_not_pass() -> None:
    result = summarize_billing_credits({
        "success": True,
        "result": {"has_record": True, "eligible": True, "percent_consumed": 25.5},
    })
    assert result["status"] == "PARTIAL_UNVERIFIED_BILLING_CREDITS_FIELDS"
    assert result["days_remaining"] == "not_returned"
    assert result["currency"] == "not_returned"


def test_billing_credits_explicit_no_record_is_distinct_from_missing_data() -> None:
    result = summarize_billing_credits({"success": True, "result": {"has_record": False}})
    assert result["status"] == "PASS"
    assert result["has_record"] is False
    assert result["eligible"] == "not_returned"
    assert summarize_billing_credits({"success": True, "result": {}})["status"] == "UNVERIFIED_BILLING_CREDITS_FIELDS_NOT_RETURNED"


def test_unpaid_invoices_are_aggregated_without_identifiers_or_urls() -> None:
    result = summarize_unpaid_invoices({
        "success": True,
        "result": {
            "invoices": [
                {
                    "id": "private-id",
                    "amount_to_pay": 12.5,
                    "currency": "USD",
                    "status": "unpaid",
                    "hosted_invoice_url": "https://private.example/invoice",
                    "description": "private subscription description",
                }
            ]
        },
    })
    assert result["status"] == "PASS"
    assert result["unpaid_invoice_count"] == 1
    assert result["any_nonzero_amount_due"] is True
    assert result["statuses"] == ["unpaid"]
    assert result["currencies"] == ["USD"]
    assert result["invoice_ids_exported"] is False
    assert result["hosted_invoice_urls_exported"] is False
    assert result["descriptions_exported"] is False
    assert result["exact_amounts_exported"] is False
    for private_value in ("private-id", "private.example", "private subscription description", "12.5"):
        assert private_value not in repr(result)


def test_empty_unpaid_invoice_list_is_observed_zero_records_not_free_plan() -> None:
    result = summarize_unpaid_invoices({"success": True, "result": {"invoices": []}})
    assert result["status"] == "PASS"
    assert result["unpaid_invoice_count"] == 0
    assert result["any_nonzero_amount_due"] is False
    assert result["invoice_ids_exported"] is False


def test_malformed_invoice_rows_are_not_hidden() -> None:
    result = summarize_unpaid_invoices({"success": True, "result": {"invoices": [{"amount_to_pay": 0}, None]}})
    assert result["status"] == "UNVERIFIED_INVALID_INVOICE_RECORDS"
    assert result["invalid_record_count"] == 1


def test_unpaid_invoice_shape_missing_is_unverified() -> None:
    assert summarize_unpaid_invoices({"success": True, "result": {}})["status"] == "UNVERIFIED_UNPAID_INVOICES_RESPONSE"


def test_invoice_rows_with_missing_amount_due_remain_partial() -> None:
    result = summarize_unpaid_invoices({
        "success": True,
        "result": {"invoices": [{"status": "unpaid", "currency": "USD"}]},
    })
    assert result["status"] == "PARTIAL_UNVERIFIED_INVOICE_AMOUNT_FIELDS"
    assert result["unpaid_invoice_count"] == 1
    assert result["any_nonzero_amount_due"] == "not_returned"


def test_worker_settings_observability_projects_typed_controls_without_destinations() -> None:
    result = summarize_worker_usage_settings({
        "success": True,
        "result": {
            "usage_model": "standard",
            "observability": {
                "enabled": True,
                "head_sampling_rate": 0.25,
                "logs": {
                    "enabled": True,
                    "invocation_logs": True,
                    "persist": True,
                    "head_sampling_rate": 0.5,
                    "destinations": ["https://private.example/logs"],
                    "redact_query_string": True,
                },
                "traces": {
                    "enabled": True,
                    "persist": False,
                    "head_sampling_rate": 0.1,
                    "destinations": ["https://private.example/traces"],
                },
                "agents": {"enabled": False},
                "issues": {"enabled": True},
            },
        },
    })
    observability = result["observability"]
    assert observability["status"] == "PASS_READ"
    assert observability["enabled"] is True
    assert observability["head_sampling_rate"] == 0.25
    assert observability["logs"]["status"] == "PASS_READ"
    assert observability["logs"]["enabled"] is True
    assert observability["logs"]["invocation_logs_enabled"] is True
    assert observability["logs"]["destination_count"] == 1
    assert observability["traces"]["enabled"] is True
    assert observability["agents"]["enabled"] is False
    assert observability["issues_enabled"] is True
    assert observability["all_destinations_exported"] is False
    assert "private.example" not in repr(observability)


def test_worker_settings_observability_missing_object_remains_unverified() -> None:
    result = summarize_worker_usage_settings({
        "success": True,
        "result": {"usage_model": "standard"},
    })
    assert result["observability"]["status"] == "UNVERIFIED_OBSERVABILITY_NOT_RETURNED"


def test_worker_settings_observability_incomplete_logs_remain_partial() -> None:
    result = summarize_worker_usage_settings({
        "success": True,
        "result": {
            "usage_model": "standard",
            "observability": {
                "enabled": True,
                "logs": {"invocation_logs": True},
            },
        },
    })
    assert result["observability"]["status"] == "PARTIAL_UNVERIFIED"
    assert result["observability"]["logs"]["status"] == "UNVERIFIED_ENABLED_NOT_RETURNED"


def test_worker_settings_observability_explicit_disabled_state_is_observed_not_enabled() -> None:
    result = summarize_worker_usage_settings({
        "success": True,
        "result": {
            "usage_model": "standard",
            "observability": {
                "enabled": False,
                "logs": {"enabled": False, "invocation_logs": False},
            },
        },
    })
    assert result["observability"]["status"] == "PASS_READ"
    assert result["observability"]["enabled"] is False
    assert result["observability"]["logs"]["status"] == "NOT_CONFIGURED_WHILE_DISABLED"


def test_worker_settings_observability_malformed_optional_sections_remain_partial() -> None:
    result = summarize_worker_usage_settings({
        "success": True,
        "result": {
            "usage_model": "standard",
            "observability": {
                "enabled": True,
                "logs": {"enabled": True, "invocation_logs": True},
                "traces": "malformed",
            },
        },
    })
    assert result["observability"]["status"] == "PARTIAL_UNVERIFIED"
    assert result["observability"]["traces"]["status"] == "UNVERIFIED_SECTION"


def test_worker_settings_observability_invalid_agents_sampling_remains_partial() -> None:
    result = summarize_worker_usage_settings({
        "success": True,
        "result": {
            "usage_model": "standard",
            "observability": {
                "enabled": True,
                "logs": {"enabled": True, "invocation_logs": True},
                "agents": {"head_sampling_rate": 2.0},
            },
        },
    })
    assert result["observability"]["status"] == "PARTIAL_UNVERIFIED"
    assert result["observability"]["agents"]["status"] == "PARTIAL_UNVERIFIED"


def test_worker_observability_explicit_root_disable_is_complete_read_only_state() -> None:
    result = summarize_worker_usage_settings({
        "success": True,
        "result": {
            "usage_model": "standard",
            "observability": {"enabled": False},
        },
    })
    observability = result["observability"]
    assert observability["status"] == "PASS_READ"
    assert observability["enabled"] is False
    assert observability["logs"]["status"] == "NOT_CONFIGURED_WHILE_DISABLED"
    assert observability["traces"]["status"] == "NOT_CONFIGURED_WHILE_DISABLED"
    assert observability["agents"]["status"] == "NOT_CONFIGURED_WHILE_DISABLED"


def test_spend_policy_list_reports_only_safe_control_flags() -> None:
    result = summarize_spend_policies({
        "success": True,
        "result": [{
            "id": "private-policy-id",
            "name": "Private Workers cap",
            "notification_email": "private@example.test",
            "product_id": "workers",
            "action": "usage_block",
            "enabled": True,
            "threshold_cents": 1250,
            "version": 7,
            "current_state": {
                "status": "below_limit",
                "balance_cents": 0,
            },
        }],
    })
    assert result["status"] == "PASS_READ"
    assert result["policy_count"] == 1
    assert result["workers_usage_block_policy_enabled"] is True
    assert result["any_nonzero_balance_reported"] is False
    serialized = repr(result)
    assert "private-policy-id" not in serialized
    assert "Private Workers cap" not in serialized
    assert "private@example.test" not in serialized
    assert "1250" not in serialized


def test_empty_spend_policy_list_is_observed_but_not_a_no_bill_claim() -> None:
    result = summarize_spend_policies({"success": True, "result": []})
    assert result["status"] == "PASS_READ"
    assert result["policy_count"] == 0
    assert result["workers_usage_block_policy_enabled"] is False
    assert "does not prove account plan" in result["interpretation"]


def test_disabled_spend_policy_does_not_count_as_enabled_protection() -> None:
    result = summarize_spend_policies({
        "success": True,
        "result": [{
            "product_id": "durable_objects",
            "action": "notification",
            "enabled": False,
            "threshold_cents": 500,
            "current_state": {"status": "disabled"},
        }],
    })
    assert result["status"] == "PASS_READ"
    assert result["enabled_policy_count"] == 0
    assert result["durable_objects_notification_policy_enabled"] is False


def test_malformed_spend_policy_records_fail_closed() -> None:
    assert summarize_spend_policies({"success": False, "result": []})["status"] == "UNVERIFIED_SPEND_POLICY_RESPONSE"
    result = summarize_spend_policies({
        "success": True,
        "result": [{"product_id": "workers", "action": "usage_block", "enabled": "true", "threshold_cents": 0}],
    })
    assert result["status"] == "UNVERIFIED_INVALID_SPEND_POLICY_RECORDS"


def test_workers_ai_analytics_reports_account_neuron_estimate_without_billing_claim() -> None:
    result = summarize_workers_ai_usage_analytics({
        "data": {"viewer": {"accounts": [{
            "aiInferenceAdaptiveGroups": [
                {"count": 3, "sum": {"totalNeurons": 125.5, "totalInputTokens": 200}},
                {"count": 2, "sum": {"totalNeurons": 74.5}},
            ]
        }]}}
    }, utc_date="2026-12-02")
    assert result["status"] == "PASS_READ_ESTIMATE"
    assert result["neurons_estimate"] == 200.0
    assert result["inference_count_estimate"] == 5.0
    assert result["billing_meter"] is False
    assert result["adaptive_analytics"] is True


def test_workers_ai_analytics_empty_rows_are_not_called_zero_usage() -> None:
    result = summarize_workers_ai_usage_analytics({
        "data": {"viewer": {"accounts": [{"aiInferenceAdaptiveGroups": []}]}}
    }, utc_date="2026-12-02")
    assert result["status"] == "NO_ROWS_RETURNED_NOT_ZERO_USAGE"
    assert result["neurons_estimate"] == "not_returned"


def test_workers_ai_analytics_errors_and_malformed_rows_fail_closed() -> None:
    errored = summarize_workers_ai_usage_analytics({
        "errors": [{"message": "dataset unavailable"}],
        "data": {"viewer": {"accounts": []}},
    }, utc_date="2026-12-02")
    assert errored["status"] == "UNVERIFIED_GRAPHQL_ERRORS"
    malformed = summarize_workers_ai_usage_analytics({
        "data": {"viewer": {"accounts": [{
            "aiInferenceAdaptiveGroups": [{"count": 1, "sum": {"totalNeurons": "unknown"}}]
        }]}}
    }, utc_date="2026-12-02")
    assert malformed["status"] == "PARTIAL_UNVERIFIED"


def test_billable_usage_v2_summarizes_metered_rows_and_workers_ai_without_pii() -> None:
    result = summarize_billable_usage_v2({
        "success": True,
        "result": [
            {
                "x_ProductFamilyName": "Workers AI",
                "x_BillableMetricName": "Workers AI Neurons",
                "ConsumedQuantity": 12500,
                "ConsumedUnit": "Neurons",
                "BillingAccountName": "private account name",
                "BillingAccountId": "private-account-id",
                "invoice_id": "private-invoice",
            },
            {
                "x_ProductFamilyName": "Workers",
                "x_BillableMetricName": "Workers Standard Requests",
                "ConsumedQuantity": 900,
                "ConsumedUnit": "Requests",
            },
        ],
    }, metric="usage")
    assert result["status"] == "PASS_READ_USAGE_ROWS"
    assert result["record_count"] == 2
    assert result["product_families"] == ["Workers", "Workers AI"]
    assert result["workers_ai_usage_status"] == "PASS_READ"
    assert result["workers_ai_record_count"] == 1
    assert result["workers_ai_consumed_quantity_by_unit"]["Neurons"]["consumed_quantity_total"] == 12500
    assert result["billing_account_identifiers_exported"] is False
    serialized = repr(result)
    for private_value in ("private account name", "private-account-id", "private-invoice"):
        assert private_value not in serialized


def test_billable_usage_v2_summarizes_zero_and_nonzero_cost_by_currency() -> None:
    result = summarize_billable_usage_v2({
        "success": True,
        "result": [
            {
                "x_ProductFamilyName": "Workers AI",
                "x_BillableMetricName": "Workers AI Neurons",
                "BillingCurrency": "USD",
                "BilledCost": 0,
                "EffectiveCost": 0,
            },
            {
                "x_ProductFamilyName": "Workers",
                "x_BillableMetricName": "Workers Requests",
                "BillingCurrency": "USD",
                "BilledCost": 0.25,
                "EffectiveCost": 0.20,
            },
        ],
    }, metric="cost")
    assert result["status"] == "PASS_READ_COST_ROWS"
    assert result["record_count"] == 2
    assert result["billed_cost_by_currency"] == {"USD": 0.25}
    assert result["effective_cost_by_currency"] == {"USD": 0.20}
    assert result["workers_ai_cost_status"] == "PASS_READ_COST_ROWS"
    assert result["workers_ai_billed_cost_by_currency"] == {"USD": 0.0}
    assert result["invoice_identifiers_or_urls_exported"] is False


def test_billable_usage_v2_empty_results_are_not_zero_usage_or_cost() -> None:
    empty = {"success": True, "result": []}
    usage = summarize_billable_usage_v2(empty, metric="usage")
    cost = summarize_billable_usage_v2(empty, metric="cost")
    assert usage["status"] == "NO_ROWS_RETURNED_NOT_ZERO_USAGE"
    assert usage["record_count"] == 0
    assert cost["status"] == "NO_ROWS_RETURNED_NOT_ZERO_COST"
    assert "not proof of zero usage, zero cost" in cost["interpretation"]


def test_billable_usage_v2_errors_and_invalid_rows_fail_closed() -> None:
    errored = summarize_billable_usage_v2({
        "success": True,
        "errors": [{"message": "private vendor diagnostic"}],
        "result": [],
    }, metric="usage")
    assert errored["status"] == "UNVERIFIED_BILLABLE_USAGE_V2_ERRORS"
    assert "private vendor diagnostic" not in repr(errored)

    malformed = summarize_billable_usage_v2({
        "success": True,
        "result": [
            {"x_ProductFamilyName": "Workers", "ConsumedQuantity": "unknown", "ConsumedUnit": "Requests"}
        ],
    }, metric="usage")
    assert malformed["status"] == "PARTIAL_UNVERIFIED"
    assert malformed["invalid_record_count"] == 1


def test_billable_usage_v2_invalid_metric_and_missing_payload_fail_closed() -> None:
    assert summarize_billable_usage_v2({"success": True, "result": []}, metric="invoice")["status"] == "UNVERIFIED_INVALID_METRIC"
    assert summarize_billable_usage_v2(None, metric="usage")["status"] == "UNVERIFIED_BILLABLE_USAGE_V2_RESPONSE"



def test_billable_usage_v1_info_reports_coverage_without_mislabeling_account_plan() -> None:
    result = summarize_billable_usage_v1_info({
        "success": True,
        "result": {
            "covered": True,
            "subscriptions": [
                {"id": "private-active-id", "billing_cycle_anchor_timestamp": "2026-12-03T00:00:00Z"},
                {"id": "private-cancelled-id", "end_timestamp": "2026-10-01T00:00:00Z"},
            ],
        },
    })
    assert result["status"] == "PASS_READ"
    assert result["covered"] is True
    assert result["subscription_count"] == 2
    assert result["active_subscription_count"] == 1
    assert result["cancelled_subscription_count"] == 1
    assert result["subscription_identifiers_exported"] is False
    assert result["subscription_timestamps_exported"] is False
    assert "private-active-id" not in repr(result)
    assert "2026-12-03" not in repr(result)
    assert "Free/Paid account plan" in result["interpretation"]


def test_billable_usage_v1_aggregates_costs_by_currency_without_pii() -> None:
    result = summarize_billable_usage_v1({
        "success": True,
        "result": [
            {
                "ServiceFamilyName": "Workers AI",
                "ServiceName": "Workers AI Neurons",
                "BillingCurrency": "USD",
                "BilledCost": 0,
                "EffectiveCost": 0,
                "BillingAccountId": "private-account-id",
                "BillingAccountName": "private account name",
                "SubscriptionId": "private-subscription",
            },
            {
                "ServiceFamilyName": "Workers",
                "ServiceName": "Workers Requests",
                "BillingCurrency": "USD",
                "BilledCost": 0.25,
                "EffectiveCost": 0.20,
                "BillingAccountId": "private-account-id",
            },
        ],
    })
    assert result["status"] == "PASS_READ_CURRENT_BILLING_PERIOD_ROWS"
    assert result["scope"] == "CURRENT_BILLING_PERIOD_USAGE_BASED_CHARGES_ONLY"
    assert result["fixed_fee_subscriptions_included"] is False
    assert result["record_count"] == 2
    assert result["billed_cost_by_currency"] == {"USD": 0.25}
    assert result["effective_cost_by_currency"] == {"USD": 0.20}
    assert result["all_billed_cost_records_zero"] is False
    assert result["workers_ai_cost_status"] == "PASS_READ"
    assert result["workers_ai_billed_cost_by_currency"] == {"USD": 0.0}
    for private_value in ("private-account-id", "private account name", "private-subscription"):
        assert private_value not in repr(result)


def test_billable_usage_v1_zero_cost_rows_are_explicit_but_not_account_plan_proof() -> None:
    result = summarize_billable_usage_v1({
        "success": True,
        "result": [{
            "ServiceFamilyName": "Workers AI",
            "ServiceName": "Workers AI Neurons",
            "BillingCurrency": "USD",
            "BilledCost": 0,
            "EffectiveCost": 0,
        }],
    })
    assert result["status"] == "PASS_READ_CURRENT_BILLING_PERIOD_ROWS"
    assert result["all_billed_cost_records_zero"] is True
    assert result["workers_ai_billed_cost_by_currency"] == {"USD": 0.0}
    assert "does not by itself prove a Free account plan" in result["interpretation"]


def test_billable_usage_v1_empty_rows_are_not_zero_usage_or_cost() -> None:
    result = summarize_billable_usage_v1({"success": True, "result": []})
    assert result["status"] == "NO_ROWS_RETURNED_NOT_ZERO_USAGE_OR_COST"
    assert result["all_billed_cost_records_zero"] == "not_returned"
    assert result["billed_cost_by_currency"] == {}


def test_billable_usage_v1_missing_coverage_or_bad_response_fails_closed() -> None:
    assert summarize_billable_usage_v1(None)["status"] == "UNVERIFIED_BILLABLE_USAGE_V1_RESPONSE"
    assert summarize_billable_usage_v1({"success": True, "result": {}})["status"] == "UNVERIFIED_BILLABLE_USAGE_V1_RESULT_SHAPE"
    assert summarize_billable_usage_v1_info({"success": True, "result": {"subscriptions": []}})["status"] == "PARTIAL_UNVERIFIED_BILLABLE_USAGE_V1_INFO"
