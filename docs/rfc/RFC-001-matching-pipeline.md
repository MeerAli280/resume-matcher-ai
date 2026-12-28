# RFC-001 | Explainable resume-to-job matching

**Status:** Proposed | **Week 1 / Task 2** | **Version:** 1.0

## 1. Two-stage architecture and scoring

Proposed scope: 50,000 candidate profiles and 5,000 active jobs; CPU-only, no paid API. Normalize skills offline and on ingestion. Maintain a versioned in-memory inverted index from canonical skill to active job IDs; update atomically when jobs change. Stage 1 retrieves up to 100 jobs using weighted skill overlap (required skills prioritized), with stable job-ID tie breaks. For sparse profiles, fill remaining slots from active jobs in stable order; flag low evidence. Do not use location or demographic filters.

Stage 2 computes required coverage R, preferred coverage P, relevant experience E (min(years_exp / job target, 1), only where a documented job target exists), and technical similarity T (cosine of sanitized technical text, clipped to [0,1]). Raw score = 60R + 20P + 10E + 10T. Coverage is matched unique skills / listed unique skills. Omit unavailable or empty components and proportionally renormalize active weights to 100; if no evidence exists, return 0 and flag insufficient evidence. Missing candidate skills count as unmatched, not unavailable. Required and preferred sets are disjoint.

If at least half of nonempty required skills are missing, cap final score at 49. Round to nearest integer (half up). Rank by final score, then required coverage, then job ID. Initially scores are suitability indices, not probabilities. Fit a monotonic calibration map on May validation outcomes only if sufficient data; report its adjustment separately, apply the cap after calibration, and freeze before June testing. Historical shortlist labels are imperfect proxies for suitability.

## 2. Canonical skill taxonomy

Normalize Unicode, trim whitespace, case-fold, apply exact token aliases and deduplicate; preserve meaningful + and #. Unknown skills remain unmapped for review, not guessed. Version taxonomy with the index. Required skills are employer-declared mandatory qualifications; preferred skills are optional bonuses. Required takes precedence when both lists contain the same skill.

Vue3 / Vue.js → vue; sklearn / scikit-learn → scikit-learn; Postgres / PostgreSQL → postgresql; NodeJS / Node.js → nodejs; ReactJS / React.js → react; JS / JavaScript → javascript; TS / TypeScript → typescript; Python3 / PYTHON → python; Mongo / MongoDB → mongodb; K8s / Kubernetes → kubernetes; PyTorch / pytorch → pytorch; TF / TensorFlow → tensorflow; Fast API / FastAPI → fastapi; C++ / CPP → cpp; C# / CSharp → csharp.

## 3. Explainable API JSON contract

Proposed POST /api/v1/matches returns ranked matches (example below, one result). Scores are additive points, including calibration and cap adjustments. Example: 2/4 required skills, all preferred skills, no documented experience target; weights renormalized over 90 active points. Technical similarity = 0.85; raw = 65, cap = 49. Tips are deterministic templates based on missing skills, not generated claims. Displayed contributions are rounded independently; totals use full precision.

```json
{
  "candidate_id": "C001", "matches": [{
    "job_id": "J001", "score": 49,
    "matched_required": ["python", "sql"],
    "missing_required": ["fastapi", "docker"],
    "score_breakdown": {"required": 33.33, "preferred": 22.22,
      "experience": 0, "technical_similarity": 9.44,
      "raw_score": 65, "calibration_adjustment": 0,
      "cap_adjustment": -16},
    "model_version": "rules-v1.0", "mode": "fallback",
    "upskilling_tip": "Practice FastAPI and Docker."
  }]
}
```

## 4. Anti-leakage, fairness and operational policy

Use applied_at: Jan–Apr 2026 train, May validation, June held-out test (UTC). Random splitting leaks future hiring patterns. Fit vocabulary and learned preprocessing on train only; use as-of application snapshots and only labels available by each cutoff. Exclude outcome-derived features, IDs as predictors, and future job/profile edits. Freeze weights and thresholds before test; report Recall@100, NDCG@10 and calibration error where applicable.

Exclude city, gender, age, university name, names, photos, addresses and graduation dates from scoring and retrieval; technical text uses allowlisted skills and role terms. Experience must be job-relevant, never inferred from age. Audit recall and ranking gaps by legally collected, consented groups separately from scoring; synthetic data cannot establish real-world fairness. Human review remains required; no automatic rejection.

SLO targets, not measured: stage 1 p95 <25 ms (budget 20); stage 2 p95 <125 ms (budget 110); API overhead budget 15 ms; end-to-end p95 <150 ms (budget 145). Benchmark warmed CPU at full index size and concurrent load; report p50/p95/p99, recall and errors. Measure end-to-end directly; component percentiles do not guarantee it.

If embeddings, learned weights or LLMs fail, use inverted-index recall and deterministic lexical cosine with the fixed scoring weights and mandatory cap; if text is unavailable omit T and renormalize. Return fallback model version and mode, log failures without PII, monitor fallback rate; no external API required. If index is unavailable return HTTP 503 rather than invent scores.
