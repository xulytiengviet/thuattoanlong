#!/usr/bin/env node
import {fold,VERSION} from "../index.js";
import {pack,unpack} from "../reversible.js";
import {LongRestorer} from "../restore/node.js";
import {readFileSync} from "node:fs";
try{
 const [cmd,...args]=process.argv.slice(2);
 if(cmd==="--version"){console.log(VERSION);}
 else if(!["fold","restore","pack","unpack"].includes(cmd)){console.log("longfold <fold|restore|pack|unpack> [text]; omit text to read UTF-8 stdin");if(cmd&&cmd!=="--help")process.exitCode=2;}
 else{
 const s=args.length?args.join(" "):new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(readFileSync(0));
 let out;
 if(cmd==="fold")out=fold(s);
 if(cmd==="pack")out=JSON.stringify(await pack(s));
 if(cmd==="unpack")out=await unpack(JSON.parse(s));
 if(cmd==="restore"){const e=new LongRestorer();try{out=(await e.restore(s)).restored;}finally{e.close();}}
 process.stdout.write(out);
 }
}catch(e){console.error(e.message);process.exitCode=1;}
