from __future__ import annotations

"""Test-only, server-session CAPTCHA diagnostics. Never exposed to Production Auth."""

import json
import secrets
import time

import streamlit as st

from g2_captcha_probe import (
    G2CaptchaProbeError,
    TEST_PROJECT_URL,
    run_test_captcha_probe,
    validate_test_probe_target,
)
from supabase_streamlit_auth import (
    _AUTH_CAPTCHA_COMPONENT,
    _secret,
    get_supabase_config,
)


def _record_probe(case: str, token: str, expected_outcome: str, *, url: str, key: str) -> dict:
    try:
        result = run_test_captcha_probe(
            case,
            token,
            supabase_url=url,
            publishable_key=key,
        )
        outcome = str(result.get("outcome") or "NOT_PROVEN")
        record = {
            **result,
            "expected_outcome": expected_outcome,
            "acceptance": "PASS" if outcome == expected_outcome else "NOT_PROVEN",
        }
    except G2CaptchaProbeError:
        record = {
            "schema": "ai-council-g2-captcha-probe/v1",
            "case": case,
            "target": "isolated-test-project",
            "outcome": "SAFE_PRECHECK_OR_NETWORK_BLOCK",
            "expected_outcome": expected_outcome,
            "acceptance": "NOT_PROVEN",
            "raw_response_exported": False,
            "captcha_token_exported": False,
            "credentials_exported": False,
        }
    records = st.session_state.setdefault("_g2_captcha_probe_records", [])
    records.append(record)
    return record


def _rotate_widget() -> None:
    generation = int(st.session_state.get("_g2_probe_generation", 0) or 0)
    st.session_state["_g2_probe_generation"] = generation + 1
    st.session_state.pop("_g2_probe_current_token", None)
    st.session_state.pop("_g2_probe_current_token_at", None)
    st.rerun()


st.title("G2 — اختبار CAPTCHA المعزول")
st.caption(
    "صفحة اختبار مخصصة لمشروع Supabase Test فقط. لا تُنشئ حسابًا أو جلسة، "
    "ولا تحفظ رمز CAPTCHA أو كلمات مرور في ملف أو سجل."
)

supabase_url, publishable_key, auth_enabled = get_supabase_config(st)
if not auth_enabled or str(supabase_url or "").strip().rstrip("/") != TEST_PROJECT_URL:
    st.error("تم إيقاف الصفحة: هذه الأداة لا تعمل إلا عند ربط التطبيق بمشروع G2 الاختباري المسموح.")
    st.stop()

try:
    validate_test_probe_target(supabase_url, publishable_key)
except G2CaptchaProbeError:
    st.error("تم إيقاف الصفحة: لم يتطابق مشروع Test أو بصمة المفتاح العام المسموح بها.")
    st.stop()

site_key = _secret(st, "SUPABASE_AUTH_CAPTCHA_SITE_KEY")
if not site_key:
    st.error("إعداد CAPTCHA العام غير موجود في هذا التطبيق الاختباري. لم يتم إرسال أي طلب.")
    st.stop()
if len(site_key) > 255 or any(character.isspace() for character in site_key):
    st.error("تنسيق إعداد CAPTCHA العام غير صالح. لم يتم إرسال أي طلب.")
    st.stop()

generation = int(st.session_state.get("_g2_probe_generation", 0) or 0)
try:
    widget_result = _AUTH_CAPTCHA_COMPONENT(
        data={"site_key": site_key, "generation": generation},
        default={"token": "", "generation": generation, "status": "loading"},
        on_token_change=lambda: None,
        on_generation_change=lambda: None,
        on_status_change=lambda: None,
        key="_g2_turnstile_diagnostics_widget",
    )
except Exception:
    st.error("تعذّر تشغيل مكوّن Turnstile في صفحة الاختبار. لم يتم إرسال أي طلب.")
    st.stop()

if isinstance(widget_result, dict):
    widget_token = widget_result.get("token", "")
    widget_generation = widget_result.get("generation")
    widget_status = widget_result.get("status", "loading")
else:
    widget_token = getattr(widget_result, "token", "")
    widget_generation = getattr(widget_result, "generation", None)
    widget_status = getattr(widget_result, "status", "loading")

if (
    widget_generation == generation
    and isinstance(widget_token, str)
    and widget_token
    and len(widget_token) <= 2048
):
    previous_token = st.session_state.get("_g2_probe_current_token")
    if widget_token != previous_token:
        st.session_state["_g2_probe_current_token"] = widget_token
        st.session_state["_g2_probe_current_token_at"] = time.time()

