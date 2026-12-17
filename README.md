# Beszel Home Assistant

A custom Home Assistant integration that connects directly to a [Beszel Hub](https://beszel.dev/) and exposes CPU, memory, and disk usage as Home Assistant sensors.

## Status

**Early release: 0.1.0**

The integration has automated tests for API communication, config-entry setup, sensor updates, missing data, multiple systems, and systems discovered after setup. It has not yet been field-tested against every Beszel Hub setup. Please report issues through [GitHub Issues](https://github.com/MorgRing/beszel-homeassistant/issues).

## Features

- Direct connection to the Beszel Hub API. No MQTT bridge or additional container is required.
- Configuration through the Home Assistant UI.
- CPU, memory, and disk usage sensors for each monitored system.
- Periodic updates and automatic discovery of systems added in Beszel.
- Local polling. Your Beszel Hub remains on your own network.

## Installation with HACS

This repository is currently distributed as a **custom HACS repository** and is not yet listed in the default HACS store.

1. In Home Assistant, open **HACS**.
2. Open the menu in the top-right corner and choose **Custom repositories**.
3. Add `https://github.com/MorgRing/beszel-homeassistant`.
4. Select **Integration** as the category and add the repository.
5. Find **Beszel** in HACS and download it.
6. Restart Home Assistant.
7. Go to **Settings → Devices & services → Add integration**.
8. Search for **Beszel**, then enter your Hub URL and Beszel credentials.

Use the URL of your Beszel Hub, including its port if needed, for example `http://beszel.local:8090`.

## Manual installation

1. Download the ZIP archive from the latest [GitHub Release](https://github.com/MorgRing/beszel-homeassistant/releases).
2. Copy the `custom_components/beszel` directory into your Home Assistant `config/custom_components/` directory.
3. Restart Home Assistant.
4. Add **Beszel** from **Settings → Devices & services**.

## Troubleshooting and support

- Check Home Assistant logs for entries related to `beszel`.
- Confirm that Home Assistant can reach the Beszel Hub URL.
- Confirm that the Beszel account can sign in to the Hub.
- Report bugs or feature requests at [GitHub Issues](https://github.com/MorgRing/beszel-homeassistant/issues).

## Development

The repository includes a GitHub Codespaces development container and GitHub Actions validation.

Install development dependencies:

```bash
pip install -e ".[dev]"
```

Run checks locally:

```bash
ruff check .
python -m compileall -q custom_components tests
pytest
```

## License

MIT
