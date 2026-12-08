"""Home next-run panel source checks (the scheduled-fire "Starting" phase)."""

from __future__ import annotations

from pathlib import Path

APP_JS = Path(__file__).resolve().parents[1] / "static" / "app.js"


def _render_upcoming_source() -> str:
    source = APP_JS.read_text(encoding="utf-8")
    return source.split("function renderUpcoming()", 1)[1].split("\nfunction ", 1)[0]


def test_render_upcoming_shows_starting_phase_for_scheduled_fires() -> None:
    source = _render_upcoming_source()
    assert 'runPhase === "starting"' in source
    assert 'statusEl.textContent = "Starting"' in source
    # "Starting" owns the panel until PTT keys: it is not Running-with-elapsed
    # and it must be checked before the mid-bulletin wait phases.
    assert source.index('runPhase === "starting"') < source.index('runPhase === "channel_busy"')
    starting_branch = source.split('runPhase === "starting"', 1)[1].split(
        'runPhase === "channel_busy"', 1
    )[0]
    assert "formatSegmentElapsed" not in starting_branch


def test_render_upcoming_running_shows_elapsed_and_total() -> None:
    source = _render_upcoming_source()
    # The running branch (past "clear_window" phase) should use libraryProgressLabel
    # so that TTS/audio announcements display elapsed/total while Newsline shows elapsed-only.
    assert "libraryProgressLabel" in source
    running_branch = source.split('statusEl.textContent = "Running"', 1)[1].split(
        'setUpcomingNote(upcoming.note || "");', 1
    )[0]
    assert "libraryProgressLabel(played, upcoming.play_seconds)" in running_branch