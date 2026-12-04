"""https://github.com/lw/BluRay/wiki/ExtensionData"""

from dataclasses import dataclass, field
from typing import NamedTuple, Self

from .._reader import BinaryReader

__all__ = ["ExtensionData", "ExtensionDataEntry"]


class ExtensionDataEntry(NamedTuple):
    """
    https://github.com/lw/BluRay/wiki/ExtensionData

    ``ext_data_start_address`` is relative to the start of the ExtensionData object
    (the first byte of its ``length`` field). ``data`` holds the raw, unparsed bytes.
    """

    ext_data_type: int
    ext_data_version: int
    ext_data_start_address: int
    ext_data_length: int
    data: bytes


@dataclass(frozen=True, slots=True, kw_only=True)
class ExtensionData:
    """
    https://github.com/lw/BluRay/wiki/ExtensionData

    When ``length`` is 0 the object is empty: the addresses are ``None`` and there are no entries.
    """

    length: int
    data_block_start_address: int | None = None
    nb_ext_data_entries: int | None = None
    ext_data_entries: list[ExtensionDataEntry] = field(default_factory=list[ExtensionDataEntry])

    @classmethod
    def parse(cls, reader: BinaryReader) -> Self:
        start = reader.tell()

        with reader.sized_object(4) as length:
            if length == 0:
                return cls(length=length)

            data_block_start_address = reader.u32()
            reader.skip(3)  # 24 bits - reserved
            nb_ext_data_entries = reader.u8()

            headers = [(reader.u16(), reader.u16(), reader.u32(), reader.u32()) for _ in range(nb_ext_data_entries)]

            ext_data_entries: list[ExtensionDataEntry] = []
            for ext_data_type, ext_data_version, ext_data_start_address, ext_data_length in headers:
                reader.seek(start + ext_data_start_address)
                data = reader.read(ext_data_length)
                ext_data_entries.append(
                    ExtensionDataEntry(ext_data_type, ext_data_version, ext_data_start_address, ext_data_length, data)
                )

        return cls(
            length=length,
            data_block_start_address=data_block_start_address,
            nb_ext_data_entries=nb_ext_data_entries,
            ext_data_entries=ext_data_entries,
        )
