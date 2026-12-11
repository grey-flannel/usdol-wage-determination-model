# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

A small library, published to PyPI as `usdol-wage-determination-model`, that provides Pydantic v2 models for USDOL Davis-Bacon prevailing wage determination records (as found on SAM.gov). It has no runtime code beyond the models and their validators.

## Commands

```bash
bin/test.bash                      # full check: safety scan, ruff, flake8, bandit (src and tests), pytest with coverage
uv run ruff check
uv run flake8 src tests
uv run -m pytest -vv               # all tests
uv run -m pytest tests/test_wage.py::test_basic -vv   # single test
```

Releasing: `uv version --bump patch`, commit, create a signed tag named for the bare version (e.g. `0.4.2`), and `git push --follow-tags`. The tag triggers `.github/workflows/publish.yml`, which reruns the checks (minus `safety scan`, which needs an interactive login), verifies the tag matches `pyproject.toml`, and publishes to PyPI via trusted publishing (GitHub environment `pypi`). `bin/publish.bash` is the manual fallback using a keyring-stored token.

## Architecture

`WageDetermination` (`wage_determination.py`) is the root model; everything else in `src/usdol_wage_determination_model/` is a component it composes: `DateRange` (effective dates), `Location` (state, county, optional `Zone` of a center coordinate and min/max radius), `Job`, `Wage` with its nested `Fringe`, and the `ConstructionType` and `Holiday` string enums. All public names are re-exported from `__init__.py`; add new models there too.

Things that span files:

- Cross-field rules live in `@model_validator(mode='after')` methods on the model that owns the fields (e.g. `DateRange` end after start, `Zone` max radius above min, `Fringe` needs fixed or percentage, `WageDetermination` effective start not before publication and survey date not after publication).
- Single-field rules: `Location.state` must be a `pycountry` US subdivision code (states, DC, territories); `rate_identifier` must match `AAAA9999-999`, `UAVG-XX-9999`, or be empty. Both were checked against every record in the sibling `usdol-wage-determination-data` repo; rerun that check before tightening any input rule.
- Every field carries a `Field(description=...)` and every class a docstring; both flow into the JSON schema that the data repo publishes.
- `WageDetermination.model_dump_json` defaults `exclude_none=True`.
- `Fringe.holidays` is a set, but a JSON-mode `field_serializer` writes it in `Holiday` declaration (calendar) order so output is stable across hash seeds. `model_dump_tuple` separately sorts holidays alphabetically; changing either changes downstream output.
- `WageDetermination.model_dump_tuple` flattens a record into a fixed-order tuple of strings (for CSV/tabular export). Adding or reordering a field means updating this method and `test_wage_determination_tuple` in `tests/data.py` together.
- `Holiday` values deliberately match the names used by the Python `holidays` package.
- Optional fields are declared as `field: Type = None` rather than `Optional[...]`.

## Tests

Tests are organized one file per model. Shared valid fixtures and lists of known-bad inputs live in `tests/data.py`; tests `deepcopy` a fixture, mutate one field, and assert on the `ValidationError` using `check_error` from `tests/common.py`, which checks the error count and the message prefix. Pytest runs with `--import-mode=importlib`.

## Lint configuration

Line length is 120 for both ruff and flake8. Ruff selects `D` (pep257 convention), `E`, `F`, `N`, and `S` (bandit rules), with `D` and `S101` ignored under `tests/`.

## To-dos and known gaps

Record to-dos, modeling gaps and anything else that isn't being fixed right away as [GitHub issues](https://github.com/grey-flannel/usdol-wage-determination-model/issues), not in notes files or code comments. Check the open issues before starting related work, and comment on or close the ones a change resolves. Parsing and data gaps go in the data repo's issues.
