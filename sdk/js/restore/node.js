import {readFile} from "node:fs/promises";
import {gunzipSync} from "node:zlib";
import {createHash} from "node:crypto";
import {fold} from "../index.js";
import {verifyRestoration} from "./browser.js";
export const MODEL_SHA256="c00688e86f93c9db54db55e209c51f5318543f0692d4e46b73ec9a0e5898eecc";
let loading;
export class LongRestorer {
 constructor(){this.closed=false;}
 async restore(text,{cautious=false,signal}={}){
  if(this.closed)throw Error("Restorer closed");fold(text);signal?.throwIfAborted();
  if(!loading)loading=readFile(new URL("./models/underthesea-bigram-v1.json.gz",import.meta.url)).then(bytes=>{
   if(createHash("sha256").update(bytes).digest("hex")!==MODEL_SHA256)throw Error("Model checksum mismatch");
   return new globalThis.RestorationCore.BigramRestorer(JSON.parse(gunzipSync(bytes)));
  }).catch(e=>{loading=undefined;throw e;});
  const engine=await loading;signal?.throwIfAborted();if(this.closed)throw Error("Restorer closed");
  return verifyRestoration(text,engine.restore(text,{cautious}));
 }
 close(){this.closed=true;}
}
