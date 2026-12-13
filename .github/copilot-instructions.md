# PetTracer Home Assistant Integration - Copilot Instructions

## Repository Overview

This is a **Home Assistant custom integration** for PetTracer GPS pet collars. It's a small Python project (~734 lines of code) that provides device tracking and sensor entities for pet location monitoring.

**Key Facts:**
- **Type:** Home Assistant custom component (HACS-compatible)
- **Language:** Python 3.12+
- **Framework:** Home Assistant 2024.11+
- **Dependencies:** pettracer-client from PyPI, pinned only in `manifest.json` (Renovate opens bump PRs; CI installs the pinned version from there)
- **Size:** 7 Python source files in `custom_components/pettracer/`, plus tests
- **Test Coverage:** minimum required: 90%

## Project Structure

```
pettracer-ha/
├── custom_components/pettracer/    # Main integration code
│   ├── __init__.py                 # Integration setup & DataUpdateCoordinator
│   ├── config_flow.py              # UI configuration flow
│   ├── const.py                    # Constants (DOMAIN, UPDATE_INTERVAL_SECONDS)
│   ├── device_tracker.py           # Device tracker entities (~104 lines)
│   ├── sensor.py                   # Sensor entities (~216 lines)
│   ├── manifest.json               # Integration metadata (CRITICAL)
│   ├── strings.json                # UI strings
│   └── translations/en.json        # English translations
├── tests/                          # Test suite (pytest)
│   ├── conftest.py                 # Test fixtures
│   ├── test_config_flow.py
│   ├── test_const.py
│   ├── test_device_tracker.py
│   ├── test_init.py
│   └── test_sensor.py
├── .github/workflows/              # CI/CD automation
│   ├── test.yml                    # Main test pipeline (runs on PR/push)
│   ├── ha-canary.yml               # Daily tests against newest HA release, beta and dev
│   └── release.yml                 # Release PR on every merge; publishes when the release PR merges
├── pyproject.toml                  # Pytest & coverage configuration
├── requirements-test.txt           # Test dependencies
├── hacs.json                       # HACS compatibility metadata
└── README.md, CLAUDE.md            # Documentation
```

## Critical Build & Test Commands

### Installation & Setup

**ALWAYS run these commands in sequence before testing:**

```bash
# Install test deps and pettracer-client at the version pinned in manifest.json
# (REQUIRED - takes ~60 seconds)
pip install -r requirements-test.txt $(jq -r '.requirements[]' custom_components/pettracer/manifest.json)
```

**Important:** The `pytest-homeassistant` package automatically installs Home Assistant. Do NOT install homeassistant separately unless already done.

### Testing

**Run tests with coverage (PRIMARY validation method):**

```bash
pytest --cov=custom_components.pettracer --cov-report=term -v
```

**Expected result:**
- All tests pass
- Coverage ≥90%
- Test runtime: ~2 seconds

**Run specific test file:**

```bash
pytest tests/test_config_flow.py -v
```

**Common test issues:**
- If tests fail with import errors, ensure both test and runtime dependencies are installed
- Async tests use `pytest-asyncio` with `asyncio_mode = "auto"` (configured in pyproject.toml)

### Linting

**Check code with ruff (runs in CI):**

```bash
# Install the ruff version CI uses
pip install $(grep '^ruff==' requirements-test.txt)

# Check for lint errors
ruff check custom_components/pettracer/ --output-format=github

# Check formatting (blocks CI)
ruff format --check custom_components/pettracer/
```

**Important:** Both `ruff check` and `ruff format --check` block CI. Run them before pushing.

### JSON Validation

**ALWAYS validate JSON files after editing:**

```bash
# Validate all JSON files (runs in CI validate job)
python -c "import json; json.load(open('custom_components/pettracer/manifest.json'))"
python -c "import json; json.load(open('custom_components/pettracer/strings.json'))"
python -c "import json; json.load(open('custom_components/pettracer/translations/en.json'))"
python -c "import json; json.load(open('hacs.json'))"
```

