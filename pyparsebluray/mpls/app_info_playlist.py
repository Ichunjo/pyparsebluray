"""https://github.com/lw/BluRay/wiki/AppInfoPlayList"""

from dataclasses import dataclass
from typing import Self

from .._reader import BinaryReader
from .uo_mask_table import UOMaskTable

__all__ = ["AppInfoPlaylist"]


@dataclass(frozen=True, slots=True, kw_only=True)
class AppInfoPlaylist:
    """https://github.com/lw/BluRay/wiki/AppInfoPlayList"""

    length: int
    playback_type: int
    playback_count: int | None
    """Only set when ``playback_type`` is 0x02 or 0x03."""
    uo_mask_table: UOMaskTable
    misc_flags: int
    """Raw 16-bit field holding the flags below."""
    random_access_flag: bool
    audio_mix_flag: bool
    lossless_bypass_flag: bool
    mvc_base_view_r_flag: bool
    sdr_conversion_notification_flag: bool

    @classmethod
    def parse(cls, reader: BinaryReader) -> Self:
        with reader.sized_object(4) as length:
            reader.skip(1)  # 8 bits - reserved
            playback_type = reader.u8()

            if playback_type in {0x02, 0x03}:
                playback_count = reader.u16()
            else:
                playback_count = None
                reader.skip(2)  # 16 bits - reserved

            uo_mask_table = UOMaskTable(reader.u64())
            misc_flags = reader.u16()

        return cls(
            length=length,
            playback_type=playback_type,
            playback_count=playback_count,
            uo_mask_table=uo_mask_table,
            misc_flags=misc_flags,
            random_access_flag=bool(misc_flags & 0x8000),
            audio_mix_flag=bool(misc_flags & 0x4000),
            lossless_bypass_flag=bool(misc_flags & 0x2000),
            mvc_base_view_r_flag=bool(misc_flags & 0x1000),
            sdr_conversion_notification_flag=bool(misc_flags & 0x0800),
        )
