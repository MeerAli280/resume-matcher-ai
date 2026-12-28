# Resume Matcher AI

![CI](https://github.com/MeerAli280/resume-matcher-ai/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Tests](https://img.shields.io/badge/Tests-19%20Passed-brightgreen)
![Milestone](https://img.shields.io/badge/Milestone-Week%201-orange)

A reproducible, CPU-friendly AI resume matching system designed
to support skill normalization, candidate ranking, recruitment
analytics, and responsible AI evaluation.

## Week 1 - Repository Bootstrap

The first milestone establishes a deterministic synthetic
recruitment dataset, modular Python architecture, automated
testing, and continuous integration.

## Features

- Deterministic synthetic data generation using seed 42.
- 300 synthetic candidate profiles.
- 60 synthetic job postings across 10 technical roles.
- 1,200 unique candidate-job application outcomes.
- Six months of UTC timestamps.
- Realistic skill aliases, casing, and whitespace variations.
- Sparse profiles and fresh-graduate candidates.
- Automated schema and data-integrity validation.
- Byte-identical dataset reproducibility.
- CPU-only execution with zero paid API requirements.

## Repository Structure

```text
resume-matcher-ai/
├── .github/workflows/
│   └── ci.yml
├── src/matcher/
│   ├── __init__.py
│   ├── data_gen.py
│   ├── taxonomy/
│   ├── ranking/
│   ├── safety/
│   └── api/
├── tests/
│   └── test_data_gen.py
├── data/synthetic/
│   ├── candidates.jsonl
│   ├── jobs.jsonl
│   └── applications.jsonl
├── .env.example
├── .gitattributes
├── .gitignore
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Prerequisites

- Python 3.12
- Git
- pip
- A standard laptop CPU

No GPU, cloud service, or API key is required.

## Quick Start

### Step 1: Clone the repository

```bash
git clone https://github.com/MeerAli280/resume-matcher-ai.git
cd resume-matcher-ai
```

### Step 2: Create the environment and install dependencies

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-lock.txt
```

Linux/macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-lock.txt
```

### Step 3: Generate the dataset and run tests

```bash
python src/matcher/data_gen.py --seed 42
python -m pytest -v
```

## One-Command Reproduction

After installing dependencies, regenerate the dataset and run
the complete test suite with one command:

```bash
python -c "import subprocess, sys; subprocess.check_call([sys.executable, 'src/matcher/data_gen.py', '--seed', '42']); subprocess.check_call([sys.executable, '-m', 'pytest', '-v'])"
```

## Synthetic Dataset

| Dataset | Records | Format |
|---|---:|---|
| Candidates | 300 | JSONL |
| Job postings | 60 | JSONL |
| Application outcomes | 1200 | JSONL |
| Total | 1560 | JSONL |

### Candidate Schema

- candidate_id
- city
- years_exp
- raw_skills
- resume_text

### Job Schema

- job_id
- title
- required_skills
- preferred_skills
- created_at

### Application Schema

- candidate_id
- job_id
- applied_at
- shortlisted

The shortlisted field is a binary integer: 0 or 1.

## Dataset Characteristics

| Parameter | Value |
|---|---|
| Random seed | 42 |
| Timestamp window | January-June 2026 |
| Technical job categories | 10 |
| Canonical skills | 24 |
| Cities | 8 |
| Fresh graduates | 45 |
| Applications per candidate | 4 |
| Shortlisted applications | 421 |
| Non-shortlisted applications | 779 |

## Reproducibility

The generator uses a dedicated seeded random number generator,
a fixed timestamp window, sorted JSON keys, UTF-8 encoding,
and consistent LF line endings.

Two consecutive runs with seed 42 produce byte-identical
JSONL files. Different seeds produce different outputs.

### Verified SHA-256 Checksums

| File | SHA-256 |
|---|---|
| applications.jsonl | ff67897d9f737274e35f3db8c16c5875cf4b6ca38afcae03a1ee4a5124e7041b |
| candidates.jsonl | 333c41abdb2f90dc764d8b65e00feee67477f1e4f44603a808fa90658deab765 |
| jobs.jsonl | fc8a76eea9bfd7ddda6aef555de65f21448bfd85107eb0c124d16c395059765f |

## Automated Testing

Run:

```bash
python -m pytest -v
```

Verified local results:

- 19 tests passed.
- 100% test pass rate.
- Execution time: 0.72 seconds on the development machine.
- All three dataset files reproduced byte-identically.

Tests cover record counts, schemas, unique identifiers,
referential integrity, timestamp validity, skill variations,
fresh-graduate profiles, binary outcomes, and reproducibility.

## Responsible AI and Data Privacy

All records are synthetic. No real resumes, personal identities,
or private recruitment records are used.

Shortlisting outcomes are simulated using skill overlap,
experience, and seeded randomness. City is not used in the
shortlisting formula.

Synthetic outcomes are not validated real-world hiring decisions
and should not be used directly for employment decisions.

## Project Roadmap

| Week | Milestone | Status |
|---|---|---|
| 1 | Repository bootstrap and synthetic data | Task 1 implemented |
| 2 | Skill taxonomy and normalization | Planned |
| 3 | Hybrid ranking and FastAPI integration | Planned |
| 4 | Fairness evaluation and safety guardrails | Planned |

## Technology Stack

- Python 3.12
- FastAPI
- Pydantic
- Scikit-learn
- Pytest
- GitHub Actions

## Author

Meer Ali

GitHub: https://github.com/MeerAli280


## Engineering Design & Architecture

### RFC-001 — Smart Resume-to-Job Matching Pipeline

**Status:** Proposed | **Milestone:** Week 1, Task 2

The Engineering RFC defines the planned architecture for a scalable,
explainable, and fairness-aware resume-to-job matching system.

- Two-stage retrieval and explainable re-ranking.
- Target capacity of 50,000 candidates and 5,000 active jobs.
- Canonical skill taxonomy with 15 alias mappings.
- Mandatory and preferred skill weighting with a missing-skill score cap.
- Explainable FastAPI JSON response contract.
- Chronological data splitting and leakage prevention.
- Fairness-aware feature exclusion and deterministic fallback.
- End-to-end p95 latency target below 150 ms.

### Design Documents

| Document | Format |
|---|---|
| [RFC-001 — Engineering Design](docs/rfc/RFC-001-matching-pipeline.md) | Markdown |
| [RFC-001 — Engineering Design PDF](docs/rfc/RFC-001-matching-pipeline.pdf) | PDF |

> Architecture, scoring weights, and latency budgets are proposed design
> targets. Production performance and model calibration will be validated
> during subsequent implementation milestones.
