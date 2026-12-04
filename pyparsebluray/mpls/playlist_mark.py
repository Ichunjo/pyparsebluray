"""https://github.com/lw/BluRay/wiki/PlayListMark"""

from dataclasses import dataclass
from typing import NamedTuple, Self

from .._reader import BinaryReader

__all__ = ["PlaylistMark", "PlaylistMarks"]


class PlaylistMark(NamedTuple):
    """
    https://github.com/lw/BluRay/wiki/PlayListMark

    ``mark_timestamp`` and ``duration`` are in 45 kHz ticks.
    """

    mark_type: int
    ref_to_play_item_id: int
    mark_timestamp: int
    entry_espid: int
    duration: int


@dataclass(frozen=True, slots=True, kw_only=True)
class PlaylistMarks:
    """https://github.com/lw/BluRay/wiki/PlayListMark"""

    length: int
    nb_playlist_marks: int
    playlist_marks: list[PlaylistMark]

    @classmethod
    def parse(cls, reader: BinaryReader) -> Self:
        with reader.sized_object(4) as length:
            nb_playlist_marks = reader.u16()
            playlist_marks: list[PlaylistMark] = []

            for _ in range(nb_playlist_marks):
                reader.skip(1)  # 8 bits - reserved
                mark_type = reader.u8()
                ref_to_play_item_id = reader.u16()
                mark_timestamp = reader.u32()
                entry_espid = reader.u16()
                duration = reader.u32()
                playlist_marks.append(
                    PlaylistMark(mark_type, ref_to_play_item_id, mark_timestamp, entry_espid, duration)
                )

        return cls(length=length, nb_playlist_marks=nb_playlist_marks, playlist_marks=playlist_marks)
