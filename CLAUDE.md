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

Releasing: `uv version --bump patch`, set the same version in `typescript/package.json` (`tests/test_json_schema.py` checks they match), commit, create a signed tag named for the bare version (e.g. `0.4.2`), and `git push --follow-tags`. The tag triggers `.github/workflows/publish.yml`. Its `test` job reruns the checks (minus `safety scan`, which needs an interactive login), regenerates the schema and types and fails on a stale file, and verifies the tag equals both versions. Then two independent jobs run, so one registry failing does not stop the other: `publish-pypi` (trusted publishing, GitHub environment `pypi`) and `publish-npm` (npm trusted publishing over OIDC, GitHub environment `npm`, no token or secret anywhere). A tag whose version npm already has fails only `publish-npm`. `bin/publish.bash` is the manual PyPI fallback using a keyring-stored token. The owner's one-time npm setup is in README.md.

## Architecture

`WageDetermination` (`wage_determination.py`) is the root model; everything else in `src/usdol_wage_determination_model/` is a component it composes: `DateRange` (effective dates), `Location` (state, county, optional county FIPS code, free-text area, and `Zone` of a center coordinate and min/max radius), `Job`, `Wage` with its nested `Fringe`, `PeriodicAmount` and `VacationTier`, `MinimumWage`, `Provenance`, and the `ConstructionType`, `Holiday`, `Period` and `Verification` string enums. All public names are re-exported from `__init__.py`; add new models there too.

Things that span files:

