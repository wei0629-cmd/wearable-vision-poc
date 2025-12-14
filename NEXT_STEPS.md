# NEXT STEPS — wearable-vision-poc

This file lists short-term, medium-term and optional improvements so the project can be resumed quickly.

## Short-term (next session)
- Create a public repository on GitHub named `wearable-vision-poc` and push the cleaned local branch.
- Rename local `master` branch to `main` and set upstream to remote `origin/main`.
- Add a small release with ONNX / quantized artifacts attached (optional — release artifacts can be large).

## Medium-term (near future)
- Add Dockerfile and a small smoke-test CI workflow to run basic tests + a small smoke inference.
- Add a `requirements.txt` (or `pyproject.toml`) and `requirements-dev.txt` for reproducible setups.
- Add example model download script or GitHub Actions step so CI can exercise export/quantize scripts.

## Long-term / Nice-to-have
- Improve tests to include model-export/minimal quantize tests that don't require large artifacts.
- Add more translations, larger annotated datasets, and a sample recorded demo for accessibility testing.
- Add a proper release & artifact pipeline that stores large models in GitHub Releases or external storage.

---

When you (or I) re-open this workspace, we can follow this checklist and complete remote creation/push.
