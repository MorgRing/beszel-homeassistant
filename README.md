# Beszel Home Assistant

A custom Home Assistant integration for monitoring Beszel systems.

## Project status

<badge>Early development</badge>

The repository currently contains the initial development scaffold. The Beszel API
connection and sensor implementation are not yet available.

## Planned features

- Connect directly to a Beszel Hub.
- Configure the integration through the Home Assistant UI.
- Monitor system health and resource usage.
- Add Docker container monitoring where supported by the Beszel API.

Feature availability will be based on verified Beszel API capabilities.

## Development

The repository includes a GitHub Codespaces development container and a GitHub
Actions workflow for basic validation.

Open the repository in a Codespace, then install the development dependencies:

```bash
pip install -e ".[dev]"
```

Run the checks:

```bash
ruff check .
pytest
```

## Installation

Installation instructions will be added when the first working integration
version is ready.
