.PHONY: install run test lint coverage clean

install:
	pip install -r requirements.txt

run:
	./run.sh $(ARGS)

test:
	python -m pytest -q

lint:
	ruff check src tests

coverage:
	python -m pytest --cov=src --cov-report=term-missing

clean:
	rm -rf .pytest_cache .ruff_cache htmlcov .coverage
