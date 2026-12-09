.PHONY: build test test-cov migrate

build:
	python -m pip install -r requirements.txt

migrate:
	flask db upgrade

test:
	python -m pytest -q

test-cov:
	python -m pytest --cov=. --cov-report=html
