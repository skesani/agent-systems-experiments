.PHONY: reproduce
reproduce:
	python3 -m venv .venv
	.venv/bin/python -m pip install -q wasmtime==51.0.0
	.venv/bin/python run.py
	.venv/bin/python tests.py
