"""Analysis of the synthetic adaptive-math dataset.
Only observable platform data is used (no hidden simulation variables)."""
import json, pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#9aa5aa", "axes.labelcolor": "#33403f",
                     "xtick.color": "#5b6b70", "ytick.color": "#5b6b70", "figure.dpi": 160})
ACC, MUTED, WARN = "#0f766e", "#b8c4c6", "#c2410c"

df = pd.read_csv("data/sessions.csv", parse_dates=["date"])
st = df.groupby("student_id").agg(sessions=("date", "count"), minutes=("minutes", "sum"),
        active=("active_minutes", "sum"), q=("questions", "sum"), correct=("correct", "sum"),
        fast=("fast_answers", "sum"), mastered=("mastered", "sum")).reset_index()
st["accuracy"] = st.correct / st.q
st["fast_rate"] = st.fast / st.q
st["idle_share"] = 1 - st.active / st.minutes
st["rusher"] = st.fast_rate > 0.25
out = {}

# Q1 time vs mastery
r_time = st[["active", "mastered"]].corr().iloc[0, 1]
out["r_active_mastered"] = round(r_time, 2)

# Q2 rushing
g = st.groupby("rusher").agg(n=("student_id", "count"), acc=("accuracy", "mean"),
                             mastered=("mastered", "mean"), q=("q", "mean"))
out["rushing"] = {str(k): {c: round(float(v), 3) for c, v in row.items()} for k, row in g.iterrows()}
out["share_rushers"] = round(st.rusher.mean(), 3)

fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.scatter(st.fast_rate * 100, st.mastered, s=22, c=np.where(st.rusher, WARN, ACC), alpha=.8, edgecolor="white", lw=.5)
ax.axvline(25, color=MUTED, ls="--", lw=1); ax.text(26, st.mastered.max(), "rushing threshold (25%)", color="#5b6b70", fontsize=8, va="top")
ax.set_xlabel("Answers submitted in under 5 seconds (%)"); ax.set_ylabel("Skills mastered in 8 weeks")
ax.set_title("Rushing students answer more questions but master fewer skills", loc="left", fontsize=11, color="#1f2a2e")
fig.tight_layout(); fig.savefig("charts/rushing.png"); plt.close()

# Q3 skill bottleneck: questions needed to master each skill
order = df.skill.unique().tolist()
df = df.sort_values(["student_id", "date"])
per = []
for sid, g2 in df.groupby("student_id"):
    for sk, g3 in g2.groupby("skill", sort=False):
        if g3.mastered.max():
            per.append((sk, g3.questions.sum(), len(g3)))
pm = pd.DataFrame(per, columns=["skill", "questions", "days"]).groupby("skill").agg(
    q_med=("questions", "median"), days_med=("days", "median"), n=("days", "count")).reindex(order)
reached = df.groupby("skill").student_id.nunique().reindex(order)
pm["reached"] = reached; pm["mastery_rate"] = pm.n / pm.reached
out["skills"] = pm.round(2).reset_index().to_dict("records")

fig, ax = plt.subplots(figsize=(6.4, 4))
rate = pm.mastery_rate * 100
colors = [WARN if v < 70 else ACC for v in rate]
ax.barh(pm.index[::-1], rate[::-1], color=colors[::-1], height=.6)
for y, (v, n) in enumerate(zip(rate[::-1], pm.reached[::-1])): ax.text(v + 1, y, f"{v:.0f}%  (n={n})", va="center", fontsize=8, color="#5b6b70")
ax.set_xlim(0, 118); ax.set_xlabel("Mastered it, % of students who reached the skill")
ax.set_title("Fractions and two-step equations block most students", loc="left", fontsize=11, color="#1f2a2e")
fig.tight_layout(); fig.savefig("charts/skills.png"); plt.close()

# Q4 idle time (hypothesis test) -- among non-rushers to avoid confounding
nr = st[~st.rusher].copy()
out["r_idle_mastered_nonrushers"] = round(float(nr[["idle_share", "mastered"]].corr().iloc[0, 1]), 2)
nr["idle_band"] = pd.cut(nr.idle_share, [0, .15, .25, 1], labels=["<15%", "15-25%", ">25%"])
ib = nr.groupby("idle_band", observed=True).agg(n=("student_id", "count"), mastered=("mastered", "mean"))
out["idle"] = {str(k): {c: round(float(v), 2) for c, v in r.items()} for k, r in ib.iterrows()}
fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.bar(ib.index.astype(str), ib.mastered, color=MUTED, width=.55)
for x, v in enumerate(ib.mastered): ax.text(x, v + .1, f"{v:.1f}", ha="center", fontsize=9)
ax.set_xlabel("Share of logged-in time that was idle (non-rushing students)"); ax.set_ylabel("Avg skills mastered")
ax.set_title("Idle time: a modest, secondary signal (r = −0.16)", loc="left", fontsize=11, color="#1f2a2e")
fig.tight_layout(); fig.savefig("charts/idle.png"); plt.close()

# Early warning: (a) rushing, or (b) stuck >= 10 school days on current skill
last_skill = df.groupby("student_id").tail(1).set_index("student_id").skill
cur = df.merge(last_skill.rename("cur"), left_on="student_id", right_index=True)
cur = cur[(cur.skill == cur.cur)]
days_on = cur.groupby("student_id").date.count()
st["current_skill"] = st.student_id.map(last_skill)
st["days_on_current"] = st.student_id.map(days_on)
st["stuck"] = (st.days_on_current >= 10) & (st.mastered < 10)
warn = st[st.rusher | st.stuck].copy()
warn["reason"] = np.where(warn.rusher & warn.stuck, "rushing + stuck", np.where(warn.rusher, "rushing", "stuck"))
out["warning_n"] = len(warn)
out["warning_reasons"] = warn.reason.value_counts().to_dict()
out["stuck_by_skill"] = warn[warn.reason == "stuck"].current_skill.value_counts().to_dict()
out["warning_sample"] = warn.sort_values(["reason", "days_on_current"], ascending=[True, False])[
    ["student_id", "current_skill", "days_on_current", "accuracy", "fast_rate", "reason"]].head(8).round(2).to_dict("records")
warn.drop(columns=["idle_band"], errors="ignore").to_csv("data/early_warning.csv", index=False)
out["overall"] = dict(students=len(st), sessions=int(len(df)), median_mastered=float(st.mastered.median()),
                      mean_acc=round(float(st.accuracy.mean()), 3))
json.dump(out, open("results.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
