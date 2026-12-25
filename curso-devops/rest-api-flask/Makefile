.PHONY: test compose down
test:
	python -m flake8 application tests config.py wsgi.py
	python -m pytest -q tests
compose:
	docker compose up --build -d
down:
	docker compose down
