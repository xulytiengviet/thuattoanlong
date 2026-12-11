import {fold} from "../index.js";
import "./restorer-core.js";
import "./restorers.js";
export function verifyRestoration(input,result){
 if(typeof result?.restored!=="string" || fold(result.restored)!==fold(input)){
  return {restored:input,backend:"local-ngram",rejected:true,review:["Không bảo toàn LONG-VN-FOLD; giữ nguyên đầu vào."]};
 }
 try{globalThis.RestorationCore.validateAI(input,result.restored);}catch{
  return {restored:input,backend:"local-ngram",rejected:true,review:["Phần văn bản được bảo vệ đã thay đổi; giữ nguyên đầu vào."]};
 }
 return result;
}
export class LongRestorer{
 constructor({workerURL=new URL('./restorer-worker.js',import.meta.url)}={}){this.worker=new globalThis.RestorationAdapters.LocalRestorer(workerURL);this.closed=false;}
 close(){if(this.closed)return;this.closed=true;for(const task of this.worker.pending.values()){task.cleanup();task.reject(new DOMException('Closed','AbortError'));}this.worker.pending.clear();this.worker.worker.terminate();}
 async restore(text,opts={}){if(this.closed)throw Error('Restorer closed');fold(text);return verifyRestoration(text,await this.worker.restore(text,opts));}
}
