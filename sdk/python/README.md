# Long SDK Python v1.2
Python 3.9+; no runtime third-party dependencies. Install from repository root: pip install ./sdk/python.
```python
from longfold import fold,fold_many,same_base
from longfold.restore import restore
from longfold.reversible import pack,unpack
print(fold("Đất nước"))
print(restore("Toi yeu tieng Viet.")["restored"])
print(unpack(pack("Tôi yêu tiếng Việt.")))
```
CLI: python -m longfold fold "Đất nước". Model included in wheel, verified SHA-256, lazy process cache. Python tokenizer conservatively protects non-ASCII words; not a promise of identical predictions across languages. Confidence levels are heuristic. No external HTTP. Fold is lossy; reversible requires packet and normalizes NFC. See bundled model licenses and SOURCES.md. Registry publication not yet performed.
