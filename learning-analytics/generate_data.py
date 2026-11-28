"""Generate a SYNTHETIC learning-platform dataset (no real students).

Simulates 120 middle-school students using an adaptive math app for
8 weeks. Patterns (rushing, skill bottlenecks, idle time) are built in
on purpose so the analysis workflow can be demonstrated end to end.
"""
import numpy as np, pandas as pd

rng = np.random.default_rng(7)
SKILLS = ["Fractions: equivalence", "Fractions: add/subtract", "Fractions: multiply",
          "Decimals: place value", "Ratios & rates", "Percent", "Negative numbers",
          "Expressions", "One-step equations", "Two-step equations"]
DIFF = dict(zip(SKILLS, [0.9, 1.2, 1.0, 0.8, 1.1, 1.0, 0.9, 1.0, 1.0, 1.6]))  # two-step eq. is the trap

students = []
for i in range(120):
    students.append(dict(
        student_id=f"S{i+1:03d}",
        grade=rng.choice([6, 7, 8]),
        prior=rng.normal(0, 1),
        haste=float(rng.beta(1.3, 5)),       # tendency to answer too fast (0-1)
        idle=rng.uniform(0.05, 0.35),        # share of session time idle
    ))
S = pd.DataFrame(students)

rows = []
start = pd.Timestamp("2026-09-07")
for s in students:
    skill_i, attempts_on_skill = 0, 0
    for d in range(56):
        day = start + pd.Timedelta(days=d)
        if day.weekday() >= 5 or rng.random() < 0.08:
            continue
        minutes = max(5, rng.normal(25, 6))
        active = minutes * (1 - s["idle"])
        q = int(active * rng.uniform(0.9, 1.3) * (1 + 1.2 * s["haste"]))
        skill = SKILLS[min(skill_i, len(SKILLS) - 1)]
        p = 1 / (1 + np.exp(-(0.9 + 0.6 * s["prior"] - 0.9 * (DIFF[skill] - 1) * 2 - 3.2 * s["haste"])))
        correct = rng.binomial(q, p)
        fast = int(q * float(np.clip(s["haste"] + rng.normal(0, 0.06), 0, 1)))
        attempts_on_skill += q
        mastered = 0
        if skill_i < len(SKILLS) and attempts_on_skill > 25 and correct / max(q, 1) >= 0.8:
            mastered, skill_i, attempts_on_skill = 1, skill_i + 1, 0
        rows.append(dict(student_id=s["student_id"], date=day.date(), skill=skill,
                         minutes=round(minutes, 1), active_minutes=round(active, 1),
                         questions=q, correct=int(correct), fast_answers=fast, mastered=mastered))
pd.DataFrame(rows).to_csv("data/sessions.csv", index=False)
S[["student_id", "grade"]].to_csv("data/students.csv", index=False)
print(len(rows), "session rows")
