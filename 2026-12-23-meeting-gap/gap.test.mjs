import test from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { gaps } from './gap.mjs';

const plan = (...events) => ({ window: ['09:00', '10:00'], busy: { A: events } });
const cli = (...args) => spawnSync(process.execPath, ['find.mjs', ...args],
  { cwd: new URL('.', import.meta.url), encoding: 'utf8' });

test('documented example merges schedules and applies buffers', () => {
  const run = cli('plan.json', '45', '10');
  assert.equal(run.status, 0);
  assert.equal(run.stdout, '10:10–11:20  latest start 10:35\n12:10–13:00  latest start 12:15\n');
});
test('exact fit', () => {
  assert.deepEqual(gaps(plan(), 60), [{from:'09:00', until:'10:00', latestStart:'09:00'}]);
});
test('nested meetings cannot reopen a blocked interval', () => {
  assert.deepEqual(gaps(plan(['09:10','09:20'], ['08:00','09:55']), 10), []);
});
test('outside meetings can affect window edges', () => {
  assert.deepEqual(gaps(plan(['08:00','08:55'], ['10:05','11:00']), 50, 10),
    [{from:'09:05', until:'09:55', latestStart:'09:05'}]);
});
test('multiple openings through midnight', () => {
  const day = {window:['22:00','24:00'], busy:{A:[['22:30','23:00']]}};
  assert.deepEqual(gaps(day, 30).map(w => w.latestStart), ['22:00','23:30']);
});
test('rejects malformed or overnight intervals', () => {
  for (const pair of [['09:60','10:00'], ['23:00','01:00'], ['24:01','24:02'], []])
    assert.throws(() => gaps(plan(pair), 30));
});
test('invalid duration fails at the command line', () => {
  assert.equal(cli('plan.json', '0').status, 2);
});
