.PHONY: help install dev test demo wheel jsonschema clean

PYTHON ?= python3

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

install: ## Install TypeForge into the current environment
	$(PYTHON) -m pip install .

dev: ## Install in editable mode
	$(PYTHON) -m pip install -e .

test: ## Run the full standard-library unittest suite
	$(PYTHON) -m unittest discover -s tests -t . -v

demo: ## Run every bundled example
	$(PYTHON) examples/01_basic.py
	$(PYTHON) examples/02_nested_models.py
	$(PYTHON) examples/03_coercion_transforms.py
	$(PYTHON) examples/04_env_config.py
	$(PYTHON) examples/05_declarative_spec.py

wheel: ## Build a wheel into dist/ (needs wheel/build support from pip)
	$(PYTHON) -m pip wheel . --no-deps -w dist

clean: ## Remove build artifacts
	rm -rf build dist *.egg-info src/*.egg-info
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
