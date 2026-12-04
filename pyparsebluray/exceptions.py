"""Exceptions and warnings raised by pyparsebluray."""

__all__ = ["PyParseBlurayError", "PyParseBlurayWarning"]


class PyParseBlurayError(Exception):
    """Raised when a file cannot be parsed: wrong position, truncated data or a malformed object."""


class PyParseBlurayWarning(UserWarning):
    """Emitted when a value is not one the specification knows. Parsing continues."""
