"""https://github.com/lw/BluRay/wiki/PlayList"""

from dataclasses import dataclass
from typing import Self

from .._reader import BinaryReader
from .play_item import PlayItem
from .sub_path import SubPath

__all__ = ["Playlist"]


@dataclass(frozen=True, slots=True, kw_only=True)
class Playlist:
    """https://github.com/lw/BluRay/wiki/PlayList"""

    length: int
    nb_play_items: int
    nb_sub_paths: int
    play_items: list[PlayItem]
    sub_paths: list[SubPath]

    @classmethod
    def parse(cls, reader: BinaryReader) -> Self:
        with reader.sized_object(4) as length:
            reader.skip(2)  # 16 bits - reserved
            nb_play_items = reader.u16()
            nb_sub_paths = reader.u16()
            play_items = [PlayItem.parse(reader) for _ in range(nb_play_items)]
            sub_paths = [SubPath.parse(reader) for _ in range(nb_sub_paths)]

        return cls(
            length=length,
            nb_play_items=nb_play_items,
            nb_sub_paths=nb_sub_paths,
            play_items=play_items,
            sub_paths=sub_paths,
        )
