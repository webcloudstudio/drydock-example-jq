"""The jq-source builtin prelude (jqi.prelude): definitions written in jq, keyed by (name, arity).

Each entry is one ``def`` in jq source, adapted from ``sources/builtin.jq``. The product never reads
``sources/`` at run time; this module owns the text. ``jqi.interp`` parses and compiles only the
entries a program references, directly or through another entry, so startup does not grow with the
prelude. Later stories add entries here.

A prelude body resolves names against native builtins and other prelude entries only, never against
user definitions. ``select/1`` is native (see ``jqi.interp``) because it needs ``if``, which a later
story delivers.
"""

__all__ = ["PRELUDE_SOURCES"]

PRELUDE_SOURCES: dict[tuple[str, int], str] = {
    ("map", 1): "def map(f): [.[] | f];",
    # Generator control, from sources/builtin.jq. None of these recurses per step, so their stack
    # depth is constant. while, until, repeat, recurse and range are native in jqi.interp.
    ("first", 0): "def first: .[0];",
    ("last", 0): "def last: .[-1];",
    ("nth", 1): "def nth($n): .[$n];",
    ("first", 1): "def first(g): label $out | g | ., break $out;",
    ("isempty", 1): "def isempty(g): first((g|false), true);",
    ("range", 1): "def range($x): range(0; $x);",
    ("limit", 2): (
        'def limit($n; expr): if $n > 0 then label $out | foreach expr as $item ($n; . - 1; '
        '$item, if . <= 0 then break $out else empty end) elif $n == 0 then empty '
        'else error("limit doesn\'t support negative count") end;'
    ),
    ("skip", 2): (
        'def skip($n; expr): if $n > 0 then foreach expr as $item ($n; . - 1; '
        'if . < 0 then $item else empty end) elif $n == 0 then expr '
        'else error("skip doesn\'t support negative count") end;'
    ),
    ("nth", 2): (
        'def nth($n; g): if $n < 0 then error("nth doesn\'t support negative indices") '
        'else first(skip($n; g)) end;'
    ),
}
