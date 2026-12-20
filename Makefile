.PHONY: reproduce
reproduce:
	python3 -m venv .venv
	.venv/bin/python -m pip install -q wasmtime==51.0.0 matplotlib==3.11.2
	.venv/bin/python run.py
	.venv/bin/python tests.py
	.venv/bin/python sensitivity.py > results/controls.txt
	.venv/bin/python figures.py
