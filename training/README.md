# Kaggle data optimization pipeline
Dataset: https://www.kaggle.com/datasets/ngwkhai/vietnamese-diacritics-dataset
License, file schema and actual version not verified at integration time; no raw data or trained weights redistributed. Training requires Python 3.10+ for KaggleHub, runtime SDK unchanged. Use explicit version, inspect files and confirm permission before processing.
```sh
python -m pip install -r training/requirements.txt
python training/kaggle_pipeline.py download
# Repeat with --version N (actual version displayed on Kaggle)
python training/kaggle_pipeline.py inspect PATH_TO_DATASET
```
Choose actual file and columns from inspection; placeholders below are not claimed schema:
```sh
python training/kaggle_pipeline.py prepare PATH_TO_FILE data-kaggle/prepared --version N --target-col ACCENTED_COLUMN --source-col UNACCENTED_COLUMN --license-note "confirmed license and source rights"
python training/kaggle_pipeline.py train data-kaggle/prepared experiments/kaggle-v1
python training/kaggle_pipeline.py evaluate data-kaggle/prepared experiments/kaggle-v1/long-kaggle-bigram.json.gz --sha256 HASH_FROM_MODEL_JSON --report experiments/kaggle-v1/valid-report.json
```
For TXT (accented lines) omit column arguments. For CSV/TSV/JSONL target column required, source column optional; when supplied exact pair invariance required. Other formats must be explicitly converted. Output dirs must be new; create parent folders automatically. Dedup exact NFC target on disk; all identical normalized folded groups share split, including ambiguity pairs. Near duplicates and related documents can still leak: use external independent test or document-group split where available. Respect official split if present; do not train on an official test file. Evaluation sample first N deterministic sorted rows, not representative by default; evaluate validation to choose thresholds, freeze model, test once with --split test. Existing baseline can have corpus overlap, so external test is needed for definitive conclusions.
Training estimates counts, prunes vocabulary/bigrams, preserves adjacency and produces deterministic gzip for fixed Python/zlib/input/config. Unigram count memory scales with unique tokens; bigrams use SQLite disk aggregation. Output model can be loaded by Python SDK via LongRestorer.from_model(path,sha256=...). Trusted local model only; SHA checks integrity not authenticity. Browser/Node bundled model unchanged. No claimed increase until measured on actual dataset. Do not promote or redistribute candidate until license, independent quality, latency, size and security review pass.