- Cross-field rules live in `@model_validator(mode='after')` methods on the model that owns the fields (e.g. `DateRange` end after start, `Zone` max radius above min, `Fringe` needs fixed, percentage or periodic and its vacation tiers in service order without overlap, `VacationTier` exactly one kind of benefit, `Location` county FIPS code starts with the state's FIPS code from `STATE_FIPS_CODES`, `WageDetermination` effective start not before publication and survey date not after publication).
- Single-field rules: `Location.state` must be a `pycountry` US subdivision code (states, DC, territories); `rate_identifier` must match `AAAA9999-999`, `SA`/`SU` plus state and year with no sequence (`SUWY2004`), `UAVG-XX-9999`, `SUUAVG-XX-9999`, or be empty. Sources that drop the hyphens from the union average forms are normalized to the hyphenated form by the data repo. These rules were checked against every record in the sibling `usdol-wage-determination-data` repo; rerun that check before tightening any input rule.
- Every field added since 0.6.0 is optional, and a record written by 0.6.0 must read and write back byte for byte (`test_legacy_record_serializes_unchanged`). `Wage.unit` defaults to `hour` and is left out of output by `exclude_if` when it is `hour`, and `Fringe.vacation` when it is `None`, so existing records gain no key, even in a dump of `Wage` alone without `exclude_none`. Keep new fields optional and defaulting to `None` unless the data repo's golden files are regenerated with the change.
- `Period` is shared: `Wage.unit` accepts only `hour` or `day`, and `PeriodicAmount.period` only `day`, `week` or `month` (hourly amounts belong in `Fringe.fixed`). Both use `Literal` of enum members, so the JSON Schema lists only the allowed values.
- `Fringe.vacation` holds only what depends on length of service; an unconditional vacation contribution stays in `Fringe.percentage`, and conditions on hours or days worked stay in `notes`. Service is in whole months, minimum inclusive and maximum exclusive, so "over 5 years" and "5 years or more" both start at 60. The benefit forms (percentage, dollars per hour, weeks with days) are the ones the published notes use.
- `Verification` overrides the ordering operators so levels compare by declaration order. Comparing with a string that is not a level raises `TypeError` instead of falling back to alphabetical `str` comparison.
- Every field carries a `Field(description=...)` and every class a docstring; both flow into the JSON schema that the data repo publishes.
- `WageDetermination.model_dump_json` defaults `exclude_none=True`.
- `Fringe.holidays` is a set, but a JSON-mode `field_serializer` writes it in `Holiday` declaration (calendar) order so output is stable across hash seeds. `model_dump_tuple` separately sorts holidays alphabetically; changing either changes downstream output.
- `WageDetermination.model_dump_tuple` flattens a record into a tuple of strings (for CSV/tabular export). Its columns and their order live in one table, `_TUPLE_GETTERS` in `wage_determination.py`, exported by name as `TUPLE_COLUMNS`, which the data repo imports for its CSV and Parquet headers. The order follows the record (identity, dates, location, rate identifier, job, pay, notes, verification, provenance); put a new column where it belongs rather than at the end, since the order is not yet a compatibility promise. Lists flatten to fixed columns where the values are a closed set (`periodic` becomes one total per period) and to a JSON array column otherwise (`minimum_wages`, `wage.fringe.vacation`). Adding a column means updating the table and `test_wage_determination_tuple` and `test_wage_determination_tuple_columns` in `tests/data.py` together.
- Dated `Holiday` values match the names used by the Python `holidays` package, which `tests/test_holiday.py` checks (it is a dev dependency). The paid days with no date (floating holiday, personal day, employee's birthday) come after the dated ones.
- Optional fields are declared as `field: Type = None` rather than `Optional[...]`.
- `schema/wage-determination.json` is written by `bin/write_json_schema.py` (standard library `json`, so the package gains no dependency) from `WageDetermination.model_json_schema()` with a `$schema` and `$id` wrapper; the output is byte for byte what the data repo's `write-json-schema.py` (orjson) wrote. JSON has no infinity, so `Zone.radius_max`'s infinite default is written as `null`, as orjson does.
- `typescript/` is the npm package `usdol-wage-determination-model` (types only, `files` lists the `.d.ts`; `prepack` copies `../LICENSE.md` in, and the copy is gitignored; plain node and npm, dev dependencies only, lockfile committed) whose version must equal the model's (`tests/test_json_schema.py` checks it). `npm run generate` runs `typescript/generate.mjs`, which adjusts the schema in memory for json-schema-to-typescript (`prefixItems` to item lists, field titles dropped so fields get inline types, no description beside a `$ref`, date format added to the description, and the narrowing below) and writes `typescript/wage-determination.d.ts`. `npm test` runs `tsc --noEmit` over `typescript/test/records.ts`. When a release changes the model, regenerate the schema and the types and commit both; `tests/test_json_schema.py` and the `typescript` job in `.github/workflows/test.yml` fail on a stale file. The types describe published records, which are serialized, so `generate.mjs` narrows by shape in memory and leaves the schema file alone: a property that is an `anyOf` of a number and a pattern string (the seven decimal fields) becomes `string`, a bounded number beside a pattern string (`Coordinate` latitude and longitude, which serialize as numbers) becomes `number`, and `Zone.center` becomes its `Coordinate` reference. Each rule checks its match count against `EXPECTED` and the script throws when a model change makes one match something else, so update `EXPECTED` and the rules together with the model.

## Tests

Tests are organized one file per model. Shared valid fixtures and lists of known-bad inputs live in `tests/data.py`; tests `deepcopy` a fixture, mutate one field, and assert on the `ValidationError` using `check_error` from `tests/common.py`, which checks the error count and the message prefix. Pytest runs with `--import-mode=importlib`.

## Lint configuration

Line length is 120 for both ruff and flake8. Ruff selects `D` (pep257 convention), `E`, `F`, `N`, and `S` (bandit rules), with `D` and `S101` ignored under `tests/`.

## To-dos and known gaps

Record to-dos, modeling gaps and anything else that isn't being fixed right away as [GitHub issues](https://github.com/grey-flannel/usdol-wage-determination-model/issues), not in notes files or code comments. Check the open issues before starting related work, and comment on or close the ones a change resolves. Parsing and data gaps go in the data repo's issues.