**Critical:** Invalid JSON in manifest.json will break the integration completely.

## CI/CD Pipeline

The repository's main GitHub Actions workflows:

### test.yml (Main Validation Pipeline)

**Triggers:** Push/PR to master, main, or dev branches

**3 Jobs:**

1. **test** - Run test suite
   - Python 3.14
   - Installs: requirements-test.txt + pettracer-client at the version pinned in manifest.json
   - Runs: `pytest --cov=custom_components.pettracer --cov-branch --cov-report=xml --cov-report=term -v`
   - Uploads coverage to Codecov
   - **Enforces minimum 90% coverage** with `coverage report --fail-under=90`
   - **This job MUST pass**

2. **lint** - Code quality (BLOCKING)
   - Python 3.14, ruff version pinned in requirements-test.txt
   - Runs: `ruff check` and `ruff format --check` on `custom_components/pettracer/`
   - **This job MUST pass**

3. **validate** - JSON validation (BLOCKING)
   - Validates manifest.json, strings.json, translations, hacs.json
   - **This job MUST pass**

### ha-canary.yml (Daily HA canary)

**Triggers:** Daily schedule, manual dispatch, and PRs that change the workflow

- Runs the tests against the newest Home Assistant release, beta and dev, separately from the pinned version test.yml uses
- A failure means a newer HA breaks the integration or its tests (dev failures can also be churn on HA's dev branch)
- `tests/test_full_setup.py` is the test that reaches HA's entity and device registries; never patch platform forwarding there

### release.yml (Release automation)

**Triggers:** Every push to master

**Behavior:**
- Creates or updates the `release/next` PR, which bumps the patch version and lists merged PRs grouped by label (`.github/release.yml`)
- Merging that PR (`chore: release v…`) tags, publishes the GitHub release and uploads the HACS ZIP
- Never bump the version in manifest.json by hand

## Making Code Changes

### Typical Development Workflow

1. **Make changes** to files in `custom_components/pettracer/`
2. **Run tests immediately:**
   ```bash
   pytest --cov=custom_components.pettracer --cov-report=term -v
   ```
3. **Fix any test failures** before proceeding
4. **Validate JSON** if you edited manifest.json, strings.json, or translations
5. **Run linting** (blocks CI):
   ```bash
   ruff check custom_components/pettracer/
   ruff format --check custom_components/pettracer/
   ```
6. **Update tests** if you changed functionality
7. **Verify coverage** stays ≥90%

### Common File Edit Patterns

**Editing manifest.json:**
- ALWAYS validate JSON syntax after editing
- Version format: "X.Y.Z" (e.g., "1.0.1")
- Never change the version by hand; the release PR does it
- Required fields: domain, name, version, requirements, documentation, codeowners

**Editing Python files:**
- Follow existing code patterns
- Use async/await for I/O operations
- Use Home Assistant's DataUpdateCoordinator pattern (see __init__.py)
- Add corresponding tests in tests/ directory
- Import from homeassistant.const for standard constants

**Adding new sensor types:**
- Edit sensor.py to add new sensor class
- Add test in test_sensor.py
- Update device_tracker.py if needed for device tracker attributes

### Test Development

**Test fixtures** are in `tests/conftest.py`:
- `mock_pettracer_client_init` - API client autospecced from the real `PetTracerClient` (config-flow tests autospec it inline)
- `mock_device` - real `pettracer.types.Device` built with `Device.from_dict()` from a realistic payload
- `mock_device_no_position` - same, with `lastPos` set to None
- `device_payload` - the payload builder, for tests that need a variant device
- All tests use pytest-homeassistant fixtures

**Test patterns:**
- Use `@pytest.mark.asyncio` for async tests (auto-enabled via pyproject.toml)
- Mock the PetTracerClient from pettracer library
- Use HomeAssistant test fixtures from pytest-homeassistant
- Coverage requirement: 90% minimum

## Key Architecture Details

### Integration Flow
1. **Config Flow** (config_flow.py): User enters credentials via UI
2. **Setup** (__init__.py): Authenticates with PetTracerClient, creates DataUpdateCoordinator
3. **Platforms**: Forwards to device_tracker and sensor platforms
4. **Updates**: Coordinator polls every 60 seconds (UPDATE_INTERVAL_SECONDS)

### Data Flow
- PetTracerClient (external library) → DataUpdateCoordinator → Entities
- Coordinator calls `client.get_all_devices()` every 60 seconds
- Each device creates: 1 device_tracker + 12 sensor + 2 binary_sensor entities

### Entity Structure
**Device Tracker** (device_tracker.py):
- Shows pet location on map
- Provides GPS coordinates, battery, and metadata as attributes

**Sensors** (sensor.py):
- Battery Level (%), Battery Voltage (mV)
- Latitude, Longitude, GPS Accuracy (m)
- Last Contact (timestamp), Position Time (timestamp)
- Satellites (count), Signal Strength (dBm)
- Status, Mode, Charge State (enum: charging / charged / off_charger, from `chg` + `flags` bit 0x02; see README "How charging is reported")

**Binary sensors** (binary_sensor.py):
- At Home, Charging (raw `chg`; turns off when fast charge ends, not when full)

### Important Constants (const.py)
- `DOMAIN = "pettracer"`
- `UPDATE_INTERVAL_SECONDS = 60`
- `CONF_USERNAME`, `CONF_PASSWORD` for credentials

## Troubleshooting Common Issues

### Tests fail with "ModuleNotFoundError: pettracer"
**Solution:** Install the pinned client: `pip install $(jq -r '.requirements[]' custom_components/pettracer/manifest.json)`

### Tests fail with Home Assistant import errors
**Solution:** Run `pip install -r requirements-test.txt` (includes pytest-homeassistant which installs Home Assistant)

### Coverage drops below 90%
**Solution:** Add tests for new code or remove untested code paths

### JSON validation fails
**Solution:** Check JSON syntax with an online validator or `python -m json.tool filename.json`

### CI "validate" job fails
**Solution:** Run local JSON validation commands listed above

### Formatting check fails in CI
**Solution:** Non-blocking in CI, but run `ruff format custom_components/pettracer/` to auto-fix

## Best Practices for This Repository

1. **ALWAYS run tests before committing** - Takes only 2 seconds
2. **Never break JSON files** - Validate after every edit to manifest.json
3. **Maintain ≥90% coverage** - CI will fail below this threshold
4. **Don't change version in manifest.json** — the release PR bumps it
5. **Follow Home Assistant patterns** - Use DataUpdateCoordinator, proper device classes
6. **Mock external dependencies** - Never call real PetTracer API in tests
7. **Keep changes minimal** - This is a small, focused integration
8. **Update tests with code** - Don't break existing tests

## Documentation Files

- **README.md** - User-facing documentation, installation, usage examples
- **CLAUDE.md** - Architecture, CI behaviour and conventions
- **.github/workflows/README.md** - CI/CD documentation
- **tests/README.md** - Test suite documentation and coverage goals

## Quick Reference

**Test command:** `pytest --cov=custom_components.pettracer --cov-report=term -v`
**Lint command:** `ruff check custom_components/pettracer/`
**Format command:** `ruff format custom_components/pettracer/`
**Validate JSON:** `python -c "import json; json.load(open('custom_components/pettracer/manifest.json'))"`

**Dependencies to install:** `pip install -r requirements-test.txt $(jq -r '.requirements[]' custom_components/pettracer/manifest.json)`

**CI passes when:**
- All tests pass
- Coverage ≥90%
- All JSON files are valid
- (Linting failures are non-blocking)

## Final Notes

This repository follows Home Assistant custom component standards and is HACS-compatible. Changes should maintain compatibility with Home Assistant 2024.11+ and follow the existing patterns for coordinators, entities, and config flows. Keep coverage at or above the 90% CI threshold.

**Trust these instructions.** Only search for additional information if something is unclear, incorrect, or if you're adding new functionality not covered here.
