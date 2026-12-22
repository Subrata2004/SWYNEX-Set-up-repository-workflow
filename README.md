# SWYNEX DevOps Internship - Task 01: Set Up Repository Workflow

## Project Overview
This repository implements a simulated delivery pipeline workflow with a structured Git branching model, automated CSV validation via GitHub Actions, and a protected `main` release path enforced by the `protect-main` branch ruleset. All datasets in this repository are fictional synthetic practice inputs.

## Workflow Diagram

```mermaid
flowchart LR
    A["feature/* branch<br/>Local edits and synthetic tests"] -->|Pull Request| B["GitHub Actions CI<br/>scripts/validate.py"]
    B -->|Validation Fails| C["PR Blocked<br/>Fix data or code"]
    C --> A
    B -->|Validation Passes| D["develop branch<br/>Integration"]
    D -->|Release Pull Request| E["Protected main branch<br/>PR and 'validate' check required<br/>Direct push blocked by ruleset"]
```

## Repository Structure
- `data/original/` - Untouched supplied inputs (`practice-data.csv`, `data-dictionary.csv`, `mock-input.json`).
- `data/working/` - Working copy (`practice-data-working.csv`) plus synthetic negative test files (`test-missing-input.csv`, `test-invalid-constraint.csv`).
- `scripts/validate.py` - Python validator enforcing required columns, non-empty values, allowed values, and non-negative integer duration.
- `.github/workflows/validate-data.yml` - GitHub Actions workflow triggered on pull requests and pushes to run validation and report the `validate` status check.
- `evidence/` - Completed `validation-template.csv` and verification screenshots.

## Validation Rules & Assumptions
- **Dataset:** 24 records across 5 required fields (`run_id`, `stage`, `status`, `duration_seconds`, `version`).
- **`stage`:** Allowed values are `received`, `processing`, `shipped`, and `complete`.
- **`status`:** Allowed values are `open`, `pending`, and `closed`.
- **`duration_seconds`:** Must be a non-negative integer (seconds).
- **Missing-value policy:** Blank or missing fields are not silently replaced; validation fails immediately.
- **Branch protection (`protect-main`):** Active ruleset targeting `main` with an empty bypass list, requiring pull requests and the `validate` status check before merging, and blocking force pushes and deletions.

## How to Reproduce Locally
```bash
git clone https://github.com/Subrata2004/SWYNEX-Set-up-repository-workflow.git
cd SWYNEX-Set-up-repository-workflow
python scripts/validate.py data/working/practice-data-working.csv
python scripts/validate.py data/working/test-missing-input.csv
python scripts/validate.py data/working/test-invalid-constraint.csv
```

## Validation Summary
Full expected vs. observed results are recorded in `evidence/validation-template.csv`:
1. **T01 (Normal input):** Valid 24-record CSV passes `scripts/validate.py` and GitHub Actions CI (`evidence/case1-pass.png`, `evidence/case2-pass.png`).
2. **T02 (Missing input):** `test-missing-input.csv` fails on Row 2 missing `duration_seconds` (`evidence/case3-validation-fail.png`).
3. **T03 (Constraint violation & branch protection):** `test-invalid-constraint.csv` fails on invalid stage `'cancelled'` and negative duration `-15` (`evidence/case3-validation-fail.png`); direct push to `main` is rejected with `GH013` (`evidence/case4-protected-block.png`).

## Limitations
- Uses fictional synthetic CSV files rather than a live database or production environment.
- Single-maintainer repository, so mandatory peer-review approvals are set to `0` to allow merging validated PRs.
- GitHub Actions runs validation against `data/working/practice-data-working.csv`; negative test files are run locally so release branches remain green.
