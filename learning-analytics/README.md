# Learning Analytics: Why Students Stop Making Progress

An end-to-end analysis of student activity data from an adaptive math learning app: which behaviours predict mastery, where the curriculum blocks students, and what a product team should change first.

> **Portfolio project** by Lisa Lazimaturrohmah.
> **The data is synthetic.** I generated it myself (no real students) to simulate 8 weeks of an adaptive middle-school math app. The analysis uses only data a real platform would log. The workflow, checks and reasoning are the point of this project, not the specific numbers.

📄 **Full case study with charts:** [portfolio link here]

![Rushing vs mastery](charts/rushing.png)

## Key findings

| # | Finding | Evidence |
|---|---|---|
| 1 | **Time on the app is not the lever** | Active minutes vs skills mastered: r = 0.17 |
| 2 | **Rushing is the strongest behavioural signal** | 27.5% of students submit >25% of answers in under 5 seconds. They answer 27% more questions but master 0.4 skills vs 3.4 (r = −0.48) |
| 3 | **Two parts of the curriculum block most students** | Mastery rate: two-step equations 17%, fractions 59–62% |
| 4 | **Idle time is only a secondary signal** | r = −0.16 among non-rushing students |
| 5 | **The problem is systemic** | A simple early-warning rule flags 92 of 120 students — too many for individual follow-up, so fixes belong in the product and content |

## Analytical checks I made

- **Robustness:** the 25% "rushing" threshold is my choice, so I re-ran it at 20% and 30%. The gap holds at every threshold.
- **Survivorship bias:** I first measured "median days to master each skill", then realised students who never master a skill drop out of that median, making the hardest skills look easy. I switched to mastery rate among students who reached the skill.
- **Confounding:** idle time was tested only among non-rushing students, so the rushing effect does not leak into the idle-time result.

## Recommendations

1. Add a "slow down" guardrail after 3 very fast answers in a row.
2. Rebuild the fraction entry point with a prerequisite check and worked examples.
3. Split "two-step equations" into smaller sub-skills.
4. Re-run the early-warning rule after the fixes.
5. Roll out each change as a 4-week A/B test, measuring mastery per hour of active learning.

## Project structure

```
learning-analytics/
├── generate_data.py      # creates the synthetic dataset (fixed random seed)
├── analysis.py           # all analysis + charts
├── results.json          # every number used in the case study
├── data/
│   ├── sessions.csv      # 4,419 daily sessions (one row per student per day)
│   ├── students.csv      # 120 students
│   └── early_warning.csv # students flagged by the early-warning rule
└── charts/               # PNG charts used in the case study
```

### Data dictionary — `sessions.csv`

| Column | Meaning |
|---|---|
| `student_id` | Anonymous ID (S001–S120) |
| `date` | School day |
| `skill` | Skill the student was working on |
| `minutes` | Time logged in |
| `active_minutes` | Time actually answering questions |
| `questions` / `correct` | Questions answered / answered correctly |
| `fast_answers` | Answers submitted in under 5 seconds |
| `mastered` | 1 if the skill was mastered that day |

## Run it yourself

Requires Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python generate_data.py            # optional: recreates data/ (same result, fixed seed)
python analysis.py                 # prints results and rebuilds charts/
```

## Limitations

- Synthetic data: patterns were designed in, so real data would show weaker, noisier effects.
- Correlation is not causation. Rushing may be a symptom of content that is too hard, which is why recommendations 1 and 2 should be tested together.
- "Fast answer" uses a fixed 5-second rule. A better version would compare each answer with the typical time for that specific question.

## Tech

Python · pandas · NumPy · matplotlib
