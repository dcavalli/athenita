# Triage and benchmark

Every source goes through this triage **before** becoming a study. A source that does not pass is not incorporated: it does not become a study and does not change principles or comparisons. It is recorded in the benchmark below, with the reason.

## Rubric

### Adherence to the work (0–5)

Basis: `docs/profile.md`.

| Score | Criterion |
|---|---|
| 5 | Directly applicable to one of the work areas in the profile or to an open Athena question |
| 4 | Agent or harness practice that can be tested within a week |
| 3 | A topic of interest in the profile, but generic |
| 2 | Tangent (AI in general, product, career) with no applicable practice |
| 1 | Outside the profile's scope |
| 0 | Inaccessible or empty content |

### Material quality (0–5)

One point per criterion met:

1. **Author with verifiable practice:** builds what they describe (repo, product, role, demo).
2. **Concrete:** shows real examples (code, screens, numbers, configurations), not just opinion.
3. **Actionable:** at least one applicable step can be extracted.
4. **New:** brings something that is not in `docs/principles.md`, or strong evidence for a principle rated ●○○.
5. **Reliable and current:** not marketing-like, no obvious factual error, and at most 12 months old (or timeless).

### Decision

- **Incorporate:** adherence ≥ 3 **and** quality ≥ 3.
- **Reject:** any score ≤ 2. The link is marked `- [-]` in `inbox/links.md`, and the file goes to `inbox/_rejected/`.
- **Override:** the owner can force incorporation with `/study --force <item>`. The benchmark records `forced`.
### Reading recommendation (for the owner)

Separate from the incorporation decision: says whether it is worth your time to **read the original**.

| Recommendation | When |
|---|---|
| **Read the original** | Incorporated, with adherence ≥ 4 and quality 5, and the original has something the study does not replace (demo, the author's reasoning, long examples) |
| **The study is enough** | Incorporated in all other cases: the Athena study covers what matters |
| **Skip** | Rejected in triage |

Every recommendation comes with a one-sentence reason and the estimated reading time of the original.

- **Video in the cloud:** adherence is estimated from the title and the description. With adherence ≤ 1, the video is rejected outright. Otherwise, it waits for local processing, and quality is assessed there.

## Benchmark

The record of everything triaged, most recent at the top. The review columns measure the **quality of the processed work**: how many of the study's claims `evidence-reviewer` verified, and how many needed correction.

| Date | Source | Type | Adherence | Quality | Decision | Claims verified | incorrect / unresolved / misplaced | Where it ran |
|---|---|---|---|---|---|---|---|---|

### Averages (update on every run)

- Incorporation rate: — (duplicates not counted)
- Average adherence: — · Average quality: —
- Findings per reviewed study (incorrect + unresolved + misplaced): —
