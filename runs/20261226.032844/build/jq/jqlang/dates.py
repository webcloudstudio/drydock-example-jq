"""Date and time builtins (BLT-010).

Broken-down time is the array ``[year, month, mday, hour, minute, second, weekday, yearday]``. The
month is zero-based, ``mday`` one-based, ``weekday`` counts from Sunday as 0 and ``yearday`` is
zero-based. Seconds keep any fraction.

Calendar arithmetic uses integer day counts on the proleptic Gregorian calendar, so no year is
limited by the host's ``datetime`` range. Formatting uses English names whatever the locale, and
never calls ``locale.setlocale``. Local time is read from the host through :mod:`time`, which
honours ``TZ``.
"""

from __future__ import annotations

import math
import re
import time
from collections.abc import Callable
from typing import Any

from jqlang.errors import JqError

#: Largest magnitude of an epoch in seconds that is converted. Beyond it the result is not
#: representable, so the call raises rather than produce a value that cannot be printed exactly.
MAX_EPOCH = 2**53

_WEEKDAYS = ("Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday")
_MONTHS = (
    "January", "February", "March", "April", "May", "June", "July",
    "August", "September", "October", "November", "December",
)
_UNIX_WEEKDAY_OF_EPOCH = 4  # 1970-01-01 was a Thursday.


# --------------------------------------------------------------------------------------------
# Calendar arithmetic
# --------------------------------------------------------------------------------------------


def days_from_civil(year: int, month: int, day: int) -> int:
    """Days since 1970-01-01 of the date ``year``-``month``-``day``, month 1..12, day 1.. (day may
    run past the end of the month, which adds whole days)."""
    year -= 1 if month <= 2 else 0
    era = year // 400
    year_of_era = year - era * 400
    shifted_month = month + (-3 if month > 2 else 9)
    day_of_year = (153 * shifted_month + 2) // 5 + day - 1
    day_of_era = year_of_era * 365 + year_of_era // 4 - year_of_era // 100 + day_of_year
    return era * 146097 + day_of_era - 719468


