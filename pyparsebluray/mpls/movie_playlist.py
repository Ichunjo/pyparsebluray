"""https://github.com/lw/BluRay/wiki/MPLS"""

from dataclasses import dataclass
from typing import Self

from .._reader import BinaryReader
from ..exceptions import PyParseBlurayError

__all__ = ["MoviePlaylist"]


@dataclass(frozen=True, slots=True, kw_only=True)
class MoviePlaylist:
    """
    https://github.com/lw/BluRay/wiki/MPLS

    Header of a Movie PlayList file. The addresses are absolute offsets in the file.
    """

    type_indicator: str
    version_number: str
    playlist_start_address: int
    playlist_mark_start_address: int
    extension_data_start_address: int
    """Zero if the file has no ExtensionData."""

    @classmethod
    def parse(cls, reader: BinaryReader) -> Self:
        if reader.tell() != 0:
            raise PyParseBlurayError("MoviePlaylist: the reader must be at the start of the mpls file")

        type_indicator = reader.ascii(4)

        if type_indicator != "MPLS":
            raise PyParseBlurayError(f"MoviePlaylist: not an mpls file (type indicator is {type_indicator!r})")

        version_number = reader.ascii(4)
        playlist_start_address = reader.u32()
        playlist_mark_start_address = reader.u32()
        extension_data_start_address = reader.u32()
        reader.skip(20)  # 160 bits - reserved

        return cls(
            type_indicator=type_indicator,
            version_number=version_number,
            playlist_start_address=playlist_start_address,
            playlist_mark_start_address=playlist_mark_start_address,
            extension_data_start_address=extension_data_start_address,
        )
