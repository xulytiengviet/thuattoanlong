# LONG-NEURAL — experimental hybrid
Source: [Nguyen Thai Duong, 2022](https://github.com/duongntbk/restore_vietnamese_diacritics/tree/7985e9d1dc92f09b012c70db4b2414c5a438391c), MIT notice in sdk/python/longfold/neural/LICENSE-DUONG.txt. Upstream encoder-decoder uses word-level TextVectorization, autoregressive argmax, external Keras checkpoint and pickle vectorization. README reports validation 94.26%, test 94.05% after 50 epochs; metric is upstream accuracy, not a comparable sentence exact match. No upstream code weights or data downloaded; architecture inspiration: position embedding, attention, residual, FFN. Original source uses old-newspapers corpus, not the ngwkhai dataset.
Adaptation: encoder-only character classifier, 18 logits per position, valid variant index selected using LONG-FOLD groups, low-margin fallback to local Bigram, preserves protected spans, verifies folded equality. Padding and unselected overlap positions receive zero sample weight; weighted metric is not constrained decoding accuracy. Fixed-window overlap, no free generation. No pickle. Model trained on prepared train/valid JSONL, held-out test evaluated separately. No claim of accuracy improvement until measured. JS/browser defaults unchanged.
## Run (Python 3.11 recommended)
```sh
python -m pip install -r training/requirements-neural.txt
python training/train_transformer.py data-kaggle/prepared experiments/transformer-v1 --epochs 10
python training/kaggle_pipeline.py evaluate data-kaggle/prepared experiments/transformer-v1/long-transformer.keras --backend neural --sha256 HASH_FROM_MODEL_JSON --report experiments/transformer-v1/valid-report.json
```
Use same split/limit for baseline and candidate; tune margin on validation only. Test once on held-out split. Model path trusted local archive, safe_mode not sandbox. Seed and deterministic ops do not guarantee identical results across hardware/TF versions. Optional TensorFlow CI is manual; default CI tests the pure contract. No model trained in this integration. Upstream checkpoint not imported (external license/provenance and pickle review required).
```python
from longfold.neural import NeuralRestorer
engine = NeuralRestorer.from_model("experiments/transformer-v1/long-transformer.keras", sha256_expected="HASH_FROM_MODEL_JSON")
print(engine.restore("Toi yeu tieng Viet.")["restored"])
```
