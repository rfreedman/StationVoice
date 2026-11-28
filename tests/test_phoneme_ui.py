"""Pronunciation edit: form scrolls into view on Edit; Save/Cancel restore scroll."""

from pathlib import Path

APP_JS = Path(__file__).resolve().parents[1] / "static" / "app.js"


def test_edit_scrolls_form_into_view_and_save_cancel_restore_position() -> None:
    source = APP_JS.read_text(encoding="utf-8")

    begin = source.split("function beginPhonemeEdit(index)", 1)[1].split("\nfunction ", 1)[0]
    assert "if (phonemeEditScrollY === null) phonemeEditScrollY = window.scrollY" in begin
    assert "scrollIntoView({ behavior: \"smooth\", block: \"start\" })" in begin
    assert "spelling.focus()" in begin

    restore = source.split("function restorePhonemeEditScroll()", 1)[1].split("\nfunction ", 1)[0]
    assert "window.scrollTo({ top: phonemeEditScrollY" in restore
    assert "phonemeEditScrollY = null" in restore

    save = source.split("function savePhonemeForm()", 1)[1].split("\nfunction ", 1)[0]
    assert "clearPhonemeForm();\n    restorePhonemeEditScroll();" in save

    cancel = source.split('getElementById("phoneme-cancel").addEventListener', 1)[1]
    assert "restorePhonemeEditScroll();" in cancel