# Contributing Guide – ML Service

Thank you for contributing to the **DOST VI Decision Support System – Machine Learning Service**.

This repository contains the **core ML and AI logic** of the system, including:
- Model training and inference
- Feature processing and transformations
- Prediction and recommendation logic
- REST APIs consumed exclusively by the NestJS backend

Because this service directly impacts **decision-making and production outcomes**, we enforce strict contribution and review standards.

---

## 📌 General Rules

- All changes **must go through Pull Requests**
- Direct pushes to `main` are **not allowed**
- All development work is merged into `staged` first
- CI **must pass** before any merge
- Code quality, correctness, and clarity are non-negotiable

This repo follows **real-world production engineering practices**, not classroom shortcuts.

---

## 🌿 Branching Strategy

We follow a **two-stage merge flow**:

```txt
feature/* → staged → main
````

### Branch usage

| Branch      | Purpose                            |
| ----------- | ---------------------------------- |
| `feature/*` | Individual feature or fix branches |
| `staged`    | Integration & testing branch       |
| `main`      | Production-ready, stable code      |

### Rules

* All PRs **must target `staged`**
* Only tested and verified code from `staged` is merged into `main`
* CI must pass on `staged` before promoting to `main`

---

## 🧪 Quality Assurance & CI

This repository uses **two CI pipelines**:

### 1. Quality Assurance (QA)

**Runs on every push to any branch**

Checks include:

* Linting via **ruff**
* Type correctness
* Unit tests via **pytest**
* Basic service validation

### 2. Docker Validation

**Runs on PRs targeting `staged` and `main`**

Checks include:

* Docker image build
* Container startup validation
* Runtime sanity checks

> ❌ If CI fails, the PR will not be merged. No exceptions.

---

## 🧠 Development Standards

### Code Style

* Follow **PEP 8**
* Enforced automatically using **ruff**
* Keep functions small, testable, and readable
* Prefer explicit logic over “clever” one-liners

### Linting & Formatting

Before pushing, always run:

```bash
poetry run ruff check .
poetry run ruff format .
```

Fix issues locally — do **not** rely on CI to clean up after you.

---

## 🧪 Testing Requirements

* All new logic **must include tests**
* Tests live in `app/tests/`
* Use **pytest**
* Test both:

  * Happy paths
  * Failure / edge cases

Run tests locally before pushing:

```bash
poetry run pytest
```

If you skip tests, expect your PR to be blocked.

---

## 🔐 Security & Access Rules

* This service is **not public-facing**
* All requests must originate from the **NestJS backend**
* Authentication is enforced using `ML_SERVICE_AUTH_KEY`
* Do **not** add public auth, OAuth, or user-facing logic here

### Environment Variables

* Use `.env` locally
* Never commit `.env` files
* Only `.env.example` is allowed in Git

---

## 🧠 Machine Learning Guidelines

* Training logic lives in this repository
* **Training datasets must never be committed**
* Models are serialized using `.pkl`
* Feature logic must be deterministic and reproducible
* Avoid hidden state, global mutations, or implicit assumptions

> If a model cannot be explained to another engineer, it does not belong here.

---

## 🧾 Commit Standards

* Follow conventional, clear commit messages
* One logical change per commit
* Avoid “fix stuff”, “update”, or “WIP” commits

**Good examples:**

```txt
feat: add repayment risk classifier
fix: validate input schema for prediction endpoint
test: add edge case coverage for missing values
```

---

## 📞 Questions & Coordination

If you are unsure about:

* Model design decisions
* Feature engineering approaches
* API contracts with the backend

Discuss it **before** implementing.
Silent assumptions are how production ML breaks.