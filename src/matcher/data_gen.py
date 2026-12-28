"""Deterministic synthetic recruitment dataset generator."""

import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path


DEFAULT_SEED = 42
NUM_CANDIDATES = 300
NUM_JOBS = 60
NUM_APPLICATIONS = 1200

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "synthetic"

START_DATE = datetime(2026, 1, 1, tzinfo=timezone.utc)
END_DATE = datetime(2026, 7, 1, tzinfo=timezone.utc)

CITIES = [
    "Lahore",
    "Karachi",
    "Islamabad",
    "Rawalpindi",
    "Faisalabad",
    "Multan",
    "Peshawar",
    "Quetta",
]

SKILL_VARIANTS = {
    "Python": ["Python", "python ", "PYTHON", "python"],
    "JavaScript": ["JavaScript", "javascript", "JS"],
    "Node.js": ["Node.js", "NodeJS", "node.js", "nodejs "],
    "React": ["React", "ReactJS", "react.js"],
    "SQL": ["SQL", "sql", "SQL "],
    "MongoDB": ["MongoDB", "mongodb", "Mongo DB"],
    "Git": ["Git", "git", "GIT"],
    "Docker": ["Docker", "docker", "DOCKER"],
    "FastAPI": ["FastAPI", "fastapi", "Fast API"],
    "Machine Learning": ["Machine Learning", "ML", "machine learning"],
    "PyTorch": ["PyTorch", "pytorch", "PYTORCH"],
    "TensorFlow": ["TensorFlow", "tensorflow", "TF"],
    "Pandas": ["Pandas", "pandas", "PANDAS"],
    "NumPy": ["NumPy", "numpy", "NUMPY"],
    "AWS": ["AWS", "aws", "Amazon Web Services"],
    "Linux": ["Linux", "linux", "LINUX"],
    "HTML": ["HTML", "html", "HTML5"],
    "CSS": ["CSS", "css", "CSS3"],
    "Java": ["Java", "java", "JAVA"],
    "REST API": ["REST API", "REST", "RESTful API"],
    "Scikit-learn": ["Scikit-learn", "sklearn", "scikit-learn"],
    "Kubernetes": ["Kubernetes", "kubernetes", "K8s"],
    "PostgreSQL": ["PostgreSQL", "postgres", "Postgres"],
    "Excel": ["Excel", "MS Excel", "excel"],
}

JOB_ROLES = {
    "Python Developer": [
        "Python", "SQL", "Git", "FastAPI", "REST API", "Docker"
    ],
    "Frontend Developer": [
        "JavaScript", "React", "HTML", "CSS", "Git", "REST API"
    ],
    "Backend Developer": [
        "Node.js", "JavaScript", "SQL", "MongoDB", "Docker", "Git"
    ],
    "Machine Learning Engineer": [
        "Python", "Machine Learning", "PyTorch",
        "TensorFlow", "Scikit-learn", "NumPy"
    ],
    "Data Analyst": [
        "Python", "SQL", "Pandas", "NumPy", "Excel", "PostgreSQL"
    ],
    "DevOps Engineer": [
        "Docker", "Linux", "AWS", "Git", "Kubernetes", "Python"
    ],
    "Full Stack Developer": [
        "React", "Node.js", "JavaScript", "MongoDB", "HTML", "CSS"
    ],
    "Data Engineer": [
        "Python", "SQL", "PostgreSQL", "AWS", "Docker", "Pandas"
    ],
    "Software Engineer": [
        "Java", "Python", "Git", "SQL", "REST API", "Linux"
    ],
    "AI Engineer": [
        "Python", "Machine Learning", "PyTorch",
        "FastAPI", "Docker", "NumPy"
    ],
}

ALIAS_MAP = {
    variant.strip().casefold(): canonical
    for canonical, variants in SKILL_VARIANTS.items()
    for variant in variants
}


def normalize_skill(skill):
    """Resolve known synthetic skill aliases."""
    cleaned = skill.strip().casefold()
    return ALIAS_MAP.get(cleaned, cleaned)


def random_timestamp(rng, start=START_DATE, end=END_DATE):
    """Generate a timestamp within a fixed date window."""
    seconds = int((end - start).total_seconds())
    value = start + timedelta(seconds=rng.randrange(seconds))
    return value.isoformat().replace("+00:00", "Z")


def generate_candidates(rng):
    """Generate synthetic candidate profiles."""
    candidates = []
    all_skills = list(SKILL_VARIANTS)
    roles = list(JOB_ROLES)

    for i in range(1, NUM_CANDIDATES + 1):
        role = rng.choice(roles)
        city = rng.choice(CITIES)

        if i <= 45:
            years_exp = 0
        else:
            years_exp = rng.randint(1, 12)

        if years_exp == 0:
            skill_count = rng.randint(1, 3)
        else:
            skill_count = rng.randint(3, 8)

        role_skills = JOB_ROLES[role]
        selected = rng.sample(
            role_skills,
            min(skill_count, len(role_skills))
        )

        remaining = [
            skill for skill in all_skills
            if skill not in selected
        ]

        if len(selected) < skill_count:
            selected.extend(
                rng.sample(
                    remaining,
                    skill_count - len(selected)
                )
            )

        raw_skills = [
            rng.choice(SKILL_VARIANTS[skill])
            for skill in selected
        ]

        # Guarantee representative messy aliases.
        if i == 1:
            raw_skills = ["python ", "NodeJS"]
        elif i == 2:
            raw_skills = ["Python", "Node.js"]

        skills_text = ", ".join(raw_skills)

        if years_exp == 0:
            resume_text = (
                f"Recent graduate interested in {role} roles. "
                f"Academic and personal projects using {skills_text}."
            )
        else:
            resume_text = (
                f"Technology professional with {years_exp} years "
                f"of experience. Interested in {role} roles. "
                f"Technical skills: {skills_text}."
            )

        candidates.append({
            "candidate_id": f"C{i:04d}",
            "city": city,
            "years_exp": years_exp,
            "raw_skills": raw_skills,
            "resume_text": resume_text,
        })

    return candidates


