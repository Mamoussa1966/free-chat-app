from __future__ import annotations

import supabase_streamlit_auth as auth_ui


class FakeStreamlit:
    def __init__(self):
        self.session_state = {}


def test_turnstile_component_uses_cloudflare_api_and_ephemeral_state_only():
    source = auth_ui._AUTH_CAPTCHA_COMPONENT_JS

    assert "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit" in source
    assert "sitekey: siteKey" in source
    assert 'publish("token", token)' in source
    assert '"expired-callback"' in source
    assert '"error-callback"' in source
    assert "localStorage" not in source
    assert "sessionStorage" not in source


def test_missing_public_site_key_keeps_auth_captcha_unconfigured(monkeypatch):
    st = FakeStreamlit()
    mounted = []

    monkeypatch.setattr(auth_ui, "_secret", lambda _st, _name: "")
    monkeypatch.setattr(auth_ui, "_AUTH_CAPTCHA_COMPONENT", lambda **kwargs: mounted.append(kwargs))

    token, enabled, status = auth_ui._render_auth_captcha(st)

    assert token == ""
    assert enabled is False
    assert status == "not_configured"
    assert mounted == []


def test_turnstile_token_is_accepted_only_for_current_reset_generation(monkeypatch):
    st = FakeStreamlit()
    monkeypatch.setattr(auth_ui, "_secret", lambda _st, _name: "public-site-key")
    calls = {"count": 0}

    def fake_component(**kwargs):
        calls["count"] += 1
        current_generation = kwargs["data"]["generation"]
        returned_generation = (
            current_generation if calls["count"] == 1 else current_generation - 1
        )
        return {
            "token": "one-use-turnstile-token",
            "generation": returned_generation,
            "status": "verified",
        }

    monkeypatch.setattr(auth_ui, "_AUTH_CAPTCHA_COMPONENT", fake_component)

    token, enabled, status = auth_ui._render_auth_captcha(st)

    assert enabled is True
    assert token == "one-use-turnstile-token"
    assert status == "verified"

    st.session_state[auth_ui._AUTH_CAPTCHA_RESET_GENERATION_KEY] = 2
    token, enabled, status = auth_ui._render_auth_captcha(st)

    assert enabled is True
    assert token == ""
    assert status == "verified"


def test_invalid_public_site_key_fails_closed_without_mounting(monkeypatch):
    st = FakeStreamlit()
    mounted = []
    monkeypatch.setattr(auth_ui, "_secret", lambda _st, _name: "invalid site key")
    monkeypatch.setattr(auth_ui, "_AUTH_CAPTCHA_COMPONENT", lambda **kwargs: mounted.append(kwargs))

    token, enabled, status = auth_ui._render_auth_captcha(st)

    assert token == ""
    assert enabled is True
    assert status == "configuration_error"
    assert mounted == []


def test_turnstile_component_rejects_token_above_cloudflare_limit(monkeypatch):
    st = FakeStreamlit()
    monkeypatch.setattr(auth_ui, "_secret", lambda _st, _name: "public-site-key")
    monkeypatch.setattr(
        auth_ui,
        "_AUTH_CAPTCHA_COMPONENT",
        lambda **kwargs: {
            "token": "x" * 2049,
            "generation": kwargs["data"]["generation"],
            "status": "verified",
        },
    )

    token, enabled, status = auth_ui._render_auth_captcha(st)

    assert token == ""
    assert enabled is True
    assert status == "verified"
