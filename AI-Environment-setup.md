# AI Environment Setup

**Project:** AI-Based Facial Recognition, Identity Verification & Workforce Management Platform
**Team:** Team 1 (AI/ML)
**Author:** Shamanth N B, DevOps Engineer
**Date:** 30 November 2026 (Week 2, Day 1)
**Repository:** `team-1-ai-ml`

## 1. Purpose

This document describes the reproducible development environment for the AI subsystem. It lets every team member run the same Python, ONNX Runtime (CPU), OpenCV and NumPy stack in Docker and confirms that the three approved models can be loaded:

| Model | Purpose | Owner |
|-------|---------|-------|
| SCRFD | Face detection | Saniya |
| MobileFaceNet | Face embeddings and recognition | Vishnu Vardhan |
| MiniFASNetV2 | Liveness / anti-spoofing | Jeevan |

## 2. Stack and Versions

| Component | Version | Notes |
|-----------|---------|-------|
| Base image | `python:3.10-slim` | Python 3.10 |
| NumPy | 1.26.4 | |
| OpenCV | `opencv-python-headless` 4.9.0.80 | Headless build, no GUI or libGL needed |
| ONNX Runtime | 1.17.1 | CPU only (`CPUExecutionProvider`) |
| pytest / flake8 | 8.1.1 / 7.0.0 | Used from Day 2 for tests and CI |

Versions are pinned in `requirements.txt`. If a model needs a different version, change it there and record the reason in the Known Issues table.

## 3. Prerequisites

- Docker Engine and Docker Compose v2
- Git and Git LFS (`git lfs install` run once per machine)
- Access to the `team-1-ai-ml` repository and the approved model files

## 4. Files in This Setup

| File | Purpose |
|------|---------|
| `Dockerfile` | Builds the AI service image (non-root user, cached dependency layer) |
| `docker-compose.yml` | Runs the service, mounts models, datasets and logs |
| `.env.example` | Template for environment variables (copy to `.env`) |
| `requirements.txt` | Pinned Python dependencies |
| `scripts/check_env.py` | Validates dependencies, CPU provider and model loading |
| `.gitignore` / `.dockerignore` | Keep secrets, datasets and models out of Git history and the image |
| `.gitattributes` | Tracks `.onnx` model files with Git LFS |

The Dockerfile copies `src/`, `scripts/` and `configs/`, so those folders must exist in the repository (they do from Week 1; add a `.gitkeep` if one is empty).

## 5. Directory Layout

```
team-1-ai-ml/
├── src/
├── models/
│   ├── detection/          # SCRFD
│   ├── recognition/        # MobileFaceNet
│   └── anti_spoofing/      # MiniFASNetV2
├── datasets/               # mounted read-only, never committed (see section 9)
├── configs/
├── scripts/
│   └── check_env.py
├── logs/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .gitignore
├── .gitattributes
└── .dockerignore
```

## 6. Quick Start

```bash
git clone <repository-url> team-1-ai-ml
cd team-1-ai-ml
git lfs pull                      # download model files
cp .env.example .env              # then edit model file names if needed
docker compose build
docker compose up -d
docker compose logs ai-service    # shows the environment check result
```

A healthy start ends with `RESULT: PASS` in the logs. The container then keeps running for development.

Open a shell or run commands inside it:

```bash
docker compose exec ai-service bash
docker compose exec ai-service python scripts/check_env.py
```

Stop everything:

```bash
docker compose down
```

## 7. Configuration

Settings come from `.env` (never committed). Copy `.env.example` and adjust:

| Variable | Purpose | Default |
|----------|---------|---------|
| `APP_ENV` | Environment name | `development` |
| `LOG_LEVEL` | Logging verbosity | `INFO` |
| `LOG_DIR` | Log directory inside the container | `/app/logs` |
| `ONNX_PROVIDER` | Execution provider | `CPUExecutionProvider` |
| `DETECTION_MODEL_PATH` | SCRFD model file | `/app/models/detection/scrfd.onnx` |
| `RECOGNITION_MODEL_PATH` | MobileFaceNet model file | `/app/models/recognition/mobilefacenet.onnx` |
| `ANTISPOOF_MODEL_PATH` | MiniFASNetV2 model file | `/app/models/anti_spoofing/minifasnetv2.onnx` |
| `STRICT_MODELS` | Fail the check if a model file is missing | `false` |

