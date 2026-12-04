"""https://github.com/lw/BluRay/wiki/UOMaskTable"""

from enum import IntFlag

__all__ = ["UOMaskTable"]


def _bit(index: int) -> int:
    # The table is 64 bits wide and the wiki numbers the fields from the most significant bit.
    return 1 << (63 - index)


class UOMaskTable(IntFlag):
    """
    https://github.com/lw/BluRay/wiki/UOMaskTable

    Each set flag is a user operation that is prohibited.
    It is an ``int``, so the raw 64-bit value is still usable with bitwise operators.

    ``PLAY_FIRST_PLAY`` and ``PAUSE_OFF`` are marked reserved in the wiki.
    Their names come from libbluray (``uo_mask_table.h``).
    """

    MENU_CALL = _bit(0)
    TITLE_SEARCH = _bit(1)
    CHAPTER_SEARCH = _bit(2)
    TIME_SEARCH = _bit(3)
    SKIP_TO_NEXT_POINT = _bit(4)
    SKIP_TO_PREV_POINT = _bit(5)
    PLAY_FIRST_PLAY = _bit(6)
    STOP = _bit(7)
    PAUSE_ON = _bit(8)
    PAUSE_OFF = _bit(9)
    STILL_OFF = _bit(10)
    FORWARD_PLAY = _bit(11)
    BACKWARD_PLAY = _bit(12)
    RESUME = _bit(13)
    MOVE_UP_SELECTED_BUTTON = _bit(14)
    MOVE_DOWN_SELECTED_BUTTON = _bit(15)
    MOVE_LEFT_SELECTED_BUTTON = _bit(16)
    MOVE_RIGHT_SELECTED_BUTTON = _bit(17)
    SELECT_BUTTON = _bit(18)
    ACTIVATE_BUTTON = _bit(19)
    SELECT_AND_ACTIVATE_BUTTON = _bit(20)
    PRIMARY_AUDIO_STREAM_NUMBER_CHANGE = _bit(21)
    ANGLE_NUMBER_CHANGE = _bit(23)
    POPUP_ON = _bit(24)
    POPUP_OFF = _bit(25)
    PRIMARY_PG_ENABLE_DISABLE = _bit(26)
    PRIMARY_PG_STREAM_NUMBER_CHANGE = _bit(27)
    SECONDARY_VIDEO_ENABLE_DISABLE = _bit(28)
    SECONDARY_VIDEO_STREAM_NUMBER_CHANGE = _bit(29)
    SECONDARY_AUDIO_ENABLE_DISABLE = _bit(30)
    SECONDARY_AUDIO_STREAM_NUMBER_CHANGE = _bit(31)
    SECONDARY_PG_STREAM_NUMBER_CHANGE = _bit(33)
