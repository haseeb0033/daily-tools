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

## Installation and project previews

Install Git and the runtime for your selected project, then clone the collection:

```sh
git clone https://github.com/haseeb0033/daily-tools.git
cd daily-tools
```

Python utilities use Python 3.8+ (standard library); the ML/CV studies use Python 3.12 and their own requirements. Meeting Gap requires Node.js 18+. The MCP projects need Python and dependencies listed in their individual READMEs. Run each project from its own folder. Local command examples, tests and expected outputs or measured results are described there. The preview images show a labeled conceptual workflow or a documented synthetic demo, not production screenshots unless explicitly stated.

| Project | Visual preview |
| --- | --- |
| [mcp pr agent](./2026-12-27-mcp-pr-agent/) | [Workflow illustration](./2026-12-27-mcp-pr-agent/docs/workflow.svg) |
| [review triage](./2026-12-27-review-triage/) | [Workflow illustration](./2026-12-27-review-triage/docs/workflow.svg) |
| [form deskew](./2026-12-27-form-deskew/) | [Synthetic receipt comparison](./2026-12-27-form-deskew/comparison.png) |
| [steel review](./2026-12-26-steel-review/) | [Synthetic review desk](./2026-12-26-steel-review/demo.png) |
| [mcp sentiment review](./2026-12-27-mcp-sentiment-review/) | [Workflow illustration](./2026-12-27-mcp-sentiment-review/docs/workflow.svg) |
| [csv check](./2026-12-21-csv-check/) | [Workflow illustration](./2026-12-21-csv-check/docs/workflow.svg) |
| [trip settle](./2026-12-21-trip-settle/) | [Workflow illustration](./2026-12-21-trip-settle/docs/workflow.svg) |
| [caption shift](./2026-12-22-caption-shift/) | [Workflow illustration](./2026-12-22-caption-shift/docs/workflow.svg) |
| [meeting gap](./2026-12-23-meeting-gap/) | [Workflow illustration](./2026-12-23-meeting-gap/docs/workflow.svg) |
| [recipe scale](./2026-12-24-recipe-scale/) | [Workflow illustration](./2026-12-24-recipe-scale/docs/workflow.svg) |
| [contrast pick](./2026-12-25-contrast-pick/) | [Workflow illustration](./2026-12-25-contrast-pick/docs/workflow.svg) |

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

- [Sentiment Evidence MCP](./2026-12-27-mcp-sentiment-review/) — Inspect transparent English sentiment and an abstention-based review route.
- [Read-only PR Agent](./2026-12-27-mcp-pr-agent/) — Recommend review templates and preview caller-supplied CI notifications without sending them.

## Live interactive demos

- [2026-12-26-steel-review](https://haseeb0033.github.io/daily-tools/#steel)
- [2026-12-27-review-triage](https://haseeb0033.github.io/daily-tools/#urdu)
- [2026-12-27-form-deskew](https://haseeb0033.github.io/daily-tools/#deskew)
- [2026-12-21-csv-check](https://haseeb0033.github.io/daily-tools/#csv)
- [2026-12-21-trip-settle](https://haseeb0033.github.io/daily-tools/#trip)
- [2026-12-22-caption-shift](https://haseeb0033.github.io/daily-tools/#caption)
- [2026-12-23-meeting-gap](https://haseeb0033.github.io/daily-tools/#meeting)
- [2026-12-24-recipe-scale](https://haseeb0033.github.io/daily-tools/#recipe)
- [2026-12-25-contrast-pick](https://haseeb0033.github.io/daily-tools/#contrast)

All nine routes were exercised using invented examples. Existing MCP services retain their deployed links.
