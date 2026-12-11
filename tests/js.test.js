import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fold } from "../sdk/js/index.js";
const gold=JSON.parse(readFileSync(new URL("../spec/gold.json",import.meta.url),"utf8"));
test("GOLD",()=>{for(const v of gold.vectors)assert.equal(fold(v.input),v.expected,JSON.stringify(v));});
test("invalid",()=>{assert.throws(()=>fold("\ud800"));assert.throws(()=>fold(null));});
