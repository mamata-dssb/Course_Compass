# Course Compass

AI course advisor for master students at Constructor University, built for the module AI for Business and Society (MDSSB-DSAI-02), Fall 2026.

It has two parts:

1. **Course recommender and study planner:** suggests modules a student can take and builds a semester plan within the ECTS limit.
2. **Handbook assistant (RAG):** answers questions about programme rules and admission requirements from the official university documents and shows the quoted source.

## Team

| Member | Role | Folder |
| --- | --- | --- |
| Daniel Karumanchi | Model lead (WP3), extraction script | `recommender/`, `data/` |
| Mamata Thapa | RAG assistant lead (WP4) | `rag/` |
| Chaitanya Bawane | Data lead (WP2) | `data/` |
| Nondumiso Luthuli | Evaluation lead (WP5) | `evaluation/` |
| Atul Garg | Business, ethics and report lead (WP6, WP7) | `report/` |

## Folders

| Folder | Content |
| --- | --- |
| `docs/` | Source PDFs: DSSB handbook, SCM handbook, Policies for Academic Master Studies v8.2, Admission and Enrollment Policy v3.1 |
| `data/` | Course table extracted from the DSSB and SCM handbooks |
| `recommender/` | Recommender and study planner code |
| `rag/` | Handbook assistant code |
| `evaluation/` | Test questions with correct answers, survey and results |
| `report/` | Business, ethics and report drafts |

## Dates

| Date | Milestone |
| --- | --- |
| 1 Nov 2026 | Course table for DSSB and SCM ready |
| 11 Nov 2026 | Progress presentation |
| 22 Nov 2026 | Working prototype |
| 2 Dec 2026 | Final presentation (15 min) |
| 31 Dec 2026 | Project report and individual reflections |

## API key

The assistant uses the Claude API. Put the key in a file named `.env` in the main folder:

```
ANTHROPIC_API_KEY=your-key-here
```

`.env` is listed in `.gitignore`, so it is never uploaded. Never paste the key into code or into this repo.
