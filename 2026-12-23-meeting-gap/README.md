# Meeting Gap

Find every stretch of time when everyone is free, plus the latest you can start and still finish on time. Runs locally with Node.js 18+ and no dependencies.

## Try it

Ari, Bo and Cy need 45 minutes together. Leave 10 minutes on either side of existing meetings.

```sh
node find.mjs plan.json 45 10
```

```text
10:10–11:20  latest start 10:35
12:10–13:00  latest start 12:15
```

In the first window, start anywhere from 10:10 through 10:35. Starting at 10:35 ends the meeting at 11:20, ten minutes before Ari’s next appointment.

## Use your schedule

Copy [plan.json](plan.json). Set the shared working window and give each person a list of busy time pairs. Use an empty list for a free day. Labels can be anonymous.

- Use one day and one time zone. Times use HH:MM, with 24:00 allowed as the end of the day.
- The first number is the required duration in minutes. The optional second number adds a buffer around busy periods, including those just outside the window.
- Overlapping appointments are combined. The tool prints each available window once. It does not book anything.

Try `node find.mjs plan.json 60` to see openings without a buffer. Invalid input exits with status 2. Run `node --test gap.test.mjs` to check the example and edge cases.

## Get started

Clone the repository once, then open this project folder:

```sh
git clone https://github.com/haseeb0033/daily-tools.git
cd daily-tools/2026-12-23-meeting-gap
```

## Visual walkthrough

![Meeting Gap: Busy periods, Find shared gaps, Expected windows](docs/workflow.svg)

*Illustration of documented CLI example • no meeting is booked.*

## Working browser demo

[Open live demo](https://haseeb0033.github.io/daily-tools/#meeting) — genuine local browser computation; no sign-in. Default inputs are invented. Preserve all documented limitations. Python-based tools download the pinned Pyodide runtime first; AI demos run derived model inference locally.
