import {retrieve, answer} from "./index.mjs";
import assert from "node:assert/strict";
const check = assert.ok;
const docs = [{id:"policy",text:"Orders can be returned within 14 days.\n\nShipping takes five days."}];
check(retrieve("How long is shipping?",docs)[0].source === "policy#2");
check((await answer("Quantum mechanics?",docs)).citations.length === 0);
check((await answer("When is shipping?",docs, async () => ({answer:"Soon",citations:["fake"]}))).citations.length === 0);
console.log(JSON.stringify(await answer("When is shipping?",docs),null,2));