current_token = st.session_state.get("_g2_probe_current_token", "")
captured_at = float(st.session_state.get("_g2_probe_current_token_at", 0) or 0)
has_current_token = isinstance(current_token, str) and bool(current_token)
if widget_status == "verified" and has_current_token:
    st.success("تم الحصول على رمز تحدٍّ. الرمز مخفي ومحفوظ مؤقتًا في ذاكرة جلسة الخادم فقط.")
elif widget_status == "expired":
    st.warning("انتهت صلاحية التحدي الظاهر. الرمز المحفوظ لاختبار الانتهاء يبقى في ذاكرة الجلسة حتى إرساله أو إغلاق الجلسة.")
else:
    st.info("أكمل تحدي Turnstile للحصول على رمز مؤقت لاختبار الانتهاء أو إعادة الاستخدام.")

st.divider()
st.subheader("1. رفض رمز غير صالح")
st.caption(
    "ينشئ الاختبار قيمة عشوائية غير صالحة لكنها تمر من فحص التنسيق المحلي، "
    "ثم يرسل طلبًا واحدًا إلى Supabase Test."
)
if st.button("تنفيذ اختبار الرمز غير الصالح", key="g2_probe_invalid"):
    invalid_token = "g2-intentionally-invalid-" + secrets.token_urlsafe(24)
    record = _record_probe(
        "invalid-token",
        invalid_token,
        "CAPTCHA_REJECTED",
        url=supabase_url,
        key=publishable_key,
    )
    if record.get("acceptance") == "PASS":
        st.success("PASS: رفض Supabase الرمز غير الصالح.")
    else:
        st.warning("NOT PROVEN: لم تظهر نتيجة رفض CAPTCHA المتوقعة. لا تعِد الاختبار تلقائيًا.")

st.divider()
st.subheader("2. رفض الرمز بعد انتهاء صلاحيته")
st.caption(
    "احصل على رمز جديد واضغط حفظ الرمز. اتركه دون استخدام أكثر من 310 ثوانٍ، "
    "ثم أرسل الرمز المحفوظ. لا يحتاج الاختبار إلى لصق الرمز أو عرضه."
)
if st.button(
    "حفظ التحدي الحالي لاختبار الانتهاء",
    key="g2_probe_save_expiry",
    disabled=not has_current_token,
):
    st.session_state["_g2_probe_expiry_token"] = current_token
    st.session_state["_g2_probe_expiry_at"] = captured_at
    st.success("تم حفظ الرمز مؤقتًا في ذاكرة جلسة الخادم. لا يظهر الرمز على الشاشة.")

expiry_token = st.session_state.get("_g2_probe_expiry_token", "")
expiry_at = float(st.session_state.get("_g2_probe_expiry_at", 0) or 0)
if expiry_token and expiry_at:
    expiry_elapsed = max(0, int(time.time() - expiry_at))
    expiry_remaining = max(0, 310 - expiry_elapsed)
    if expiry_remaining:
        st.caption(f"الوقت المتبقي قبل السماح بالاختبار: {expiry_remaining} ثانية.")
    else:
        st.caption("انقضت 310 ثوانٍ منذ حفظ الرمز.")
    if st.button(
        "إرسال الرمز بعد انتهاء صلاحيته",
        key="g2_probe_expired",
        disabled=expiry_remaining > 0,
    ):
        record = _record_probe(
            "expired-token",
            expiry_token,
            "CAPTCHA_REJECTED",
            url=supabase_url,
            key=publishable_key,
        )
        record["token_age_seconds"] = max(0, int(time.time() - expiry_at))
        st.session_state.pop("_g2_probe_expiry_token", None)
        st.session_state.pop("_g2_probe_expiry_at", None)
        if record.get("acceptance") == "PASS":
            st.success("PASS: رفض Supabase الرمز الذي احتُفظ به بعد انتهاء مدة صلاحيته.")
        else:
            st.warning("NOT PROVEN: لم تظهر نتيجة رفض CAPTCHA المتوقعة.")
        _rotate_widget()

