.PHONY: install lint test run demo prod logs fe-install fe-dev fe-build

install:
	pip install -r requirements.txt -r requirements-dev.txt

lint:
	ruff check app tests scripts

test:
	pytest -q

run:
	uvicorn app.main:app --reload --port 8000

demo:
	python scripts/demo.py

prod:
	docker compose up --build -d

logs:
	docker compose logs -f api

# ---- 前端 ----
fe-install:
	cd frontend && npm install

fe-dev:
	cd frontend && npm run dev

fe-build:
	cd frontend && npm run build
