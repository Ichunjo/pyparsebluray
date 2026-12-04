"""https://github.com/lw/BluRay/wiki/MPLS"""

from dataclasses import dataclass
from typing import BinaryIO, Self

from .._reader import BinaryReader
from .app_info_playlist import AppInfoPlaylist
from .extension_data import ExtensionData
from .movie_playlist import MoviePlaylist
from .playlist import Playlist
from .playlist_mark import PlaylistMarks

__all__ = ["Mpls"]


@dataclass(frozen=True, slots=True, kw_only=True)
class Mpls:
    """
    https://github.com/lw/BluRay/wiki/MPLS

    A whole Movie PlayList file.
    """

    movie_playlist: MoviePlaylist
    app_info_playlist: AppInfoPlaylist
    playlist: Playlist
    playlist_marks: PlaylistMarks
    extension_data: ExtensionData | None
    """``None`` when the file has no ExtensionData (its start address is 0)."""

    @classmethod
    def parse(cls, stream: BinaryIO) -> Self:
        """Parse the whole file. The stream is read from offset 0, wherever it is now."""
        stream.seek(0)
        reader = BinaryReader(stream)

        movie_playlist = MoviePlaylist.parse(reader)
        # The AppInfoPlayList follows the header directly.
        app_info_playlist = AppInfoPlaylist.parse(reader)

        reader.seek(movie_playlist.playlist_start_address)
        playlist = Playlist.parse(reader)

        reader.seek(movie_playlist.playlist_mark_start_address)
        playlist_marks = PlaylistMarks.parse(reader)

        extension_data: ExtensionData | None = None
        if movie_playlist.extension_data_start_address != 0:
            reader.seek(movie_playlist.extension_data_start_address)
            extension_data = ExtensionData.parse(reader)

        return cls(
            movie_playlist=movie_playlist,
            app_info_playlist=app_info_playlist,
            playlist=playlist,
            playlist_marks=playlist_marks,
            extension_data=extension_data,
        )
