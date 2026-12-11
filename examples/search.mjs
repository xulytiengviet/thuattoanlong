import {fold} from "../sdk/js/index.js";
import assert from "node:assert/strict";
const documents=["Đại học Quốc gia","Trường Đại học Sư phạm","Nghiên cứu tiếng Việt","Đất nước Việt Nam"];
const key=s=>fold(s).toLowerCase();
const index=documents.map(original=>({original,key:key(original)}));
export function search(query){const q=key(query);return index.filter(r=>r.key.includes(q)).map(r=>r.original);}
assert.equal(search("dai hoc").length,2);
console.log(JSON.stringify(search(process.argv.slice(2).join(" ")||"dai hoc"),null,2));
