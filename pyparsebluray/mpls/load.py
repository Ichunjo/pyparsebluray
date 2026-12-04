"""
Public loading functions.

``load_mpls`` reads a whole file.
The other functions read one object from the current position of ``mpls``,
then leave the stream right after that object.
"""

from os import PathLike
from pathlib import Path
from typing import BinaryIO

from .._reader import BinaryReader
from .app_info_playlist import AppInfoPlaylist
from .extension_data import ExtensionData
from .movie_playlist import MoviePlaylist
from .mpls_file import Mpls
from .playlist import Playlist
from .playlist_mark import PlaylistMarks

__all__ = [
    "load_app_info_playlist",
    "load_extention_data",
    "load_movie_playlist",
    "load_mpls",
    "load_playlist",
    "load_playlist_mark",
]


def load_mpls(file: str | PathLike[str] | BinaryIO) -> Mpls:
    """
    Load a whole mpls file.

    ``file`` is either a path, or a binary stream opened by the caller.
    A stream is read from offset 0 and is not closed.
    """
    if isinstance(file, (str, PathLike)):
        with Path(file).open("rb") as stream:
            return Mpls.parse(stream)

    return Mpls.parse(file)


def load_movie_playlist(mpls: BinaryIO) -> MoviePlaylist:
    """Load the MPLS header. The stream must be at offset 0."""
    return MoviePlaylist.parse(BinaryReader(mpls))


def load_app_info_playlist(mpls: BinaryIO) -> AppInfoPlaylist:
    """Load the AppInfoPlayList. It starts right after the header (offset 40)."""
    return AppInfoPlaylist.parse(BinaryReader(mpls))


def load_playlist(mpls: BinaryIO) -> Playlist:
    """Load the PlayList. Seek to ``MoviePlaylist.playlist_start_address`` first."""
    return Playlist.parse(BinaryReader(mpls))


def load_playlist_mark(mpls: BinaryIO) -> PlaylistMarks:
    """Load the PlayListMark. Seek to ``MoviePlaylist.playlist_mark_start_address`` first."""
    return PlaylistMarks.parse(BinaryReader(mpls))


def load_extention_data(mpls: BinaryIO) -> ExtensionData:
    """
    Load the ExtensionData. Seek to ``MoviePlaylist.extension_data_start_address`` first,
    and only if it is not 0.
    """
    return ExtensionData.parse(BinaryReader(mpls))
