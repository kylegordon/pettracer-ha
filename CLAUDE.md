# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

All development runs inside Docker — do not install dependencies directly on the host.

Build the dev image (required once, and after `requirements-test.txt` or the `manifest.json` requirements change; it installs `pettracer-client` at the manifest's pinned version):
```bash
docker build -f Dockerfile.dev -t pettracer-dev .
```

Run tests with coverage:
```bash
docker run --rm -v "$PWD":/workspace pettracer-dev \
  pytest --cov=custom_components.pettracer --cov-report=term -v
```

Run a single test file:
```bash
docker run --rm -v "$PWD":/workspace pettracer-dev \
  pytest tests/test_sensor.py -v
```

Lint and format:
```bash
docker run --rm -v "$PWD":/workspace pettracer-dev ruff check custom_components/pettracer/
docker run --rm -v "$PWD":/workspace pettracer-dev ruff format custom_components/pettracer/
```

Validate JSON files after editing (CI blocks on invalid JSON):
```bash
docker run --rm -v "$PWD":/workspace pettracer-dev \
  python -m json.tool custom_components/pettracer/manifest.json
```

Open an interactive shell in the container:
```bash
docker run --rm -it -v "$PWD":/workspace pettracer-dev bash
```

## Architecture

This is a Home Assistant custom component that bridges the PetTracer GPS collar cloud API to HA entities. The external `pettracer-client` PyPI package handles all API communication.

**Dependency pin:** `pettracer-client` is pinned only in `manifest.json` `requirements`. Renovate (`renovate.json`, `homeassistant-manifest` manager only) opens PRs for new PyPI versions; Dependabot still handles GitHub Actions and `requirements-test.txt`. The CI test job installs the client version straight from `manifest.json`, so never hard-code it elsewhere.

**Setup flow:** `config_flow.py` collects credentials → `__init__.py` authenticates and creates a `PetTracerDataUpdateCoordinator` → coordinator is stored in `hass.data[DOMAIN][entry_id]` → three platforms (`binary_sensor`, `device_tracker`, `sensor`) each pull the coordinator from `hass.data` and register entities per device.

**Data flow:** The coordinator calls `client.get_all_devices()` every 60 seconds. Each platform's `async_setup_entry` iterates `coordinator.data["devices"]` and creates entities. Entities extend `CoordinatorEntity` and call `_get_device_data()` to look up their specific device by `device.id` from the coordinator's latest data.

**HTTP session:** build the client as `PetTracerClient()` and register `entry.async_on_unload(client.close)` straight away (config flow: `async with client:`). pettracer-client 0.3.3's login breaks with HA's shared orjson session (wrong Content-Length, request times out); switch back to `async_get_clientsession(hass)` once upstream ships the fix.

**Errors:** pettracer-client raises a plain `PetTracerError` for everything and keeps the aiohttp error as `__cause__`. `utils.is_auth_error()` treats a 401 (wrong password) or 403 (expired/invalid token) cause as an auth failure; anything else is an outage. Auth failures → `ConfigEntryAuthFailed` / `invalid_auth`; outages → `ConfigEntryNotReady` / `UpdateFailed` / `cannot_connect`. A total-request timeout surfaces as a bare `TimeoutError` (not wrapped) and also counts as an outage. On a poll that gets 401/403 the coordinator logs in once with the stored credentials and retries before starting reauth. Tests build errors with the `pettracer_error` fixture so they carry a realistic cause.

**Sensor pattern:** `sensor.py` uses `PetTracerSensorEntityDescription` (a frozen dataclass extending `SensorEntityDescription`) with a `value_fn: Callable[[device], Any]` field. Adding a new sensor means writing a `_get_*` function and adding an entry to `SENSOR_DESCRIPTIONS` — no new class needed.

**Test fixtures:** `tests/conftest.py` builds `mock_device` / `mock_device_no_position` with the library's own `Device.from_dict()` from a realistic API payload (`device_payload` fixture for variants), and the client fixtures use `create_autospec(PetTracerClient, instance=True)`. Keep it that way: plain `MagicMock` devices hide library field renames, so a dependency bump would pass CI while breaking entities.

**Binary sensors:** `binary_sensor.py` has two concrete classes (`PetTracerAtHomeBinarySensor`, `PetTracerChargingBinarySensor`). These follow the same `CoordinatorEntity` + `_get_device_data()` pattern but are explicit classes rather than description-driven.

## CI Behaviour

- **Tests** (`pytest` job): must pass; enforces ≥90% branch coverage (`--cov-branch`, then `coverage report --fail-under=90`).
- **Validate** job: blocks on invalid JSON in `manifest.json`, `strings.json`, `translations/en.json`, `hacs.json`.
- **HA canary** (`ha-canary.yml`): runs the tests daily against the newest Home Assistant release, beta and dev, so a breaking core change shows up before the production upgrade. A failure there means a newer HA breaks the integration or its tests (dev failures can also be churn on HA's dev branch); the main Test workflow stays on the pinned `pytest-homeassistant` version.
- `tests/test_full_setup.py` sets up the entry without patching platform forwarding, so entities reach HA's entity and device registries. Keep it that way: it is the test that catches new registry validation (e.g. HA 2026.12 rejecting a non-string `sw_version`).
- **Lint** job: blocking. Runs `ruff check` and `ruff format --check` on `custom_components/pettracer/` with the ruff version pinned in `requirements-test.txt` (also in the dev image). Tests are not linted.
- Every push to `master` updates the `release/next` PR, which bumps the version. Merging that PR (commit message `chore: release v…`) publishes the GitHub release and HACS ZIP. Don't bump the version by hand.
- Release notes are grouped by PR label (`.github/release.yml`): `enhancement` = Features, `bug` = Fixes, `chore`/`dependencies` = Chores. Label every PR you open.
