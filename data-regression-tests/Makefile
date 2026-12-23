.PHONY: install format run

install:
	poetry install

format:
	poetry run isort src
	poetry run black src

run:
	poetry run regression
