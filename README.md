# Daily Tools

Small utilities for everyday tasks. Each project includes an example and tests.

## Start here — AI and engineering work samples

Choose a project relevant to your technical interests. Each link points directly to the source and documented evaluation or demo; these are portfolio prototypes, not claims of production deployment.

| Focus | Work sample | What to inspect |
| --- | --- | --- |
| Agentic AI / MCP | [Read-only PR Agent](./2026-12-27-mcp-pr-agent/) | Tools, resources, prompts, dry-run notifications and local tests |
| NLP | [Roman Urdu Review Triage](./2026-12-27-review-triage/) | Held-out comparison of word and character features, review queue tradeoffs |
| Computer vision | [Form Deskew](./2026-12-27-form-deskew/) | Before/after synthetic receipt experiment, conservative refusal checks |
| ANN / evaluation | [Steel Defect Review Queue](./2026-12-26-steel-review/) | ANN vs random forest and human-review thresholds |
| MCP / NLP | [Sentiment Evidence MCP](./2026-12-27-mcp-sentiment-review/) | Explainable feedback tools and baseline comparison |
| Software QA | [Bug-to-Ticket](https://github.com/haseeb0033/bug-to-ticket) | Browser-local log evidence and regression checks |

See the individual READMEs for setup, limitations, and AI-assisted development attribution.

## Projects

- [CSV Check](./2026-12-21-csv-check/) — Validate headers, detect uneven rows, and flag missing or duplicate keys before importing a CSV. Requires Python 3.8+ and no external packages.
- [Trip Settle](./2026-12-21-trip-settle/) — Split shared expenses across different groups and calculate who owes whom, down to the cent.
- [Caption Shift](./2026-12-22-caption-shift/) — Correct early or late SRT subtitles with a millisecond offset while preserving the original file.
- [Meeting Gap](./2026-12-23-meeting-gap/) — Find shared free time and the latest possible meeting start, with optional breaks between appointments.
- [Recipe Scale](./2026-12-24-recipe-scale/) — Resize recipes with exact fractions and combine repeated ingredients into one shopping list.
- [Contrast Pick](./2026-12-25-contrast-pick/) — Rank text colors against a background and check WCAG AA or AAA contrast thresholds.
- [Steel Defect Review Queue](./2026-12-26-steel-review/) — Compare an ANN with a random forest and route uncertain steel fault labels to human review.
- [Review Triage Lab](./2026-12-27-review-triage/) — Measure the tradeoff between Roman Urdu negative feedback recall and reviewer workload.
- [Form Deskew](./2026-12-27-form-deskew/) — Correct tilted receipt text with local projection votes and defer inconsistent scans.
