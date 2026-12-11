"""Resolve CM119 HID paths to PortAudio indices for dual-DRA bench tests."""

from __future__ import annotations

import logging
from dataclasses import dataclass

from app.cm119 import HidDeviceEntry, HidModule

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class DraBenchPair:
    """One DRA-36M: HID entry from enumerate + matching PortAudio output index."""

    hid_entry: HidDeviceEntry
    audio_index: int
    label: str

    @property
    def hid_path_hex(self) -> str:
        path = self.hid_entry.get("path")
        return path.hex() if path else ""


class BenchPairingError(RuntimeError):
    """HID/audio count mismatch or fewer adapters than required."""


def resolve_bench_dra_pairs(hid: HidModule, *, min_pairs: int = 2) -> list[DraBenchPair]:
    """Pair each CM119 HID with a DRA USB audio device (same logic as ``DraRadio.from_config``).

    Ignores ``DRA_HID_PATH`` (dual bench needs every CM119). Warns if that env is set.
    """
    from app.cm119 import list_cm119_hid_entries
    from app.config import DRA_HID_PATH_BYTES
    from app.dra_portaudio import resolve_dra_audio_indices

    if DRA_HID_PATH_BYTES is not None:
        log.warning(
            "DRA_HID_PATH is set (%s); dual bench uses all CM119 HID paths. "
            + "Unset it for production with two DRAs.",
            DRA_HID_PATH_BYTES.hex(),
        )
        print(
            "WARNING: DRA_HID_PATH is set; dual bench ignores it and uses all CM119 paths.",
            flush=True,
        )

    entries = list_cm119_hid_entries(hid)
    try:
        audio_indices = resolve_dra_audio_indices()
    except RuntimeError as exc:
        raise BenchPairingError(str(exc)) from exc

    n_hid = len(entries)
    n_audio = len(audio_indices)
    if n_hid != n_audio:
        raise BenchPairingError(
            f"DRA HID count ({n_hid}) != PortAudio DRA device count ({n_audio}). "
            + f"Need {min_pairs} radio(s) with matching HID and audio "
            + f"({min_pairs} CM119 adapter, {min_pairs} USB audio device). "
            + "Unset DRA_HID_PATH; check udev/plugdev and fixed USB ports."
        )
    if n_hid < min_pairs:
        if min_pairs == 1:
            msg = f"Need at least {min_pairs} paired DRA; found {n_hid}."
        else:
            msg = (
                f"Need at least {min_pairs} paired DRA(s); found {n_hid}. "
                + "Plug both adapters into direct motherboard USB ports."
            )
        raise BenchPairingError(msg)

    pairs: list[DraBenchPair] = []
    for i, (entry, index) in enumerate(zip(entries, audio_indices, strict=True)):
        pairs.append(DraBenchPair(hid_entry=entry, audio_index=index, label=f"dra-{i + 1}"))
    return pairs
