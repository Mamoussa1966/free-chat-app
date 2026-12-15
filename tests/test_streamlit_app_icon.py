from __future__ import annotations

import ast
import struct
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


def test_streamlit_page_favicon_uses_the_existing_council_brand_artwork():
    source = (REPOSITORY_ROOT / "app.py").read_text(encoding="utf-8")
    module = ast.parse(source, filename="app.py")
    config_calls = [
        node
        for node in ast.walk(module)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "st"
        and node.func.attr == "set_page_config"
    ]

    assert len(config_calls) == 1
    page_icon = next(
        keyword.value
        for keyword in config_calls[0].keywords
        if keyword.arg == "page_icon"
    )
    assert isinstance(page_icon, ast.Constant)
    assert page_icon.value == "ai_council_brand.png"
    initial_sidebar_state = next(
        keyword.value
        for keyword in config_calls[0].keywords
        if keyword.arg == "initial_sidebar_state"
    )
    assert isinstance(initial_sidebar_state, ast.Constant)
    assert initial_sidebar_state.value == "collapsed"

    logo = REPOSITORY_ROOT / page_icon.value
    assert logo.is_file()
    image_bytes = logo.read_bytes()
    assert image_bytes.startswith(b"\x89PNG\r\n\x1a\n")
    width, height = struct.unpack(">II", image_bytes[16:24])
    assert width >= 512
    assert height >= 512


def test_main_room_version_badge_uses_the_canonical_logo_and_android_release_version():
    main_source = (REPOSITORY_ROOT / "main.py").read_text(encoding="utf-8")

    main_module = ast.parse(main_source, filename="main.py")
    render_function = next(
        node for node in main_module.body
        if isinstance(node, ast.FunctionDef) and node.name == "_render_main_room_shell"
    )
    render_source = ast.get_source_segment(main_source, render_function) or ""
    assert "android_app_version = _load_android_app_version()" in render_source
    assert "ANDROID_APP_VERSION" not in main_source
    version_properties = {}
    for line in (REPOSITORY_ROOT / "android/version.properties").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.lstrip().startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            version_properties[key.strip()] = value.strip()
    assert len(version_properties["appVersionName"].split(".")) == 3
    assert all(part.isdigit() for part in version_properties["appVersionName"].split("."))
    assert int(version_properties["appVersionCode"]) > 0
    assert 'os.path.join(os.path.dirname(__file__), "ai_council_brand.png")' in main_source
    assert 'st.image(council_logo_path, width="stretch")' in main_source
    assert 'class="council-version-badge"' in main_source
    assert "الإصدار {android_app_version}" in render_source


def test_android_version_reader_observes_property_updates_between_renders(tmp_path, monkeypatch):
    import main

    android_dir = tmp_path / "android"
    android_dir.mkdir()
    version_path = android_dir / "version.properties"
    monkeypatch.setattr(main, "__file__", str(tmp_path / "main.py"))

    version_path.write_text("appVersionCode=24\nappVersionName=1.0.24\n", encoding="utf-8")
    assert main._load_android_app_version() == "1.0.24"

    version_path.write_text("appVersionCode=25\nappVersionName=1.0.25\n", encoding="utf-8")
    assert main._load_android_app_version() == "1.0.25"

def test_release_guard_only_allows_the_exact_branded_app_entrypoint():
    import build_release

    entrypoint = (REPOSITORY_ROOT / "app.py").read_text(encoding="utf-8")
    assert build_release._is_exact_approved_app_icon_entrypoint("app.py", entrypoint)
    assert not build_release._is_exact_approved_app_icon_entrypoint(
        "app.py", entrypoint.replace("AI Council — Free Cascade", "Changed title")
    )
    assert not build_release._is_exact_approved_app_icon_entrypoint("main.py", entrypoint)
    assert not build_release._is_exact_approved_app_icon_entrypoint(
        "app.py", entrypoint.replace('initial_sidebar_state="collapsed"', 'initial_sidebar_state="expanded"')
    )
