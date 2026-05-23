\# Seeds Academy Lead Concierge



An AI agent that turns Meta lead form submissions into personalized email drafts — built for a real client of \[DigiLift](https://digilift.ai), a digital marketing agency serving preschools and daycare centers in Northern Virginia.



\## The problem



Daycare and preschool owners run Facebook/Instagram lead ads, then drown in 10–30+ inquiries a week that all need warm, personalized responses. Generic templates feel cold. Manual replies eat hours. Late responses lose enrollments — research suggests lead response time over an hour can drop conversion rates significantly.



For \*\*Seeds Academy\*\* (an active DigiLift client running Summer Camp 2026 and School Year 2026-2027 campaigns), the team needed a way to acknowledge every lead within minutes, with copy warm enough to actually convert.



\## What this agent does



\*\*Production pipeline:\*\* Meta Lead Ads → Make.com automation → Google Sheets → AI Agent → Email drafts



The Seeds Academy team already has Meta lead forms wired into Google Sheets via Make.com — every new inquiry lands in a sheet within seconds of submission. This agent is the next link in the chain: it reads new leads, generates personalized email drafts, and saves them for the team to review and send.



Given a batch of leads (currently from a CSV export; Phase 2 reads the upstream Google Sheet directly), the agent:



1\. \*\*Parses the lead data\*\* — Meta exports as UTF-16 tab-separated files mislabeled `.csv`; the loader auto-detects format and handles both real exports and sanitized UTF-8 CSVs.

2\. \*\*Loops through every lead\*\* and extracts parent name, child name, child age, and originating campaign.

3\. \*\*Generates a personalized email draft\*\* using Claude (via the Claude Agent SDK), adapting tone and content to the child's age — a draft for a 3-year-old reads differently than one for a 5-year-old.

4\. \*\*Handles messy real-world data gracefully\*\* — when a parent enters multiple children in one form field, the agent addresses all of them by name rather than crashing.

5\. \*\*Saves drafts to a Markdown file\*\* with each lead's contact info attached, ready for the team to review and send from Gmail.



\## Example output



For a lead from Casey Hughes inquiring about her 3-year-old Noah:



> \*\*Subject:\*\* Welcome to Seeds Academy, Casey!

>

> Hi Casey,

>

> Thank you so much for reaching out about Noah! We're thrilled you're considering Seeds Academy here in Ashburn...

>

> At three years old, Noah is at such a wonderful age for exploration, friendships, and play-based learning...



See \[`sample\_drafts.md`](sample\_drafts.md) for the full set of 20 generated drafts on sanitized data.



\## Architecture



```

Meta Lead Ads

&#x20;    │

&#x20;    ▼

Make.com automation

&#x20;    │

&#x20;    ▼

Google Sheets ──────┐

&#x20;    │              │

&#x20;    ▼              ▼

CSV export      \[Phase 2: direct read]

&#x20;    │              │

&#x20;    └──────┬───────┘

&#x20;           ▼

&#x20;    ┌──────────────┐

&#x20;    │ load\_leads() │  ← detects UTF-16 TSV vs UTF-8 CSV

&#x20;    └──────┬───────┘

&#x20;           ▼

&#x20;    ┌──────────────┐

&#x20;    │  For each    │

&#x20;    │    lead:     │

&#x20;    └──────┬───────┘

&#x20;           ▼

&#x20;    ┌──────────────────────────┐

&#x20;    │  draft\_reply()           │

&#x20;    │   → Claude Agent SDK     │

&#x20;    │   → personalized prompt  │

&#x20;    │   → returns email text   │

&#x20;    └──────┬───────────────────┘

&#x20;           ▼

&#x20;    ┌──────────────┐

&#x20;    │  drafts.md   │  ← human reviews \& sends

&#x20;    └──────────────┘

```



\## Tech stack



\- \*\*Python 3.12\*\*

\- \*\*Claude Agent SDK\*\* (`claude-agent-sdk`) — orchestration layer on Claude Code

\- \*\*Anthropic Claude\*\* — language model powering the drafts

\- \*\*Standard library only\*\* — `csv`, `anyio` — no heavyweight frameworks (LangChain etc. are overkill for single-purpose agents)



\## How to run it



```bash

\# One-time setup

pip install claude-agent-sdk

npm install -g @anthropic-ai/claude-code

setx ANTHROPIC\_API\_KEY "sk-ant-..."



\# Then in a fresh terminal:

cd digilift-agent

python lead\_concierge.py

```



The agent reads `summer\_camp\_leads\_sanitized.csv` by default. To run on a real Meta export, change the `INPUT\_FILE` constant in `lead\_concierge.py`.



\## Repo structure



```

digilift-agent/

├── lead\_concierge.py                 ← main agent script

├── sanitize\_leads.py                 ← PII scrubber for portfolio safety

├── agent.py                          ← minimal "hello world" agent (starter)

├── summer\_camp\_leads\_sanitized.csv   ← safe demo data (fake names/emails/phones)

├── sample\_drafts.md                  ← curated demo output (3 sample drafts)

├── README.md                         ← you are here

└── .gitignore                        ← blocks real PII from ever being committed

```



\## Data privacy



The real Seeds Academy lead form data — containing actual parents' names, emails, and phone numbers — never leaves the developer's local machine. The repo ships only with `summer\_camp\_leads\_sanitized.csv`, generated by `sanitize\_leads.py`, which replaces all PII with reserved-domain (`@example.com`) and reserved-prefix (`+1555…`) fake data while preserving the structural fidelity needed to demo the agent.



`.gitignore` enforces this — real exports cannot be accidentally committed.



\## Design choices worth flagging



\- \*\*Human-in-the-loop, not auto-send.\*\* The agent drafts; the human reviews and sends. A wrong auto-sent email costs a client relationship; a draft just needs editing.

\- \*\*Per-lead error isolation.\*\* If one lead's draft fails (API hiccup, weird data), the others still complete. The failure gets logged in the output rather than crashing the run.

\- \*\*Defensive file handling.\*\* The loader auto-detects UTF-16 TSV vs UTF-8 CSV — because real platform exports (Meta, Salesforce, etc.) lie about their format, and the code should not.

\- \*\*Deterministic sanitization.\*\* `sanitize\_leads.py` seeds the random generator per row, so the same input row always produces the same fake identity — useful for reproducibility in demos.

\- \*\*No framework overhead.\*\* The Claude Agent SDK handles the loop; LangChain or CrewAI would add abstraction without adding capability for a single-purpose agent.



\## Roadmap



\*\*Phase 1 (shipped):\*\* CSV-based ingestion, per-lead personalized drafts, sanitization tooling, Markdown output.



\*\*Phase 2 (in progress):\*\* Read leads directly from the Google Sheet that Make.com pipes Meta forms into — eliminating the manual CSV export step. The agent runs on a schedule, polling for new rows and drafting replies automatically.



\*\*Phase 3 (planned):\*\* Wire MCP servers for Gmail (save drafts directly to the team's inbox) and Google Calendar (offer concrete tour times based on real availability). Write status back to the sheet so leads are marked "replied" — closing the loop.



\*\*Phase 4 (planned):\*\* Evals. Automated quality checks (length, tone, personalization, factual accuracy) catch regressions when prompts or models change. Token usage, latency, and failure rates per client logged for cost/quality monitoring.



\## About the author



Built by \[Zeba Lodhi](https://github.com/ZebaLodhi) — founder of \[DigiLift](https://digilift.ai), a digital marketing agency for daycare and preschool centers based in Ashburn, VA. Background in BI/data analytics (Power BI, MicroStrategy, IBM Cognos) at ZONG CMPak before founding DigiLift. Currently exploring AI automation as a service offering for service-business clients.

