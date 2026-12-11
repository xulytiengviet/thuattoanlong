# Long SDK v1.2
Node >=22, modern browser. Install from source: npm install ./sdk/js (from repository root). Registry publication not yet performed.
```js
import {fold,foldMany,sameBase} from "long-vn-fold";
import {pack,unpack} from "long-vn-fold/reversible";
import {LongRestorer} from "long-vn-fold/restore";
const engine=new LongRestorer();
console.log(fold("Đất nước"));
console.log((await engine.restore("Toi yeu tieng Viet.")).restored);
console.log(await unpack(await pack("Tôi yêu tiếng Việt.")));
engine.close();
```
Browser: serve package assets over HTTP localhost or HTTPS; import restore/browser.js directly, or configure bundler to copy restore worker, core and models retaining relative paths; workerURL override supported. Node model loads once, no external HTTP. Browser instance is latest-request-wins, use separate instances for independent concurrent calls; Node accepts concurrent requests but computation is synchronous on event loop after loading. AbortSignal is checked before/after model load, not interrupting synchronous decoding. Confidence levels are heuristic. See restore/SOURCES.md. Pack/unpack hashes verify corruption, not authenticity; NFC round-trip only. MIT fold, Apache-2.0 restore/REV. CLI: longfold fold "Đất nước".
