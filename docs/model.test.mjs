// Run: node docs/model.test.mjs (Node 18+).
// Synthetic fixtures obtained from the Python triage.clean reference.
// Existing exported model parameters are used; no training or corpus download.
import fs from 'node:fs';
import zlib from 'node:zlib';
import assert from 'node:assert/strict';
import {clean, urduPredict} from './model.mjs';
const model=JSON.parse(zlib.gunzipSync(Buffer.concat(Array.from({length:8},(_,i)=>fs.readFileSync(new URL('urdu-model.part'+i,import.meta.url))))));
const cases=[
 ['@édelivery service kharab hai','service kharab hai'],
 ['@علیdelivery service kharab hai','service kharab hai'],
 ['@user_123 service kharab hai','service kharab hai'],
 ['service achi hai','service achi hai'],
 ['service achi nahi hai','service achi nahi hai'],
 ['boht acha hy','bohat acha hai'],
 ['bohat acha hai','bohat acha hai'],
 ['اردو',''],
 ['https://example.com/path service achi hai','service achi hai'],
 ['12345','']
];
for (const [raw, expected] of cases) {
 assert.equal(clean(model,raw), expected);
 assert.deepEqual(urduPredict(model,raw),urduPredict(model,expected));
}
for (const [raw,expected] of [['service achi hai',.0374],['service achi nahi hai',.3780]]) {
 assert.ok(Math.abs(urduPredict(model,raw)[0]-expected)<.00005);
}
assert.equal(urduPredict(model,'اردو'),null);
assert.equal(urduPredict(model,'12345'),null);
console.log('10 normalization fixtures and 4 reference/safeguard assertions passed.');
