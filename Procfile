web: uvicorn mind_dm.api.app:create_app --factory --host 0.0.0.0 --port ${PORT:-8000} --workers 4
release: python scripts/ops/run_migrations.py --target head