The file names above are placeholders. Update them to the exact approved model files.

## 8. Model Storage and Versioning

- Each model has its own directory under `models/`.
- `models/` is mounted read-only into the container at `/app/models`, so models are not baked into the image.
- `.onnx` files are tracked with Git LFS (`.gitattributes`), not stored as ordinary Git blobs.
- `scripts/check_env.py` prints the SHA-256 hash of every model it finds. Record these hashes in the table below whenever a model is added or replaced.

| Model | File | Source / version | SHA-256 | Date added | Owner |
|-------|------|------------------|---------|------------|-------|
| SCRFD | | | | | Saniya |
| MobileFaceNet | | | | | Vishnu Vardhan |
| MiniFASNetV2 | | | | | Jeevan |

If a model file is only a few bytes, it is an LFS pointer and was not downloaded. Run `git lfs pull`.

## 9. Biometric Data Handling

- `datasets/` is excluded from Git (`.gitignore`) and from the Docker image (`.dockerignore`).
- Datasets are mounted read-only at `/app/datasets` and shared through a controlled location with access limited to authorized team members.
- Do not use unauthorized or publicly collected facial images as an unrestricted biometric dataset.
- Dataset structure, consent and access records are owned by Mehak.

## 10. Verification

`scripts/check_env.py` checks the following and exits with a non-zero code on a hard failure:

1. Python, NumPy, OpenCV and ONNX Runtime versions
2. `CPUExecutionProvider` is available
3. Each model file exists, is not an LFS pointer, and loads in ONNX Runtime
4. Input and output tensor names, shapes and types of each loaded model (useful for the loading reports due from Saniya, Vishnu and Jeevan)

Record your results:

| # | Check | Expected | Result | Date |
|---|-------|----------|--------|------|
| 1 | `docker compose build` | Completes without errors | | |
| 2 | `docker compose up -d` | Container healthy | | |
| 3 | ONNX Runtime providers | Includes `CPUExecutionProvider` | | |
| 4 | Dependencies import | NumPy, OpenCV, ONNX Runtime load | | |
| 5 | SCRFD loads | `status: OK` with tensor details | | |
| 6 | MobileFaceNet loads | `status: OK` with tensor details | | |
| 7 | MiniFASNetV2 loads | `status: OK` with tensor details | | |
| 8 | Clean rebuild | Works after `docker compose down --rmi all --volumes` and `build --no-cache` | | |

## 11. Troubleshooting

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| `status: MISSING` for a model | File not in `models/` or wrong name in `.env` | Check the path and file name |
| `file is tiny; may be a Git LFS pointer` | LFS files not downloaded | Run `git lfs pull` |
| `.env` not found on `docker compose up` | `.env` not created | Run `cp .env.example .env` |
| `CPUExecutionProvider` missing | Wrong ONNX Runtime package | Reinstall `onnxruntime` from `requirements.txt` |
| Model load error | Model needs a different ONNX Runtime version or opset | Record in Known Issues and report to the model owner |
| `COPY` fails during build | `src/`, `scripts/` or `configs/` missing | Create the folder or add a `.gitkeep` |

## 12. Known Issues and Notes

| # | Issue | Owner | Status |
|---|-------|-------|--------|
| 1 | | | |

## 13. Next Steps

- Day 2: add `.env` separation for development and test, linting, unit tests and pull-request checks to CI
- Day 3: run pytest inside CI and publish test reports as CI artifacts
- Day 4: review logging, branch protection and model storage arrangements
- Day 5: demonstrate the environment and confirm every member can reproduce it
