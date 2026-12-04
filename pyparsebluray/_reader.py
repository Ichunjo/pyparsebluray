"""Big-endian binary reader shared by all parsers."""

from collections.abc import Generator
from contextlib import contextmanager
from typing import BinaryIO

from .exceptions import PyParseBlurayError

__all__ = ["BinaryReader"]


class BinaryReader:
    """
    Thin wrapper over a binary stream.

    It reads big-endian unsigned integers and ASCII strings.
    It also keeps a stack of object boundaries, so that a read never goes past the end of
    the object being parsed. See https://github.com/lw/BluRay/wiki/Conventions.
    """

    __slots__ = ("_limits", "_stream")

    def __init__(self, stream: BinaryIO) -> None:
        self._stream = stream
        self._limits: list[int] = []

    def tell(self) -> int:
        return self._stream.tell()

    def seek(self, position: int) -> None:
        self._stream.seek(position)

    def read(self, size: int) -> bytes:
        position = self.tell()

        if self._limits and position + size > self._limits[-1]:
            raise PyParseBlurayError(
                f"Read of {size} bytes at offset {position} goes past the end of the current object "
                f"(offset {self._limits[-1]})"
            )

        data = self._stream.read(size)

        if len(data) != size:
            raise PyParseBlurayError(f"Unexpected end of file: wanted {size} bytes at offset {position}")

        return data

    def skip(self, size: int) -> None:
        """Skip ``size`` reserved bytes."""
        self.read(size)

    def uint(self, size: int) -> int:
        """Read an unsigned big-endian integer of ``size`` bytes."""
        return int.from_bytes(self.read(size), "big")

    def u8(self) -> int:
        return self.uint(1)

    def u16(self) -> int:
        return self.uint(2)

    def u32(self) -> int:
        return self.uint(4)

    def u64(self) -> int:
        return self.uint(8)

    def ascii(self, size: int) -> str:
        """Read a fixed-size ASCII string. Raise if it holds non-ASCII bytes."""
        position = self.tell()
        data = self.read(size)

        try:
            return data.decode("ascii")
        except UnicodeDecodeError as e:
            raise PyParseBlurayError(f"Expected an ASCII string at offset {position}, got {data!r}") from e

    def language_code(self) -> str:
        """Read a 3-byte ISO 639-2 language code. Bad bytes are replaced instead of raising."""
        return self.read(3).decode("ascii", errors="replace")

    @contextmanager
    def sized_object(self, length_size: int) -> Generator[int]:
        """
        Read the ``length`` field of an object and yield it.

        Inside the ``with`` block, reads cannot go past the end of the object.
        When the block ends, the stream is placed right after the object,
        so that unread trailing bytes (reserved or unknown fields) are skipped.
        """
        length = self.uint(length_size)
        end = self.tell() + length

        if self._limits and end > self._limits[-1]:
            raise PyParseBlurayError(
                f"Object of length {length} ends at offset {end}, "
                f"past the end of its parent (offset {self._limits[-1]})"
            )

        self._limits.append(end)
        try:
            yield length
        finally:
            self._limits.pop()

        self.seek(end)
