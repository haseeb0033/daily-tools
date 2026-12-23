import { readFileSync } from 'node:fs';
import { gaps } from './gap.mjs';

try {
  const [file, duration, buffer = '0', ...extra] = process.argv.slice(2);
  if (!file || extra.length || ![duration, buffer].every(x => /^\d+$/.test(x)))
    throw new Error('Usage: node find.mjs plan.json minutes [buffer]');
  const plan = JSON.parse(readFileSync(file, 'utf8'));
  const windows = gaps(plan, Number(duration), Number(buffer));
  if (!windows.length) console.log('No shared opening');
  for (const w of windows)
    console.log(`${w.from}–${w.until}  latest start ${w.latestStart}`);
} catch (error) {
  console.error(error.message);
  process.exitCode = 2;
}