st.divider()
st.subheader("3. رفض إعادة استخدام الرمز نفسه")
st.caption(
    "احصل على رمز جديد ثم اضغط الاستهلاك الأول. يستخدم الاختبار بريدًا عشوائيًا "
    "على نطاق .invalid وكلمة مرور عشوائية؛ لذلك يجب أن تنتهي المحاولة الأولى "
    "برفض بيانات الاعتماد بعد قبول CAPTCHA، لا بإنشاء جلسة."
)
if st.button(
    "الاستهلاك الأول للرمز — تجهيز اختبار إعادة الاستخدام",
    key="g2_probe_replay_first",
    disabled=not has_current_token or bool(st.session_state.get("_g2_probe_replay_token")),
):
    replay_token = current_token
    first = _record_probe(
        "replay-first",
        replay_token,
        "CAPTCHA_ACCEPTED_CREDENTIALS_REJECTED",
        url=supabase_url,
        key=publishable_key,
    )
    if first.get("acceptance") == "PASS":
        st.session_state["_g2_probe_replay_token"] = replay_token
        st.session_state["_g2_probe_replay_first_at"] = time.time()
        st.success("PASS للمرحلة الأولى: قُبل CAPTCHA ثم رُفضت بيانات الاعتماد الوهمية. انتظر 6 ثوانٍ على الأقل قبل إعادة الاستخدام.")
    else:
        st.warning("NOT PROVEN: لم يثبت أن المحاولة الأولى استهلكت رمز CAPTCHA. احصل على تحدٍّ جديد ولا تحاول إعادة هذا الرمز.")
    _rotate_widget()

replay_token = st.session_state.get("_g2_probe_replay_token", "")
replay_first_at = float(st.session_state.get("_g2_probe_replay_first_at", 0) or 0)
if replay_token and replay_first_at:
    replay_elapsed = max(0, int(time.time() - replay_first_at))
    replay_remaining = max(0, 6 - replay_elapsed)
    st.warning("يوجد رمز مستهلك محفوظ مؤقتًا لمحاولة إعادة الاستخدام. انتظر 6 ثوانٍ على الأقل بعد الاستهلاك الأول.")
    if replay_remaining:
        st.caption(f"الوقت المتبقي قبل إعادة الاستخدام: {replay_remaining} ثانية. أعد تحميل الصفحة بعد مرور الوقت لتحديث الزر؛ الرمز يبقى مؤقتًا في جلسة الخادم.")
    else:
        if st.button("إعادة إرسال الرمز نفسه مرة واحدة", key="g2_probe_replay_second"):
            record = _record_probe(
                "replay-second",
                replay_token,
                "CAPTCHA_REJECTED",
                url=supabase_url,
                key=publishable_key,
            )
            record["replay_delay_seconds"] = replay_elapsed
            st.session_state.pop("_g2_probe_replay_token", None)
            st.session_state.pop("_g2_probe_replay_first_at", None)
            if record.get("acceptance") == "PASS":
                st.success("PASS: رفض Supabase إعادة استخدام الرمز المستهلك.")
            else:
                st.warning("NOT PROVEN: لم يثبت رفض إعادة استخدام الرمز.")
            st.rerun()

st.divider()
st.subheader("سجل نتائج الاختبار — دون رموز أو بيانات اعتماد")
records = st.session_state.get("_g2_captcha_probe_records", [])
if records:
    st.dataframe(
        [
            {
                "case": row.get("case"),
                "outcome": row.get("outcome"),
                "http_status": row.get("http_status"),
                "error_code": row.get("error_code"),
                "request_id": row.get("request_id"),
                "acceptance": row.get("acceptance"),
            }
            for row in records
        ],
        use_container_width=True,
        hide_index=True,
    )
    report = {
        "schema": "ai-council-g2-captcha-probe-report/v1",
        "target": "isolated-test-project",
        "results": records,
        "contains_tokens": False,
        "contains_credentials": False,
        "contains_raw_provider_responses": False,
        "creates_auth_users": False,
        "creates_application_data": False,
        "provider_api_calls": 0,
    }
    st.download_button(
        "تنزيل تقرير الأدلة المنقّح",
        data=json.dumps(report, ensure_ascii=False, indent=2),
        file_name="AI_COUNCIL_G2_CAPTCHA_NEGATIVE_EVIDENCE.json",
        mime="application/json",
        key="g2_captcha_probe_report_download",
    )
else:
    st.caption("لم يُنفذ أي اختبار حتى الآن.")

st.caption(
    "حماية: هذه الصفحة لا تقبل عنوان Production، ولا تنفذ التسجيل أو الاستعادة، "
    "ولا ترسل أي طلب إلى مزود نموذج. كل رمز يبقى مؤقتًا في ذاكرة جلسة الاختبار."
)
