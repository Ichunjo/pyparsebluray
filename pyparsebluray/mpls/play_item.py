"""https://github.com/lw/BluRay/wiki/PlayItem"""

import warnings
from dataclasses import dataclass, replace
from fractions import Fraction
from typing import NamedTuple, Self

from .._reader import BinaryReader
from ..exceptions import PyParseBlurayWarning
from .uo_mask_table import UOMaskTable

__all__ = [
    "AUDIO_FORMAT",
    "CHARACTER_CODE",
    "COLOR_SPACE",
    "DYNAMIC_RANGE_TYPE",
    "FRAMERATE",
    "SAMPLE_RATE",
    "STREAM_CODING_TYPE",
    "VIDEO_FORMAT",
    "Angle",
    "EntryStreams",
    "PlayItem",
    "STNTable",
    "StreamAttributes",
    "StreamEntry",
]


STREAM_CODING_TYPE: dict[int, str] = {
    0x01: "MPEG-1 video stream",
    0x02: "MPEG-2 video stream",
    0x1B: "MPEG-4 AVC video stream",
    0x20: "MPEG-4 MVC video stream",
    0xEA: "SMTPE VC-1 video stream",
    0x24: "HEVC video stream (including DV stream)",
    0x03: "MPEG-1 audio stream",
    0x04: "MPEG-2 audio stream",
    0x80: "LPCM audio stream (primary audio)",
    0x81: "Dolby Digital audio stream (primary audio)",
    0x82: "DTS audio stream (primary audio)",
    0x83: "Dolby Digital TrueHD audio stream (primary audio)",
    0x84: "Dolby Digital Plus audio stream (primary audio)",
    0x85: "DTS-HD High Resolution Audio audio stream (primary audio)",
    0x86: "DTS-HD Master Audio audio stream (primary audio)",
    0xA1: "Dolby Digital Plus audio stream (secondary audio)",
    0xA2: "DTS-HD audio stream (secondary audio)",
    0x90: "Presentation Graphics stream",
    0x91: "Interactive Graphics stream",
    0x92: "Text Subtitle stream",
}

VIDEO_FORMAT: dict[int, str] = {
    1: "480i",
    2: "576i",
    3: "480p",
    4: "1080i",
    5: "720p",
    6: "1080p",
    7: "576p",
    8: "2160p",
}

FRAMERATE: dict[int, Fraction] = {
    1: Fraction(24000, 1001),
    2: Fraction(24),
    3: Fraction(25),
    4: Fraction(30000, 1001),
    6: Fraction(50),
    7: Fraction(60000, 1001),
}

DYNAMIC_RANGE_TYPE: dict[int, str] = {0: "SDR", 1: "HDR10", 2: "Dolby Vision"}

COLOR_SPACE: dict[int, str] = {0: "Reserved", 1: "ITU-R Recommendation BT.709", 2: "ITU-R Recommendation BT.2020"}

AUDIO_FORMAT: dict[int, str] = {
    0x01: "mono",
    0x03: "stereo",
    0x06: "multichannel",
    0x0C: "stereo and multichannel",
}

SAMPLE_RATE: dict[int, str] = {
    0x01: "48 KHz",
    0x04: "96 KHz",
    0x05: "192 KHz",
    0x0C: "48 & 192 KHz",
    0x0E: "48 & 96 KHz",
}

CHARACTER_CODE: dict[int, str] = {
    0x01: "utf-8",
    0x02: "utf_16_be",
    0x03: "shift_jis",
    0x04: "euc_kr",
    0x05: "gb18030",
    0x06: "gb2312",
    0x07: "big5",
}
"""Text subtitle encodings, as Python codec names."""


_VIDEO_CODING_TYPES = frozenset({0x01, 0x02, 0x1B, 0x20, 0xEA})
_HEVC_CODING_TYPE = 0x24
_AUDIO_CODING_TYPES = frozenset({0x03, 0x04, 0x80, 0x81, 0x82, 0x83, 0x84, 0x85, 0x86, 0xA1, 0xA2})
_GRAPHICS_CODING_TYPES = frozenset({0x90, 0x91})
_TEXT_SUBTITLE_CODING_TYPE = 0x92


