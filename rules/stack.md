# Default Stack

One default per layer. Deviate only with a stated reason; repos marked "experiment" are exempt. These steer new work, not existing repos. To change a default, edit this file and re-run `install.sh` (Codex/OpenCode copies are generated).

| Layer | Default |
|---|---|
| Shared base | GitHub + Actions, Docker for anything deployed (multi-stage, non-root), Postgres as the one relational DB, secrets via env vars or the platform store, never in git |
| Python | `uv`, `ruff`, `ty`, `pytest`; Pydantic for schemas and config |
| Data / ML | pandas (polars allowed), scikit-learn, XGBoost/LightGBM, PyTorch + Lightning, MLflow |
| Databricks pipelines | PySpark + Spark SQL on Delta, Unity Catalog, Jobs, Asset Bundles. pandas if it fits in memory, Spark if it needs a cluster |
| Python services | FastAPI; SQLAlchemy 2 + Alembic when the service owns a Postgres schema |
| Internal tools | Streamlit |
| Hosting | Batch and model serving on Databricks |

Not for new projects: Flask, Django.

Web/app layers (frontend, web database, hosting) are in `rules/web.md`, which loads only with web files.
