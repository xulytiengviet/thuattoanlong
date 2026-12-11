# Application patterns
Search: store original text and a folded search key. For case-insensitive search, apply a separate consistent case policy to both key and query. Example: "Đại học" → "Dai hoc".
ETL: retain original, algorithm ID and version; derive folded column. Do not overwrite original.
NLP: use as optional auxiliary feature; collisions ("ma", "má", "mà") make it unsuitable as a lossless encoding.
CVNSS4.0: branch from original Unicode; do not feed folded text into the lossless/structured encoding path.
Security: not a sanitizer, not an identifier uniqueness guarantee, not a confusable detector.
