"""Automated tests for the synthetic recruitment dataset."""

import hashlib
import json
from datetime import datetime

import pytest

from matcher.data_gen import (
    generate_dataset,
    normalize_skill,
    START_DATE,
    END_DATE,
)


FILENAMES = (
    "candidates.jsonl",
    "jobs.jsonl",
    "applications.jsonl",
)


def read_jsonl(path):
    """Read JSONL records."""
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
    ]


def parse_timestamp(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


@pytest.fixture(scope="module")
def dataset(tmp_path_factory):
    """Generate a temporary dataset for validation."""
    output = tmp_path_factory.mktemp("synthetic")
    generate_dataset(output_dir=output, seed=42)

    return {
        filename: read_jsonl(output / filename)
        for filename in FILENAMES
    }


def test_expected_files(tmp_path):
    generate_dataset(output_dir=tmp_path, seed=42)

    assert {p.name for p in tmp_path.iterdir()} == set(FILENAMES)


def test_candidate_count(dataset):
    assert len(dataset["candidates.jsonl"]) == 300


def test_job_count(dataset):
    assert len(dataset["jobs.jsonl"]) == 60


def test_application_count(dataset):
    assert len(dataset["applications.jsonl"]) == 1200


def test_candidate_schema(dataset):
    expected = {
        "candidate_id",
        "city",
        "years_exp",
        "raw_skills",
        "resume_text",
    }

    for candidate in dataset["candidates.jsonl"]:
        assert set(candidate) == expected
        assert isinstance(candidate["candidate_id"], str)
        assert isinstance(candidate["city"], str)
        assert isinstance(candidate["years_exp"], int)
        assert candidate["years_exp"] >= 0
        assert isinstance(candidate["raw_skills"], list)
        assert candidate["raw_skills"]
        assert all(
            isinstance(skill, str)
            for skill in candidate["raw_skills"]
        )
        assert candidate["resume_text"].strip()


def test_job_schema(dataset):
    expected = {
        "job_id",
        "title",
        "required_skills",
        "preferred_skills",
        "created_at",
    }

    for job in dataset["jobs.jsonl"]:
        assert set(job) == expected
        assert isinstance(job["job_id"], str)
        assert job["title"].strip()
        assert isinstance(job["required_skills"], list)
        assert isinstance(job["preferred_skills"], list)
        assert job["required_skills"]
        assert not (
            set(job["required_skills"])
            & set(job["preferred_skills"])
        )


def test_application_schema(dataset):
    expected = {
        "candidate_id",
        "job_id",
        "applied_at",
        "shortlisted",
    }

    for application in dataset["applications.jsonl"]:
        assert set(application) == expected
        assert type(application["shortlisted"]) is int
        assert application["shortlisted"] in (0, 1)


def test_unique_candidate_ids(dataset):
    ids = [
        item["candidate_id"]
        for item in dataset["candidates.jsonl"]
    ]

    assert len(ids) == len(set(ids))


def test_unique_job_ids(dataset):
    ids = [
        item["job_id"]
        for item in dataset["jobs.jsonl"]
    ]

    assert len(ids) == len(set(ids))


def test_unique_application_pairs(dataset):
    pairs = [
        (item["candidate_id"], item["job_id"])
        for item in dataset["applications.jsonl"]
    ]

    assert len(pairs) == len(set(pairs))


def test_valid_application_references(dataset):
    candidate_ids = {
        item["candidate_id"]
        for item in dataset["candidates.jsonl"]
    }

    job_ids = {
        item["job_id"]
        for item in dataset["jobs.jsonl"]
    }

    for application in dataset["applications.jsonl"]:
        assert application["candidate_id"] in candidate_ids
        assert application["job_id"] in job_ids


def test_six_month_timestamp_window(dataset):
    timestamps = [
        parse_timestamp(job["created_at"])
        for job in dataset["jobs.jsonl"]
    ]

    timestamps.extend(
        parse_timestamp(application["applied_at"])
        for application in dataset["applications.jsonl"]
    )

    assert all(
        START_DATE <= timestamp < END_DATE
        for timestamp in timestamps
    )

    assert {timestamp.month for timestamp in timestamps} == {
        1, 2, 3, 4, 5, 6
    }


def test_applications_after_job_creation(dataset):
    jobs = {
        job["job_id"]: parse_timestamp(job["created_at"])
        for job in dataset["jobs.jsonl"]
    }

    for application in dataset["applications.jsonl"]:
        applied = parse_timestamp(application["applied_at"])
        created = jobs[application["job_id"]]

        assert applied >= created


def test_fresh_graduate_profiles(dataset):
    graduates = [
        candidate
        for candidate in dataset["candidates.jsonl"]
        if candidate["years_exp"] == 0
    ]

    assert len(graduates) == 45

    assert all(
        1 <= len(candidate["raw_skills"]) <= 3
        for candidate in graduates
    )


def test_realistic_skill_messiness(dataset):
    skills = [
        skill
        for candidate in dataset["candidates.jsonl"]
        for skill in candidate["raw_skills"]
    ]

    assert "Python" in skills
    assert "python " in skills
    assert "Node.js" in skills
    assert "NodeJS" in skills

    assert any(skill != skill.strip() for skill in skills)


def test_skill_alias_normalization():
    assert normalize_skill("Python") == normalize_skill("python ")
    assert normalize_skill("Node.js") == normalize_skill("NodeJS")
    assert normalize_skill("ML") == normalize_skill("Machine Learning")


def test_both_shortlisting_outcomes(dataset):
    labels = {
        application["shortlisted"]
        for application in dataset["applications.jsonl"]
    }

    assert labels == {0, 1}


def test_same_seed_byte_identical(tmp_path):
    first = tmp_path / "run_1"
    second = tmp_path / "run_2"

    generate_dataset(output_dir=first, seed=42)
    generate_dataset(output_dir=second, seed=42)

    for filename in FILENAMES:
        first_bytes = (first / filename).read_bytes()
        second_bytes = (second / filename).read_bytes()

        assert first_bytes == second_bytes

        assert (
            hashlib.sha256(first_bytes).hexdigest()
            == hashlib.sha256(second_bytes).hexdigest()
        )


def test_different_seed_changes_output(tmp_path):
    first = tmp_path / "seed_42"
    second = tmp_path / "seed_43"

    generate_dataset(output_dir=first, seed=42)
    generate_dataset(output_dir=second, seed=43)

    for filename in FILENAMES:
        assert (
            (first / filename).read_bytes()
            != (second / filename).read_bytes()
        )
