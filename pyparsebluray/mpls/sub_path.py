"""https://github.com/lw/BluRay/wiki/SubPath"""

from dataclasses import dataclass
from typing import NamedTuple, Self

from .._reader import BinaryReader

__all__ = ["SUB_PATH_TYPE", "MultiClipEntry", "SubPath", "SubPlayItem"]


SUB_PATH_TYPE: dict[int, str] = {
    0x02: "Primary audio presentation path of the Browsable slideshow",
    0x03: "Interactive Graphics presentation menu",
    0x04: "Text subtitle presentation path",
    0x05: "Out-of-mux and Synchronous type of one or more elementary streams path",
    0x06: "Out-of-mux and Asynchronous type of PIP presentation path",
    0x07: "In-mux and Synchronous type of PIP presentation path",
    0x08: "Stereoscopic video",
    0x09: "Stereoscopic IG Menu",
    0x0A: "Dolby Vision Enhancement Layer",
}


class MultiClipEntry(NamedTuple):
    """https://github.com/lw/BluRay/wiki/SubPlayItem"""

    clip_information_filename: str
    clip_codec_identifier: str
    ref_to_stcid: int


@dataclass(frozen=True, slots=True, kw_only=True)
class SubPlayItem:
    """
    https://github.com/lw/BluRay/wiki/SubPlayItem

    ``intime``, ``outtime`` and ``sync_start_pts`` are in 45 kHz ticks.
    """

    length: int
    clip_information_filename: str
    clip_codec_identifier: str
    misc_flags_1: int
    """Raw 32-bit field holding ``connection_condition`` and ``is_multi_clip_entries``."""
    connection_condition: int
    is_multi_clip_entries: bool
    ref_to_stcid: int
    intime: int
    outtime: int
    sync_play_item_id: int
    sync_start_pts: int
    nb_multi_clip_entries: int | None
    """Total number of clips, including this SubPlayItem's own clip. Only set for multi-clip items."""
    multi_clip_entries: list[MultiClipEntry]
    """The other clips (``nb_multi_clip_entries - 1`` items). The first clip is the one above, so it is not here."""

    @classmethod
    def parse(cls, reader: BinaryReader) -> Self:
        with reader.sized_object(2) as length:
            clip_information_filename = reader.ascii(5)
            clip_codec_identifier = reader.ascii(4)

            misc_flags_1 = reader.u32()  # 27 bits reserved, 4 bits ConnectionCondition, 1 bit IsMultiClipEntries
            connection_condition = (misc_flags_1 >> 1) & 0x0F
            is_multi_clip_entries = bool(misc_flags_1 & 0x01)

            ref_to_stcid = reader.u8()
            intime = reader.u32()
            outtime = reader.u32()
            sync_play_item_id = reader.u16()
            sync_start_pts = reader.u32()

            nb_multi_clip_entries: int | None = None
            multi_clip_entries: list[MultiClipEntry] = []

            if is_multi_clip_entries:
                nb_multi_clip_entries = reader.u8()
                reader.skip(1)  # 8 bits - reserved

                # Like PlayItem angles: the first clip is the one read above.
                multi_clip_entries.extend(
                    MultiClipEntry(reader.ascii(5), reader.ascii(4), reader.u8())
                    for _ in range(max(nb_multi_clip_entries - 1, 0))
                )

        return cls(
            length=length,
            clip_information_filename=clip_information_filename,
            clip_codec_identifier=clip_codec_identifier,
            misc_flags_1=misc_flags_1,
            connection_condition=connection_condition,
            is_multi_clip_entries=is_multi_clip_entries,
            ref_to_stcid=ref_to_stcid,
            intime=intime,
            outtime=outtime,
            sync_play_item_id=sync_play_item_id,
            sync_start_pts=sync_start_pts,
            nb_multi_clip_entries=nb_multi_clip_entries,
            multi_clip_entries=multi_clip_entries,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class SubPath:
    """https://github.com/lw/BluRay/wiki/SubPath"""

    length: int
    sub_path_type: int
    misc_flags_1: int
    """Raw 16-bit field holding ``is_repeat_sub_path``."""
    is_repeat_sub_path: bool
    nb_sub_play_items: int
    sub_play_items: list[SubPlayItem]

    @classmethod
    def parse(cls, reader: BinaryReader) -> Self:
        with reader.sized_object(4) as length:
            reader.skip(1)  # 8 bits - reserved
            sub_path_type = reader.u8()
            misc_flags_1 = reader.u16()  # 15 bits reserved, 1 bit IsRepeatSubPath
            reader.skip(1)  # 8 bits - reserved
            nb_sub_play_items = reader.u8()
            sub_play_items = [SubPlayItem.parse(reader) for _ in range(nb_sub_play_items)]

        return cls(
            length=length,
            sub_path_type=sub_path_type,
            misc_flags_1=misc_flags_1,
            is_repeat_sub_path=bool(misc_flags_1 & 0x01),
            nb_sub_play_items=nb_sub_play_items,
            sub_play_items=sub_play_items,
        )
