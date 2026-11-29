# ohtuvarasto26
[![GHA workflow badge](https://github.com/verakimo/ohtuvarasto26/actions/workflows/main.yml/badge.svg)](https://github.com/verakimo/ohtuvarasto26/actions)

[![codecov](https://codecov.io/gh/verakimo/ohtuvarasto26/graph/badge.svg?token=4UI1VTDRL6)](https://codecov.io/gh/verakimo/ohtuvarasto26)

Helsingin yliopiston Ohjelmistotuotanto-kurssin harjoitustehtävät (2026)

## Warehouse web app

Install the project and its dependencies with `uv sync`, then start the web
application with:

```sh
uv run python src/app.py
```

Open <http://127.0.0.1:5000> to create warehouses and add or remove items.
Warehouse data is held in memory and is cleared when the application stops.

Run the unit tests and Robot Framework acceptance tests with:

```sh
uv run coverage run --branch -m pytest
uv run robot --pythonpath src --pythonpath src/story_tests src/story_tests/acceptance.robot
```