def generate_jobs(rng):
    """Generate synthetic job postings."""
    jobs = []
    roles = list(JOB_ROLES)

    for i in range(1, NUM_JOBS + 1):
        title = roles[(i - 1) % len(roles)]
        skills = JOB_ROLES[title].copy()

        rng.shuffle(skills)

        required_count = rng.randint(2, 4)
        required_skills = skills[:required_count]
        preferred_skills = skills[required_count:]

        created_at = random_timestamp(
            rng,
            end=END_DATE - timedelta(days=7)
        )

        if i == 1:
            created_at = START_DATE.isoformat().replace("+00:00", "Z")

        jobs.append({
            "job_id": f"J{i:04d}",
            "title": title,
            "required_skills": required_skills,
            "preferred_skills": preferred_skills,
            "created_at": created_at,
        })

    return jobs


def calculate_shortlist_probability(candidate, job):
    """Estimate synthetic shortlisting probability."""
    candidate_skills = {
        normalize_skill(skill)
        for skill in candidate["raw_skills"]
    }

    required = {
        normalize_skill(skill)
        for skill in job["required_skills"]
    }

    preferred = {
        normalize_skill(skill)
        for skill in job["preferred_skills"]
    }

    required_match = (
        len(candidate_skills & required) / len(required)
        if required else 0.0
    )

    preferred_match = (
        len(candidate_skills & preferred) / len(preferred)
        if preferred else 0.0
    )

    experience_score = min(candidate["years_exp"] / 5, 1.0)

    probability = (
        0.05
        + 0.65 * required_match
        + 0.20 * preferred_match
        + 0.10 * experience_score
    )

    return min(max(probability, 0.05), 0.95)


def generate_applications(rng, candidates, jobs):
    """Generate unique candidate-job application outcomes."""
    applications = []

    candidate_map = {
        candidate["candidate_id"]: candidate
        for candidate in candidates
    }

    job_map = {
        job["job_id"]: job
        for job in jobs
    }

    # Each candidate applies to four distinct jobs.
    pairs = [
        (candidate["candidate_id"], job["job_id"])
        for candidate in candidates
        for job in rng.sample(jobs, 4)
    ]

    rng.shuffle(pairs)

    for candidate_id, job_id in pairs:
        candidate = candidate_map[candidate_id]
        job = job_map[job_id]

        job_created = datetime.fromisoformat(
            job["created_at"].replace("Z", "+00:00")
        )

        applied_at = random_timestamp(
            rng,
            start=job_created,
            end=END_DATE
        )

        probability = calculate_shortlist_probability(
            candidate,
            job
        )

        shortlisted = int(rng.random() < probability)

        applications.append({
            "candidate_id": candidate_id,
            "job_id": job_id,
            "applied_at": applied_at,
            "shortlisted": shortlisted,
        })

    assert len(applications) == NUM_APPLICATIONS

    return applications


def write_jsonl(path, records):
    """Write deterministic UTF-8 JSONL with LF line endings."""
    with path.open("w", encoding="utf-8", newline="\n") as file:
        for record in records:
            line = json.dumps(
                record,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":")
            )
            file.write(line + "\n")


def generate_dataset(output_dir=DEFAULT_OUTPUT, seed=DEFAULT_SEED):
    """Generate and save all three synthetic datasets."""
    rng = random.Random(seed)

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    candidates = generate_candidates(rng)
    jobs = generate_jobs(rng)
    applications = generate_applications(
        rng,
        candidates,
        jobs
    )

    datasets = {
        "candidates.jsonl": candidates,
        "jobs.jsonl": jobs,
        "applications.jsonl": applications,
    }

    for filename, records in datasets.items():
        write_jsonl(output_dir / filename, records)

    return {
        "candidates": len(candidates),
        "jobs": len(jobs),
        "applications": len(applications),
        "shortlisted": sum(
            item["shortlisted"] for item in applications
        ),
    }


def main():
    parser = argparse.ArgumentParser(
        description="Generate reproducible recruitment data."
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=DEFAULT_SEED
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT
    )

    args = parser.parse_args()

    summary = generate_dataset(
        output_dir=args.output_dir,
        seed=args.seed
    )

    print("=" * 55)
    print("RESUME MATCHER AI - SYNTHETIC DATA GENERATOR")
    print("=" * 55)
    print(f"Random seed       : {args.seed}")
    print(f"Candidates        : {summary['candidates']}")
    print(f"Job postings      : {summary['jobs']}")
    print(f"Applications      : {summary['applications']}")
    print(f"Shortlisted       : {summary['shortlisted']}")
    print(f"Not shortlisted   : {summary['applications'] - summary['shortlisted']}")
    print(f"Output directory  : {args.output_dir.resolve()}")
    print("=" * 55)
    print("Dataset generation completed successfully.")


if __name__ == "__main__":
    main()
