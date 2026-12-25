<!-- Compacted from ARCHITECTURE.md sha256=2156d7e15773d276b6de8a2088e0afab60fca50c274a80845b2f9c06075d1092 on 2026-12-25 by drydock build agent -->

Modules delivered by block-2 (jqi.values, jqi.jsonio). Contract surface only.

jqi.values
- Number(text): float subclass; attribute .literal holds source text; arithmetic returns plain float.
- JqError(value): Exception; .value carries any jq value.
- type_name(v) -> "null"|"boolean"|"number"|"string"|"array"|"object"; TypeError for non-jq values.
- equal(a, b) -> bool: structural, object key order ignored, bool never equals number, NaN != NaN.
- format_number(x) -> str: NaN "null"; +/-inf "+/-1.7976931348623157e+308"; -0 "-0"; shortest round-trip digits.
- truncated_dump(v) -> str: jsonio.dumps(v, literals=False) cut to <=29 UTF-8 bytes on whole code points; suffix '..."' string, '...]' array, '...}' object, '...' otherwise.
- describe(v) -> "<type_name> (<truncated_dump>)".

jqi.jsonio
- parse_stream(text) -> iterator of values; lazy; raises JqError after yielding earlier values; BOM ignored at start.
- parse_value(text) -> one value; JqError otherwise; error text suffixed " (while parsing '<text>')".
- parse_number(text) -> Number or None (jq number syntax incl. leading +, leading/trailing '.', nan/inf forms; no surrounding whitespace).
- dumps(value, literals=True) -> str; literals=True writes a Number's literal when it is JSON number syntax; literals=False always formats from the double.
- Depth: reader limit 10000 open containers (JqError "Exceeds depth limit for parsing"); writer writes "<skipped: too deep>" below depth 10000.
- Error text: "<reason>[ at EOF] at line L, column C".
- No stdlib json codec is used. Reader/writer/equal never recurse.
