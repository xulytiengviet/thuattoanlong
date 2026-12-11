# LONG-VN-FOLD 1.0.0
## Normative specification / Đặc tả
Input: a well-formed Unicode scalar sequence (UTF-8/UTF-16/UTF-32 adapters must reject ill-formed input). Empty input returns empty. Null is not a string.
1. Normalize the entire input to Unicode NFC (UAX #15).
2. For each Unicode scalar, output its mapped scalar from spec/mapping.json, or the scalar unchanged.
3. Return the concatenation, with no second normalization, case conversion, whitespace modification or language detection.

The table contains 134 non-identity entries in 14 groups. The mapping stage takes O(n) time and O(1) fixed table memory excluding output, with a bounded lookup per scalar. NFC has its own implementation-dependent cost. No general streaming guarantee across arbitrary chunk boundaries. For standard Vietnamese orthography the output is ASCII for Vietnamese letters and idempotent; arbitrary mixed or malformed combining sequences may retain marks and are not necessarily NFC or idempotent (e.g. ă + acute + acute). Other languages sharing mapped letters are also affected. NFC can change other canonically equivalent characters. Not reversible; not a CVNSS4.0 encoder. No assertion of algorithmic novelty or exclusive rights to Unicode normalization or table mapping.

Conformance: exact scalar equality with spec/gold.json, plus mapping table equality. Unicode normalization follows the runtime's Unicode data version; cross-runtime equality for newly assigned characters requires matched Unicode versions. See https://unicode.org/reports/tr15/.
