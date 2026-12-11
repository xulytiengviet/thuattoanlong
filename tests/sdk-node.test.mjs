import assert from "node:assert/strict";
import {fold,foldMany,sameBase,VERSION} from "long-vn-fold";
import {pack,unpack} from "long-vn-fold/reversible";
import {LongRestorer} from "long-vn-fold/restore";
assert.equal(VERSION,"1.2.0");
assert.equal(fold("Đất nước"),"Dat nuoc");
assert.deepEqual(foldMany(["má","mã"]),["ma","ma"]);
assert.equal(sameBase("má","mã"),true);
const p=await pack("Tôi yêu tiếng Việt. 😊");
assert.equal(await unpack(JSON.parse(JSON.stringify(p))),"Tôi yêu tiếng Việt. 😊");
const engine=new LongRestorer();
for(const [x,y] of [["Toi yeu tieng Viet.","Tôi yêu tiếng Việt."],["Hom nay troi dep qua","Hôm nay trời đẹp quá"],["Toi mua doi dep moi.","Tôi mua đôi dép mới."],["search for the test","search for the test"],["https://a.vn/abc A123 test@gmail.com","https://a.vn/abc A123 test@gmail.com"],["xyzzy","xyzzy"],["",""]]){
 const result=await engine.restore(x);assert.equal(result.restored,y);assert.equal(fold(result.restored),fold(x));
}
engine.close();await assert.rejects(()=>engine.restore("abc"));
console.log("Installed npm SDK PASS");
