import {fold} from "../js/index.js";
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
 constructor(){this.worker=new globalThis.RestorationAdapters.LocalRestorer(new URL("./restorer-worker.js",import.meta.url));}
 async restore(text,opts={}){fold(text);return verifyRestoration(text,await this.worker.restore(text,opts));}
}