@dataclass(frozen=True, slots=True, kw_only=True)
class StreamEntry:
    """https://github.com/lw/BluRay/wiki/StreamEntry"""

    length: int
    stream_type: int
    ref_to_stream_pid: int | None = None
    ref_to_sub_path_id: int | None = None
    """Only set when ``stream_type`` is 0x02, 0x03 or 0x04."""
    ref_to_sub_clip_id: int | None = None
    """Only set when ``stream_type`` is 0x02."""

    @classmethod
    def parse(cls, reader: BinaryReader) -> Self:
        ref_to_stream_pid: int | None = None
        ref_to_sub_path_id: int | None = None
        ref_to_sub_clip_id: int | None = None

        with reader.sized_object(1) as length:
            stream_type = reader.u8()

            match stream_type:
                case 0x01:
                    ref_to_stream_pid = reader.u16()
                case 0x02:
                    ref_to_sub_path_id = reader.u8()
                    ref_to_sub_clip_id = reader.u8()
                    ref_to_stream_pid = reader.u16()
                case 0x03 | 0x04:
                    ref_to_sub_path_id = reader.u8()
                    ref_to_stream_pid = reader.u16()
                case _:
                    warnings.warn(f"Unknown stream_type: 0x{stream_type:02X}", PyParseBlurayWarning, stacklevel=2)

        return cls(
            length=length,
            stream_type=stream_type,
            ref_to_stream_pid=ref_to_stream_pid,
            ref_to_sub_path_id=ref_to_sub_path_id,
            ref_to_sub_clip_id=ref_to_sub_clip_id,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class StreamAttributes:
    """
    https://github.com/lw/BluRay/wiki/StreamAttributes

    Fields that do not apply to ``stream_coding_type`` are ``None``.
    """

    length: int
    stream_coding_type: int

    video_format: int | None = None
    framerate: int | None = None

    dynamic_range_type: int | None = None
    colorspace: int | None = None
    cr_flag_and_hdr_plus_flag: int | None = None
    """Raw byte holding ``cr_flag`` and ``hdr_plus_flag`` (HEVC only)."""
    cr_flag: bool | None = None
    hdr_plus_flag: bool | None = None

    audio_format: int | None = None
    samplerate: int | None = None

    language_code: str | None = None
    character_code: int | None = None
    """Encoding of the text subtitle stream (see ``CHARACTER_CODE``)."""

    primary_audio_refs: list[int] | None = None
    """Secondary audio streams only: primary audio streams it can be mixed with."""
    secondary_audio_refs: list[int] | None = None
    """Secondary video streams only."""
    pip_pg_refs: list[int] | None = None
    """Secondary video streams only."""

    @classmethod
    def parse(cls, reader: BinaryReader) -> Self:
        video_format: int | None = None
        framerate: int | None = None
        dynamic_range_type: int | None = None
        colorspace: int | None = None
        cr_flag_and_hdr_plus_flag: int | None = None
        audio_format: int | None = None
        samplerate: int | None = None
        language_code: str | None = None
        character_code: int | None = None

        with reader.sized_object(1) as length:
            stream_coding_type = reader.u8()

            if stream_coding_type in _VIDEO_CODING_TYPES or stream_coding_type == _HEVC_CODING_TYPE:
                byte = reader.u8()
                video_format, framerate = byte >> 4, byte & 0x0F

                if stream_coding_type == _HEVC_CODING_TYPE:
                    byte = reader.u8()
                    dynamic_range_type, colorspace = byte >> 4, byte & 0x0F
                    cr_flag_and_hdr_plus_flag = reader.u8()

            elif stream_coding_type in _AUDIO_CODING_TYPES:
                byte = reader.u8()
                audio_format, samplerate = byte >> 4, byte & 0x0F
                language_code = reader.language_code()

            elif stream_coding_type in _GRAPHICS_CODING_TYPES:
                language_code = reader.language_code()

            elif stream_coding_type == _TEXT_SUBTITLE_CODING_TYPE:
                character_code = reader.u8()
                language_code = reader.language_code()

            else:
                warnings.warn(
                    f"Unknown stream_coding_type: 0x{stream_coding_type:02X}", PyParseBlurayWarning, stacklevel=2
                )

        return cls(
            length=length,
            stream_coding_type=stream_coding_type,
            video_format=video_format,
            framerate=framerate,
            dynamic_range_type=dynamic_range_type,
            colorspace=colorspace,
            cr_flag_and_hdr_plus_flag=cr_flag_and_hdr_plus_flag,
            cr_flag=None if cr_flag_and_hdr_plus_flag is None else bool(cr_flag_and_hdr_plus_flag & 0x80),
            hdr_plus_flag=None if cr_flag_and_hdr_plus_flag is None else bool(cr_flag_and_hdr_plus_flag & 0x40),
            audio_format=audio_format,
            samplerate=samplerate,
            language_code=language_code,
            character_code=character_code,
        )


type EntryStreams = list[tuple[StreamEntry, StreamAttributes]]


@dataclass(frozen=True, slots=True, kw_only=True)
class STNTable:
    """
    https://github.com/lw/BluRay/wiki/STNTable

    ``seco_pgs`` refers to the Picture-in-Picture PG streams.
    """

    length: int
    nb_prim_video_stream_entries: int
    nb_prim_audio_stream_entries: int
    nb_prim_pgs_stream_entries: int
    nb_prim_igs_stream_entries: int
    nb_seco_audio_stream_entries: int
    nb_seco_video_stream_entries: int
    nb_seco_pgs_stream_entries: int
    nb_dv_stream_entries: int
    prim_video_stream_entries: EntryStreams
    prim_audio_stream_entries: EntryStreams
    prim_pgs_stream_entries: EntryStreams
    seco_pgs_stream_entries: EntryStreams
    prim_igs_stream_entries: EntryStreams
    seco_audio_stream_entries: EntryStreams
    seco_video_stream_entries: EntryStreams
    dv_stream_entries: EntryStreams

    @classmethod
    def parse(cls, reader: BinaryReader) -> Self:
        with reader.sized_object(2) as length:
            reader.skip(2)  # 16 bits - reserved
            nb_prim_video = reader.u8()
            nb_prim_audio = reader.u8()
            nb_prim_pgs = reader.u8()
            nb_prim_igs = reader.u8()
            nb_seco_audio = reader.u8()
            nb_seco_video = reader.u8()
            nb_seco_pgs = reader.u8()
            nb_dv = reader.u8()
            reader.skip(4)  # 32 bits - reserved

            # The stream loops do not follow the order of the counters above:
            # the PiP PG streams come right after the primary PG streams.
            prim_video = _read_streams(reader, nb_prim_video)
            prim_audio = _read_streams(reader, nb_prim_audio)
            prim_pgs = _read_streams(reader, nb_prim_pgs)
            seco_pgs = _read_streams(reader, nb_seco_pgs)
            prim_igs = _read_streams(reader, nb_prim_igs)

            # Secondary audio and video streams carry extra reference lists after their attributes.
            seco_audio: EntryStreams = []
            for _ in range(nb_seco_audio):
                entry, attributes = _read_stream(reader)
                attributes = replace(attributes, primary_audio_refs=_read_refs(reader))
                seco_audio.append((entry, attributes))

            seco_video: EntryStreams = []
            for _ in range(nb_seco_video):
                entry, attributes = _read_stream(reader)
                secondary_audio_refs = _read_refs(reader)
                pip_pg_refs = _read_refs(reader)
                attributes = replace(attributes, secondary_audio_refs=secondary_audio_refs, pip_pg_refs=pip_pg_refs)
                seco_video.append((entry, attributes))

            dv = _read_streams(reader, nb_dv)

        return cls(
            length=length,
            nb_prim_video_stream_entries=nb_prim_video,
            nb_prim_audio_stream_entries=nb_prim_audio,
            nb_prim_pgs_stream_entries=nb_prim_pgs,
            nb_prim_igs_stream_entries=nb_prim_igs,
            nb_seco_audio_stream_entries=nb_seco_audio,
            nb_seco_video_stream_entries=nb_seco_video,
            nb_seco_pgs_stream_entries=nb_seco_pgs,
            nb_dv_stream_entries=nb_dv,
            prim_video_stream_entries=prim_video,
            prim_audio_stream_entries=prim_audio,
            prim_pgs_stream_entries=prim_pgs,
            seco_pgs_stream_entries=seco_pgs,
            prim_igs_stream_entries=prim_igs,
            seco_audio_stream_entries=seco_audio,
            seco_video_stream_entries=seco_video,
            dv_stream_entries=dv,
        )


def _read_stream(reader: BinaryReader) -> tuple[StreamEntry, StreamAttributes]:
    return StreamEntry.parse(reader), StreamAttributes.parse(reader)


def _read_streams(reader: BinaryReader, count: int) -> EntryStreams:
    return [_read_stream(reader) for _ in range(count)]


def _read_refs(reader: BinaryReader) -> list[int]:
    # A list of 8-bit references, padded to a multiple of 16 bits.
    count = reader.u8()
    reader.skip(1)  # 8 bits - reserved
    refs = [reader.u8() for _ in range(count)]

    if count % 2:
        reader.skip(1)  # 8 bits - padding

    return refs


class Angle(NamedTuple):
    """https://github.com/lw/BluRay/wiki/PlayItem"""

    clip_information_filename: str
    clip_codec_identifier: str
    ref_to_stcid: int


@dataclass(frozen=True, slots=True, kw_only=True)
class PlayItem:
    """
    https://github.com/lw/BluRay/wiki/PlayItem

    ``intime`` and ``outtime`` are in 45 kHz ticks.
    """

    length: int
    clip_information_filename: str
    clip_codec_identifier: str
    misc_flags_1: int
    """Raw 16-bit field holding ``is_multi_angle`` and ``connection_condition``."""
    is_multi_angle: bool
    connection_condition: int
    ref_to_stcid: int
    intime: int
    outtime: int
    uo_mask_table: UOMaskTable
    misc_flags_2: int
    """Raw 8-bit field holding ``random_access_flag``."""
    random_access_flag: bool
    still_mode: int
    still_time: int | None
    """Only set when ``still_mode`` is 0x01."""
    nb_angles: int | None
    """Total number of angles, including this PlayItem's own clip. Only set for multi-angle items."""
    misc_flags_3: int | None
    """Raw 8-bit field holding ``is_different_audios`` and ``is_seamless_angle_change``."""
    is_different_audios: bool | None
    is_seamless_angle_change: bool | None
    angles: list[Angle]
    """The other angles (``nb_angles - 1`` items). The first angle is this PlayItem's own clip, so it is not here."""
    stn_table: STNTable

    @classmethod
    def parse(cls, reader: BinaryReader) -> Self:
        with reader.sized_object(2) as length:
            clip_information_filename = reader.ascii(5)
            clip_codec_identifier = reader.ascii(4)

            misc_flags_1 = reader.u16()  # 11 bits reserved, 1 bit IsMultiAngle, 4 bits ConnectionCondition
            is_multi_angle = bool(misc_flags_1 & 0x10)
            connection_condition = misc_flags_1 & 0x0F

            ref_to_stcid = reader.u8()
            intime = reader.u32()
            outtime = reader.u32()
            uo_mask_table = UOMaskTable(reader.u64())
            misc_flags_2 = reader.u8()  # 1 bit PlayItemRandomAccessFlag, 7 bits reserved

            still_mode = reader.u8()
            if still_mode == 0x01:
                still_time = reader.u16()
            else:
                still_time = None
                reader.skip(2)  # 16 bits - reserved

            nb_angles: int | None = None
            misc_flags_3: int | None = None
            is_different_audios: bool | None = None
            is_seamless_angle_change: bool | None = None
            angles: list[Angle] = []

            if is_multi_angle:
                nb_angles = reader.u8()
                misc_flags_3 = reader.u8()  # 6 bits reserved, 1 bit IsDifferentAudios, 1 bit IsSeamlessAngleChange
                is_different_audios = bool(misc_flags_3 & 0x02)
                is_seamless_angle_change = bool(misc_flags_3 & 0x01)

                # The first angle is the clip read above.
                angles.extend(
                    Angle(reader.ascii(5), reader.ascii(4), reader.u8()) for _ in range(max(nb_angles - 1, 0))
                )

            stn_table = STNTable.parse(reader)

        return cls(
            length=length,
            clip_information_filename=clip_information_filename,
            clip_codec_identifier=clip_codec_identifier,
            misc_flags_1=misc_flags_1,
            is_multi_angle=is_multi_angle,
            connection_condition=connection_condition,
            ref_to_stcid=ref_to_stcid,
            intime=intime,
            outtime=outtime,
            uo_mask_table=uo_mask_table,
            misc_flags_2=misc_flags_2,
            random_access_flag=bool(misc_flags_2 & 0x80),
            still_mode=still_mode,
            still_time=still_time,
            nb_angles=nb_angles,
            misc_flags_3=misc_flags_3,
            is_different_audios=is_different_audios,
            is_seamless_angle_change=is_seamless_angle_change,
            angles=angles,
            stn_table=stn_table,
        )
