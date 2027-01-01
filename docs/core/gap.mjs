/** Find uninterrupted free windows shared by everyone on a single day. */
function minute(time) {
  if (typeof time !== 'string' || !/^(?:[01]\d|2[0-3]):[0-5]\d$|^24:00$/.test(time))
    throw new Error('Expected HH:MM on a 24-hour clock');
  return Number(time.slice(0, 2)) * 60 + Number(time.slice(3));
}

function interval(pair) {
  if (!Array.isArray(pair) || pair.length !== 2) throw new Error('Expected a time pair');
  const [start, end] = pair.map(minute);
  if (start >= end) throw new Error('End must follow start on the same day');
  return [start, end];
}

function clock(value) {
  return [Math.floor(value / 60), value % 60].map(n => String(n).padStart(2, '0')).join(':');
}

export function gaps(plan, duration, buffer = 0) {
  if (![duration, buffer].every(n => Number.isInteger(n) && n >= 0 && n <= 1440) || !duration)
    throw new Error('Use a positive duration and nonnegative buffer in whole minutes up to 1440');
  const [start, end] = interval(plan?.window);
  const busy = plan.busy;
  if (!busy || typeof busy !== 'object' || Array.isArray(busy) || !Object.keys(busy).length)
    throw new Error('Provide a busy schedule for at least one person');
  const blocks = Object.values(busy).flatMap(schedule => {
    if (!Array.isArray(schedule)) throw new Error('Each schedule must be an array');
    return schedule.map(interval);
  }).sort(([a], [b]) => a - b);

  // A single cursor merges overlapping blocks across all participants.
  const result = [];
  let cursor = start;
  function record(until) {
    if (until - cursor >= duration)
      result.push({ from: clock(cursor), until: clock(until), latestStart: clock(until - duration) });
  }
  for (const [a, b] of blocks) {
    record(Math.min(end, a - buffer));
    cursor = Math.max(cursor, b + buffer);
    if (cursor >= end) return result;
  }
  record(end);
  return result;
}
