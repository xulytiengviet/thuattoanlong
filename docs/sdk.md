# Long SDK v1.2.0 — Developer API
Long Ngo · source distributions · no runtime dependency for JS/Python.
## Compatibility
Algorithm LONG-VN-FOLD 1.0.0 and packet LONG-REV-1 are stable. SDK 1.2.0 follows SemVer independently. Node >=22; Python >=3.9; browser HTTPS/localhost, modern Web Worker, Web Crypto and DecompressionStream. C/C++/Rust/C#/Java/Kotlin/Go/PHP/Ruby/R/Swift remain fold-only ports, not full restore SDKs.
## Install now (source, not public registry)
```sh
git clone https://github.com/xulytiengviet/thuattoanlong.git
cd thuattoanlong
npm install ./sdk/js
python -m pip install ./sdk/python
```
Use either package as appropriate. Build package: npm pack ./sdk/js; python -m pip wheel ./sdk/python --no-deps -w dist. CI builds installable tarball and wheel.
## API contract
| Operation | JS | Python | Contract |
|---|---|---|---|
| Remove diacritics | fold(text) | fold(text) | deterministic, lossy |
| Batch fold | foldMany(texts) | fold_many(texts) | ordered array/list |
| Base comparison | sameBase(a,b) | same_base(a,b) | case-sensitive folded equality |
| Context restore | LongRestorer.restore(text,opts) | restore(text,cautious=False) | statistical suggestion, no guarantee original |
| Raw reversible | encode/decode | encode/decode | NFC with valid sidecar |
| Verified reversible | await pack/unpack | pack/unpack | SHA-256 over NFC UTF-8 |
| SDK version | VERSION | __version__ | 1.2.0 |
Input strings only; invalid Unicode rejected. Null is invalid; empty string accepted. Fold/REV output Unicode, not ASCII sanitization. No implicit case folding, punctuation rewriting or whitespace removal. Exceptions propagate on malformed data or missing/corrupted model. Restoration can return rejected=true and original input; review before using. levels and optional review/unknown/ambiguous fields are heuristic, not calibrated probabilities.
## JS/TS
```js
import {fold, sameBase} from "long-vn-fold";
import {LongRestorer} from "long-vn-fold/restore";
import {pack,unpack} from "long-vn-fold/reversible";
const engine = new LongRestorer();
try {
  console.log(fold("Đất nước Việt Nam"));
  const result = await engine.restore("Toi yeu tieng Viet.", {cautious:false});
  console.log(result.restored, result.review);
  const packet = await pack("Tôi yêu tiếng Việt.");
  console.log(await unpack(JSON.parse(JSON.stringify(packet))));
} finally { engine.close(); }
```
Browser direct ESM: use sdk/js/index.js and sdk/js/restore/browser.js, keep worker/core/model relative assets; configure bundler copy assets if necessary. Browser latest-request-wins; independent concurrent requests need separate instances. Node executes CPU decoding synchronously after lazy model load, so offload long inputs to worker threads if needed.
## Python
```python
from longfold import fold,same_base
from longfold.restore import restore
from longfold.reversible import pack,unpack
print(fold("Đất nước"))
print(restore("Toi yeu tieng Viet.")["restored"])
print(unpack(pack("Tôi yêu tiếng Việt.")))
```
Python restoration port protects non-ASCII words conservatively; same model and scoring, not guaranteed identical predictions across languages. Cache is process-local. Do not use restoration for lossless reconstruction.
## CLI
```sh
longfold fold "Đất nước"
longfold restore "Toi yeu tieng Viet."
longfold pack "Tôi yêu tiếng Việt."
```
Use stdin for exact whitespace and packet JSON: longfold pack < original.txt > packet.json; longfold unpack < packet.json > restored.txt. Node and Python CLI share name; install one per environment or invoke python -m longfold / node sdk/js/bin/longfold.mjs.
## Security and licenses
No telemetry, no external inference, no pickle. Model checksum pinned. SHA is corruption detection, not authentication or encryption. Set app-specific size limits for untrusted input. Root MIT fold; inherited decoder/REV Apache-2.0, included notices. Native ports retain existing licenses.
## Release
No npm/PyPI publication or GitHub Release implied. CI artifacts are built from source after checks; see Actions. See SPEC.md and reversible.md for normative contracts.
