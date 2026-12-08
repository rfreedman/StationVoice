from __future__ import annotations

import sys
import types
from collections.abc import Iterator
from pathlib import Path

import numpy as np

from app.audio import PcmChunk, silence_chunk
from app.playback import play_chunks


def test_app_code_uses_runtime_playback_lookup() -> None:
    """app/ must not capture ``play_chunks`` at import time.

    Consumers that do ``from app.playback import play_chunks`` keep a local
    binding that the autouse ``mock_playback`` fixture in conftest.py cannot
    reach, so playback would hit real audio hardware. app/ code must look up
    ``app.playback.play_chunks`` at call time instead. This file's own direct
    import is fine — it tests the real implementation against a fake sounddevice.
    """
    app_dir = Path(__file__).resolve().parent.parent / "app"
    offenders = [
        str(path)
        for path in app_dir.rglob("*.py")
        if "from app.playback import" in path.read_text()
    ]
    assert offenders == []


import pytest
def test_play_chunks_drains_generator_before_opening_stream(monkeypatch: pytest.MonkeyPatch) -> None:
    events: list[str] = []

    def generate() -> Iterator[PcmChunk]:
        events.append("speech1")
        yield PcmChunk(pcm_int16=b"\x00\x00", sample_rate=22050)
        events.append("pause")
        yield silence_chunk(0.5, 22050)
        events.append("speech2")
        yield PcmChunk(pcm_int16=b"\x00\x00", sample_rate=22050)

    class FakeStream:
        def __init__(self, **kwargs: object) -> None:
            _ = kwargs
            events.append("stream_open")

        def start(self) -> None:
            events.append("stream_start")

        def write(self, samples: np.ndarray) -> None:
            _ = samples
            events.append("write")

        def stop(self) -> None:
            events.append("stream_stop")

        def close(self) -> None:
            events.append("stream_close")

    fake_sd = types.ModuleType("sounddevice")
    setattr(fake_sd, "OutputStream", FakeStream)
    monkeypatch.setitem(sys.modules, "sounddevice", fake_sd)
    play_chunks(generate())
    assert events[:5] == ["speech1", "pause", "speech2", "stream_open", "stream_start"]
    assert events.count("write") == 3
