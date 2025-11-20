.PHONY: help run shell install clean status

# Default target - show help
.DEFAULT_GOAL := help

help:
	@echo "Available make targets:"
	@echo ""
	@echo "  make help     - Show this help message"
	@echo "  make run      - Activate virtual environment and start interactive shell"
	@echo "  make shell    - Same as 'make run' - activate venv and start shell"
	@echo "  make install  - Install packages from requirements.txt (if it exists)"
	@echo "  make status   - Show virtual environment status and Python info"
	@echo "  make clean    - Remove Python cache files (__pycache__, *.pyc, *.pyo)"
	@echo ""
	@echo "Quick start:"
	@echo "  1. Run 'make install' to install dependencies"
	@echo "  2. Run 'make run' to activate the environment and start working"
	@echo "  3. Run 'make status' to check if venv is active"

# Activate venv and start an interactive shell
# Preserve the current directory when starting the new shell
# Create a custom rcfile that sources user's .bashrc, then changes directory (overrides any cd in .bashrc)
run:
	@echo "Activating virtual environment..."
	@bash -c ' \
	DIR=$$(pwd); \
	cd "$$DIR" && \
	source .venv/bin/activate && \
	TMPRC=$$(mktemp) && \
	([ -f ~/.bashrc ] && echo "source ~/.bashrc" >> "$$TMPRC" || true) && \
	echo "cd \"$$DIR\"" >> "$$TMPRC" && \
	exec bash --rcfile "$$TMPRC" \
	'

# Alternative: Run a command in the activated environment
shell:
	@bash -c ' \
	DIR=$$(pwd); \
	cd "$$DIR" && \
	source .venv/bin/activate && \
	TMPRC=$$(mktemp) && \
	([ -f ~/.bashrc ] && echo "source ~/.bashrc" >> "$$TMPRC" || true) && \
	echo "cd \"$$DIR\"" >> "$$TMPRC" && \
	exec bash --rcfile "$$TMPRC" \
	'

# Install requirements if requirements.txt exists
install:
	@if [ -f requirements.txt ]; then \
		bash -c "source .venv/bin/activate && pip install -r requirements.txt"; \
	else \
		echo "No requirements.txt found. Skipping installation."; \
	fi

# Clean up __pycache__ and .pyc files
clean:
	find . -type d -name __pycache__ -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	@echo "Cleaned Python cache files"

# Show venv status
status:
	@echo "=== Virtual Environment Status ==="
	@if [ -d .venv ]; then \
		echo "✓ Virtual environment exists at .venv"; \
		echo ""; \
		if [ -n "$$VIRTUAL_ENV" ]; then \
			echo "✓ Virtual environment is ACTIVE"; \
			echo "  VIRTUAL_ENV=$$VIRTUAL_ENV"; \
		else \
			echo "✗ Virtual environment is NOT active"; \
			echo "  Run 'make run' or 'source .venv/bin/activate' to activate"; \
		fi; \
		echo ""; \
		echo "Python location:"; \
		bash -c "source .venv/bin/activate && which python"; \
		echo "Python version:"; \
		bash -c "source .venv/bin/activate && python --version"; \
	else \
		echo "✗ Virtual environment not found. Run: python3 -m venv .venv"; \
	fi