def civil_from_days(days: int) -> tuple[int, int, int]:
    """The ``(year, month 1..12, day)`` of ``days`` since 1970-01-01."""
    days += 719468
    era = days // 146097
    day_of_era = days - era * 146097
    year_of_era = (day_of_era - day_of_era // 1460 + day_of_era // 36524 - day_of_era // 146096) // 365
    year = year_of_era + era * 400
    day_of_year = day_of_era - (365 * year_of_era + year_of_era // 4 - year_of_era // 100)
    shifted = (5 * day_of_year + 2) // 153
    day = day_of_year - (153 * shifted + 2) // 5 + 1
    month = shifted + 3 if shifted < 10 else shifted - 9
    return (year + (1 if month <= 2 else 0), month, day)


def _weekday(days: int) -> int:
    return (days + _UNIX_WEEKDAY_OF_EPOCH) % 7


def _broken_down_from_seconds(seconds: float) -> list[Any]:
    """The broken-down array of a UTC instant given in seconds since the epoch."""
    if math.isnan(seconds) or math.isinf(seconds) or abs(seconds) > MAX_EPOCH:
        raise JqError("date value is out of range")
    whole = math.floor(seconds)
    fraction = seconds - whole
    days, rest = divmod(whole, 86400)
    hour, rest = divmod(rest, 3600)
    minute, second = divmod(rest, 60)
    year, month, day = civil_from_days(days)
    clock: float = second + fraction if fraction else second
    return [
        year,
        month - 1,
        day,
        hour,
        minute,
        clock,
        _weekday(days),
        days - days_from_civil(year, 1, 1),
    ]


def _complete_fields(fields: list[Any]) -> list[float]:
    """The first six fields of a broken-down array, padded with zeros, as numbers."""
    values = list(fields[:6]) + [0] * (6 - len(fields[:6]))
    return [float(v) for v in values]


def _epoch_of_fields(fields: list[Any]) -> int:
    """Seconds since the epoch of a broken-down array read as UTC. The seconds field is truncated."""
    values = _complete_fields(fields)
    if not all(math.isfinite(value) for value in values):
        raise JqError("date value is out of range")
    year, month, day, hour, minute, second = (int(value) for value in values)
    year += month // 12
    month %= 12
    days = days_from_civil(year, month + 1, 1) + day - 1
    epoch = days * 86400 + hour * 3600 + minute * 60 + second
    if abs(epoch) > MAX_EPOCH:
        raise JqError("date value is out of range")
    return epoch


def _numeric_array(value: Any, message: str) -> list[Any]:
    if not isinstance(value, list) or not all(_is_number(item) for item in value):
        raise JqError(message)
    return value


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


# --------------------------------------------------------------------------------------------
# Local time
# --------------------------------------------------------------------------------------------


def _local_offset(seconds: int) -> int:
    """The host's offset from UTC in seconds at the instant ``seconds``, honouring ``TZ``."""
    if hasattr(time, "tzset"):
        time.tzset()
    try:
        return time.localtime(seconds).tm_gmtoff or 0
    except (OverflowError, OSError, ValueError) as exc:
        raise JqError("date value is out of range") from exc


def _local_zone_name(seconds: int) -> str:
    if hasattr(time, "tzset"):
        time.tzset()
    try:
        return time.localtime(seconds).tm_zone or "UTC"
    except (OverflowError, OSError, ValueError) as exc:
        raise JqError("date value is out of range") from exc


# --------------------------------------------------------------------------------------------
# Builtins: now, gmtime, localtime, mktime
# --------------------------------------------------------------------------------------------


def now(_value: Any) -> float:
    """The current time in seconds since the epoch."""
    return time.time()


def gmtime(value: Any) -> list[Any]:
    """Seconds since the epoch as a UTC broken-down array."""
    if not _is_number(value):
        raise JqError("gmtime() requires numeric inputs")
    return _broken_down_from_seconds(float(value))


def localtime(value: Any) -> list[Any]:
    """Seconds since the epoch as a broken-down array in the host's local zone."""
    if not _is_number(value):
        raise JqError("localtime() requires numeric inputs")
    seconds = float(value)
    return _broken_down_from_seconds(seconds + _local_offset(math.floor(seconds)))


def mktime(value: Any) -> int:
    """A broken-down array read as UTC, as seconds since the epoch."""
    fields = _numeric_array(value, "mktime requires parsed datetime inputs")
    return _epoch_of_fields(fields)


# --------------------------------------------------------------------------------------------
# strftime and strflocaltime
# --------------------------------------------------------------------------------------------


class _Moment:
    """One instant prepared for formatting: its wall-clock fields in the displayed zone, the
    instant's UTC epoch seconds, the offset from UTC and the zone's name."""

    def __init__(self, epoch: int, offset: int, zone: str) -> None:
        days, rest = divmod(epoch + offset, 86400)
        self.year, self.month, self.day = civil_from_days(days)
        self.hour, rest = divmod(rest, 3600)
        self.minute, self.second = divmod(rest, 60)
        self.epoch = epoch
        self.offset = offset
        self.zone = zone
        self.days = days
        self.weekday = _weekday(days)
        self.yearday = days - days_from_civil(self.year, 1, 1)


def _moment_of_seconds(seconds: Any, local: bool) -> _Moment:
    """The moment of a number of seconds, in UTC or in the host's local zone."""
    value = float(seconds)
    if math.isnan(value) or math.isinf(value) or abs(value) > MAX_EPOCH:
        raise JqError("date value is out of range")
    whole = math.floor(value)
    if not local:
        return _Moment(whole, 0, "UTC")
    return _Moment(whole, _local_offset(whole), _local_zone_name(whole))


def _moment_of_array(fields: list[Any], local: bool, name: str) -> _Moment:
    """The moment that a broken-down array names. In local mode the array is local wall-clock time.

    The year, month, day, hour, minute and second are shown as the array gives them, as C's
    ``strftime`` shows a ``struct tm`` it is handed. Weekday and yearday come from the normalised date.
    """
    _numeric_array(fields, f"{name} requires parsed datetime inputs")
    epoch = _epoch_of_fields(fields)
    offset = _local_offset(epoch) if local else 0
    zone = _local_zone_name(epoch) if local else "UTC"
    moment = _Moment(epoch - offset if local else epoch, offset, zone)
    year, month, day, hour, minute, second = _complete_fields(fields)
    moment.year = int(year)
    moment.month = int(month) + 1
    moment.day = int(day)
    moment.hour = int(hour)
    moment.minute = int(minute)
    moment.second = int(second)
    return moment


def _iso_week(moment: _Moment) -> tuple[int, int]:
    """ISO 8601 ``(year, week)`` of ``moment``."""
    weekday = (moment.weekday + 6) % 7  # Monday = 0
    thursday = moment.days - weekday + 3
    iso_year = civil_from_days(thursday)[0]
    first = days_from_civil(iso_year, 1, 1)
    return iso_year, (thursday - first) // 7 + 1


def _format_one(moment: _Moment, spec: str) -> str:
    """The text of one conversion ``%spec`` for ``moment``, in the C locale."""
    hour12 = moment.hour % 12 or 12
    formatters: dict[str, Callable[[], str]] = {
        "a": lambda: _WEEKDAYS[moment.weekday][:3],
        "A": lambda: _WEEKDAYS[moment.weekday],
        "b": lambda: _MONTHS[(moment.month - 1) % 12][:3],
        "h": lambda: _MONTHS[(moment.month - 1) % 12][:3],
        "B": lambda: _MONTHS[(moment.month - 1) % 12],
        "c": lambda: _format_text(moment, "%a %b %e %H:%M:%S %Y"),
        "C": lambda: f"{moment.year // 100:02d}",
        "d": lambda: f"{moment.day:02d}",
        "D": lambda: _format_text(moment, "%m/%d/%y"),
        "e": lambda: f"{moment.day:2d}",
        "F": lambda: _format_text(moment, "%Y-%m-%d"),
        "G": lambda: f"{_iso_week(moment)[0]}",
        "g": lambda: f"{_iso_week(moment)[0] % 100:02d}",
        "H": lambda: f"{moment.hour:02d}",
        "I": lambda: f"{hour12:02d}",
        "j": lambda: f"{moment.yearday + 1:03d}",
        "k": lambda: f"{moment.hour:2d}",
        "l": lambda: f"{hour12:2d}",
        "m": lambda: f"{moment.month:02d}",
        "M": lambda: f"{moment.minute:02d}",
        "n": lambda: "\n",
        "p": lambda: "AM" if moment.hour < 12 else "PM",
        "P": lambda: "am" if moment.hour < 12 else "pm",
        "r": lambda: _format_text(moment, "%I:%M:%S %p"),
        "R": lambda: _format_text(moment, "%H:%M"),
        "s": lambda: f"{moment.epoch}",
        "S": lambda: f"{moment.second:02d}",
        "t": lambda: "\t",
        "T": lambda: _format_text(moment, "%H:%M:%S"),
        "u": lambda: f"{(moment.weekday + 6) % 7 + 1}",
        "U": lambda: f"{(moment.yearday + 7 - moment.weekday) // 7:02d}",
        "V": lambda: f"{_iso_week(moment)[1]:02d}",
        "w": lambda: f"{moment.weekday}",
        "W": lambda: f"{(moment.yearday + 7 - (moment.weekday + 6) % 7) // 7:02d}",
        "x": lambda: _format_text(moment, "%m/%d/%y"),
        "X": lambda: _format_text(moment, "%H:%M:%S"),
        "y": lambda: f"{moment.year % 100:02d}",
        "Y": lambda: f"{moment.year}",
        "z": lambda: _format_offset(moment.offset),
        "Z": lambda: moment.zone,
        "%": lambda: "%",
    }
    maker = formatters.get(spec)
    return maker() if maker is not None else "%" + spec


def _format_offset(offset: int) -> str:
    sign = "+" if offset >= 0 else "-"
    magnitude = abs(offset) // 60
    return f"{sign}{magnitude // 60:02d}{magnitude % 60:02d}"


def _format_text(moment: _Moment, fmt: str) -> str:
    return _render(moment, fmt)


_CONVERSION = re.compile(r"%(.)", re.DOTALL)


def _render(moment: _Moment, fmt: str) -> str:
    """Expand each ``%`` conversion in ``fmt``. A trailing lone ``%`` is copied as it is."""
    out: list[str] = []
    position = 0
    for match in _CONVERSION.finditer(fmt):
        out.append(fmt[position : match.start()])
        out.append(_format_one(moment, match.group(1)))
        position = match.end()
    out.append(fmt[position:])
    return "".join(out)


def _format_value(value: Any, fmt: Any, local: bool, name: str) -> str:
    if not isinstance(fmt, str):
        raise JqError(f"{name} requires a string format")
    if isinstance(value, list):
        moment = _moment_of_array(value, local, name)
    elif _is_number(value):
        moment = _moment_of_seconds(value, local)
    else:
        raise JqError(f"{name} requires parsed datetime inputs")
    return _render(moment, fmt)


def strftime(value: Any, fmt: Any) -> str:
    """``strftime(fmt)``: format a number as ``gmtime`` reads it, or a broken-down array."""
    return _format_value(value, fmt, local=False, name="strftime/1")


def strflocaltime(value: Any, fmt: Any) -> str:
    """``strflocaltime(fmt)``: as :func:`strftime`, in the host's local zone."""
    return _format_value(value, fmt, local=True, name="strflocaltime/1")


# --------------------------------------------------------------------------------------------
# strptime
# --------------------------------------------------------------------------------------------

_NAME_INDEX_MONTH = {name.lower(): index for index, name in enumerate(_MONTHS)}
_NAME_INDEX_MONTH.update({name[:3].lower(): index for index, name in enumerate(_MONTHS)})
_NAME_INDEX_DAY = {name.lower(): index for index, name in enumerate(_WEEKDAYS)}
_NAME_INDEX_DAY.update({name[:3].lower(): index for index, name in enumerate(_WEEKDAYS)})

#: Numeric conversions: the regular expression for the field and the field's name.
_NUMERIC = {
    "Y": (r"[+-]?\d{1,4}", "year"),
    "m": (r"\d{1,2}", "month"),
    "d": (r"\d{1,2}", "mday"),
    "e": (r"\s*\d{1,2}", "mday"),
    "H": (r"\d{1,2}", "hour"),
    "k": (r"\s*\d{1,2}", "hour"),
    "I": (r"\d{1,2}", "hour12"),
    "l": (r"\s*\d{1,2}", "hour12"),
    "M": (r"\d{1,2}", "minute"),
    "S": (r"\d{1,2}", "second"),
    "j": (r"\d{1,3}", "yearday"),
    "y": (r"\d{1,2}", "year2"),
    "C": (r"\d{1,2}", "century"),
}


def _parse(text: str, fmt: str) -> dict[str, Any] | None:
    """Match ``text`` against ``fmt``. Return the fields found, or ``None`` on a mismatch."""
    fields: dict[str, Any] = {}
    position = 0
    directives = _expand_directives(fmt)
    index = 0
    while index < len(directives):
        kind, arg = directives[index]
        index += 1
        if kind == "space":
            position = _skip_space(text, position)
            continue
        if kind == "literal":
            if not text.startswith(arg, position):
                return None
            position += len(arg)
            continue
        if kind == "name":
            matched = re.compile(r"[A-Za-z]+").match(text, position)
            if matched is None:
                return None
            table = _NAME_INDEX_MONTH if arg == "month" else _NAME_INDEX_DAY
            key = matched.group(0).lower()
            if key not in table:
                return None
            fields[arg] = table[key]
            position = matched.end()
            continue
        if kind == "meridian":
            matched = re.compile(r"[AaPp][Mm]").match(text, position)
            if matched is None:
                return None
            fields["pm"] = matched.group(0).lower() == "pm"
            position = matched.end()
            continue
        if kind == "zone":
            matched = re.compile(r"[+-]\d{2}:?\d{2}|[A-Za-z]+").match(text, position)
            if matched is None:
                return None
            position = matched.end()
            continue
        pattern, name = _NUMERIC[arg]
        matched = re.compile(pattern).match(text, position)
        if matched is None:
            return None
        number = int(matched.group(0))
        fields[name] = number - 1 if name == "month" else number
        position = matched.end()
    if position != len(text):
        return None
    return fields


def _skip_space(text: str, position: int) -> int:
    while position < len(text) and text[position].isspace():
        position += 1
    return position


def _expand_directives(fmt: str) -> list[tuple[str, Any]]:
    """Split a format into ``(kind, argument)`` steps. Composite conversions expand in place."""
    steps: list[tuple[str, Any]] = []
    index = 0
    while index < len(fmt):
        char = fmt[index]
        if char.isspace():
            steps.append(("space", None))
            index += 1
            while index < len(fmt) and fmt[index].isspace():
                index += 1
            continue
        if char != "%" or index + 1 >= len(fmt):
            steps.append(("literal", char))
            index += 1
            continue
        code = fmt[index + 1]
        index += 2
        steps.extend(_conversion_steps(code))
    return steps


_COMPOSITE = {
    "T": "%H:%M:%S",
    "R": "%H:%M",
    "D": "%m/%d/%y",
    "F": "%Y-%m-%d",
    "r": "%I:%M:%S %p",
    "x": "%m/%d/%y",
    "X": "%H:%M:%S",
}


def _conversion_steps(code: str) -> list[tuple[str, Any]]:
    if code in _COMPOSITE:
        return _expand_directives(_COMPOSITE[code])
    if code in ("n", "t"):
        return [("space", None)]
    if code == "%":
        return [("literal", "%")]
    if code in ("a", "A"):
        return [("name", "weekday")]
    if code in ("b", "B", "h"):
        return [("name", "month")]
    if code == "p":
        return [("meridian", None)]
    if code in ("Z", "z"):
        return [("zone", None)]
    if code in _NUMERIC:
        return [("number", code)]
    raise JqError(f"strptime/1 does not support the conversion %{code}")


def strptime(value: Any, fmt: Any) -> list[Any]:
    """Parse ``value`` with ``fmt`` into a full broken-down array, with weekday and yearday."""
    if not isinstance(value, str) or not isinstance(fmt, str):
        raise JqError("strptime/1 requires string inputs and arguments")
    fields = _parse(value, fmt)
    if fields is None:
        raise JqError(f'date "{value}" does not match format "{fmt}"')
    return _broken_down_fields(fields)


def _broken_down_fields(fields: dict[str, Any]) -> list[Any]:
    """The broken-down array of parsed fields. Absent fields take the zeroed values of C's ``struct
    tm``: year 1900, month 0, day 0. The day and month are kept as parsed; weekday and yearday are
    computed from the date they name."""
    year = fields.get("year")
    if year is None and "year2" in fields:
        short = fields["year2"]
        year = 1900 + short if short >= 69 else 2000 + short
    if "century" in fields and "year2" in fields:
        year = fields["century"] * 100 + fields["year2"]
    if year is None:
        year = 1900
    month = fields.get("month", 0)
    mday = fields.get("mday", 0)
    hour = fields.get("hour", 0)
    if "hour12" in fields:
        hour = fields["hour12"] % 12 + (12 if fields.get("pm") else 0)
    if "yearday" in fields and "month" not in fields and "mday" not in fields:
        year, month_number, mday = civil_from_days(
            days_from_civil(year, 1, 1) + fields["yearday"] - 1
        )
        month = month_number - 1
    days = days_from_civil(year, month + 1, mday)
    return [
        year,
        month,
        mday,
        hour,
        fields.get("minute", 0),
        fields.get("second", 0),
        _weekday(days),
        days - days_from_civil(year, 1, 1),
    ]


#: Date builtins keyed ``name/arity``. Each is ``function(input, *arguments)``.
BUILTINS: dict[str, Callable[..., Any]] = {
    "now/0": now,
    "gmtime/0": gmtime,
    "localtime/0": localtime,
    "mktime/0": mktime,
    "strftime/1": strftime,
    "strflocaltime/1": strflocaltime,
    "strptime/1": strptime,
}
