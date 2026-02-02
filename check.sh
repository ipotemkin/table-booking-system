#!/usr/bin/env bash

set -e

echo "formatting with black..."
black .

echo "checking with mypy..."
mypy src --exclude "backup|venv|sandbox|migrations|tests"

echo "checking with ruff..."
ruff check . --fix
