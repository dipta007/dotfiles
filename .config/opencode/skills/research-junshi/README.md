# 🪭 Junshi (军师)

**Your personalized research strategist**

*Not just what's new. What's new for you.*

Junshi is an OpenCode skill for researchers. It reads your papers, builds a profile of your methods and interests, searches arXiv and your target venues, and proposes 3 to 5 ranked research directions you can test.

This OpenCode port of [Junshi (军师)](https://github.com/junshi-research/research-junshi) uses the skill name **`research-junshi`**.

You stay the researcher. Junshi acts like a daily 军师: it connects your past work to fresh literature, looks for gaps, and turns them into concrete ideas with a first experiment and a main risk.

It works across many fields, including machine learning, statistics, economics, biology, physics, robotics, and more.

## 30-second example

Tell OpenCode your situation in plain language:

```text
I work on causal inference and econometrics. My papers are in ~/papers/.
I'm thinking about better ways to handle high-dimensional confounders.
Run research-junshi.
```

OpenCode reads your papers, builds a profile, searches today's arXiv and recent venue papers, and saves a digest. This example is hypothetical:

```
### [Rank 1] Debiased Lasso Meets Synthetic Control
Score: Novelty 4/5 · Feasibility 5/5 · Impact 4/5 → 4.3/5

The pitch: Synthetic control methods break down when the donor pool is large
relative to the pre-treatment window. Your debiased Lasso work already handles
high-dimensional nuisance estimation. Test whether reweighting the donor pool
gives a synthetic control estimator that is valid even when p >> T.

Why now: Arkhangelsky et al. (2021) opened the synthetic DiD direction but left
the high-dimensional donor case open. Two AER papers this month circle the same
gap from different angles.

First experiment: Simulate a panel with n=500 donors, T=50 periods, and sparse
true weights. Compare your debiased estimator against standard synthetic control
and SDID on coverage and RMSE. One afternoon of code.

Main risk: The weights may not sum to 1 after debiasing. They may need a projection step
whose effect on inference is unclear.
```

## What you get

- **Ideas grounded in your own work**: Junshi uses your methods, open problems, and research interests.
- **Literature coverage**: Each run checks arXiv and your venues, such as NeurIPS, ACL, Nature, or ICRA.
- **Experiments**: Each idea includes a first experiment and the main risk.
- **A ranked digest**: Find it in `~/.local/share/opencode/research-junshi/digests/`.

## Installation

OpenCode discovers this port in `~/.config/opencode/skills/research-junshi/`. The manual command lives in `~/.config/opencode/commands/research-junshi/digest.md`.

For optional PDF text extraction, install `poppler`:

```bash
brew install poppler        # macOS
apt install poppler-utils   # Linux
```

## Usage

### First run

Just describe your situation naturally:

```
I'm researching causal inference in economics. My papers are in ~/papers/.
I'm thinking about better ways to handle high-dimensional confounders.
Run research-junshi.
```

OpenCode reuses any existing profile and config. On first use it asks about your field and venues, reads the papers you specify, builds a profile, and generates today's digest.

### Daily digest

```
/research-junshi/digest
```

This runs once. OpenCode asks before replacing today's digest.

### Optional scheduled runs

Only an explicit request sets up OpenCode automation. For example: “Schedule my Junshi digest every weekday at 08:00 in America/New_York.”

Scheduled runs skip existing digests. They require OpenCode automation and permission to read both private files, search for papers, and save a digest. If automation is unavailable, use the manual command.

### Update your profile

```
Update my Junshi profile. I've shifted focus to [new direction].
```

## Output

Each digest is saved to `~/.local/share/opencode/research-junshi/digests/`:

- **Today's landscape**: what the field is doing right now
- **Top papers**: summaries of relevant arXiv and venue papers
- **Ranked ideas**: top 3 to 5 directions with scores, pitch, first experiment, and main risk
- **Raw ideas**: the remaining ideas

## Supported Fields

The skill adapts to any research area. Built-in venue knowledge covers:

| Field | Example venues |
|---|---|
| Machine Learning | NeurIPS, ICML, ICLR, JMLR |
| Computer Vision | CVPR, ICCV, ECCV |
| NLP | ACL, EMNLP, NAACL |
| Robotics | ICRA, RSS, CoRL |
| Biology | Nature, Science, Cell, Bioinformatics |
| Physics | PRL, PRX, Nature Physics |
| Economics / Statistics | Econometrica, AER, Annals of Statistics |
| Systems / HCI | SOSP, OSDI, SIGCHI, UIST |

If your field or venue is missing, tell OpenCode which one to include.

## Files created by the skill

```
~/.local/share/opencode/research-junshi/
├── profile.md                  ← your research profile (updated on "update my profile")
├── config.md                   ← field, venues, arXiv categories, papers folder
└── digests/
    ├── 2026-03-15.md
    └── 2026-03-16.md
```

Keep these files private and outside version control. Use `0700` for directories and `0600` for files.

## Customization

Edit `SKILL.md` to adjust:
- Idea scoring weights (default: novelty 0.4, feasibility 0.3, impact 0.3)
- Number of ideas per digest
- Digest format and sections
- How aggressively the skill suggests bold vs. conservative ideas

---

This port uses OpenCode tools for research and optional scheduling. See `LICENSE` for the original license.
If you find this useful, feel free to open issues or PRs.
