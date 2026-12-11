import {fold} from "../sdk/js/index.js";
import {readFileSync} from "node:fs";
const args=process.argv.slice(2);
try { const text=args.length?args.join(" "):new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(readFileSync(0)); process.stdout.write(fold(text)); }
catch(e){console.error(e.message);process.exitCode=1;}
