# USDOL Wage Determination Model

[![License](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![PyPI](https://img.shields.io/pypi/v/usdol-wage-determination-model?color=blue)](https://pypi.org/project/usdol-wage-determination-model/)
[![npm](https://img.shields.io/npm/v/usdol-wage-determination-model?color=blue)](https://www.npmjs.com/package/usdol-wage-determination-model)

Pydantic model for USDOL prevailing wage determination records

## Record shape

`WageDetermination` is one job's wage in one county under one construction type, for one modification of a decision. Every field has a description in the JSON Schema (`WageDetermination.model_json_schema()`). Optional fields are left out of `model_dump_json` output when they are unset.

* `location`: `state`, `county`, an optional five-digit `county_fips` that must belong to `state`, an optional free-text `area` for part of a county ("north of the 63rd parallel"), and an optional distance `zone`.
* `wage`: `rate` per `unit` (`hour`, the default and left out of output, or `day`), and a `fringe` of a `fixed` hourly amount, a `percentage` of the rate as a fraction to four places, `periodic` amounts paid per `day`, `week` or `month`, and paid `holidays`. A fringe needs at least one of `fixed`, `percentage` or `periodic`.
* `rate_identifier`: union crafts (`LABO0324-012`), surveys (`SUCA2025-100`, `SUWY2004`), state-adopted rates (`SANV2025-001`), union averages (`UAVG-NY-0001`) and surveys from a union average (`SUUAVG-AZ-0006`). Sources that drop the hyphens from the last two forms must restore them.
* `minimum_wages`: the minimums the document states, each an `order` such as `Executive Order 13658`, an hourly `rate` and `effective` dates. The published `rate` is kept as listed even when it is lower.
* `restrictions`: free text limiting the whole decision ("Navajo Indian Reservation Only").
* `notes`: footnotes, conditional premiums and any other source text the structured fields do not hold.
* `verification`: `parsed`, `validated`, `sample_audited` or `hand_checked`. `Verification` values compare by that order, not alphabetically.
* `provenance`: `source_sha256` of the source document, plus an optional `source_url`, `source_lines` (the first and last line of the document the record was read from, counted from 1) and `parser_version`.
* `id`: an optional non-empty record identifier whose scheme the publisher sets.

`model_dump_tuple` flattens a record into a tuple of strings for CSV, and `TUPLE_COLUMNS` names its columns in order: identity and dates first, then location, rate identifier, job, pay, notes, and last verification and provenance. Each period of `periodic` gets its own column holding the total for that period, and `minimum_wages` is one column holding a JSON array.

## JSON Schema and TypeScript types

`schema/wage-determination.json` is the JSON Schema of `WageDetermination`, written by `bin/write_json_schema.py`. `typescript/wage-determination.d.ts` holds TypeScript types generated from that schema with [json-schema-to-typescript](https://github.com/bcherny/json-schema-to-typescript). The types describe records as published (serialized), which is narrower than what the Python model accepts: decimal fields are strings (`"46.50"`), coordinates are numbers and a zone `center` is a `Coordinate` object. `generate.mjs` does the narrowing and the schema file stays as the model writes it. The package in `typescript/` is published to npm as [`usdol-wage-determination-model`](https://www.npmjs.com/package/usdol-wage-determination-model) with the same version as the Python package: `import type { WageDetermination } from 'usdol-wage-determination-model'`.

```bash
uv run bin/write_json_schema.py
cd typescript && npm ci && npm run generate
npm test                                # compiles test/records.ts, which assigns real records to the types, with tsc --noEmit
```

Both files are committed, and `.github/workflows/test.yml` and `tests/test_json_schema.py` fail when they are stale. Regenerate them after any change to a model's fields, descriptions or constraints.

## Scripts

```bash
uv run safety scan
uv run ruff check
uv run flake8 src tests
uv run bandit -r src
uv run bandit -r tests -s B101
uv run -m pytest -vv --cov=src --cov-report=term --cov-report=xml
uv version --bump patch
git add . && git commit -m "Bump patch version" && git tag -sm "New feature" $version
git push --follow-tags
```

Set the same version in `typescript/package.json` as in `pyproject.toml`. Pushing a version tag runs `.github/workflows/publish.yml`, which runs the checks for both languages, verifies the tag equals both versions, and then publishes to PyPI and to npm in two independent jobs, both using trusted publishing (OIDC, no stored credentials). `bin/publish.bash` publishes to PyPI manually from a local keyring token.

## Publishing setup

PyPI: the project's trusted publisher is this repository, the workflow `publish.yml` and the GitHub environment `pypi`.

npm, one time, as the package owner:

1. In the repository settings on GitHub, create an environment named `npm` (add required reviewers if releases should wait for approval).
2. npm cannot attach a trusted publisher to a package that does not exist yet, so the first version is published by hand. Use npm 11.5.1 or later with an account that has two-factor authentication on, run `npm login`, then `cd typescript && npm ci && npm test && npm publish --access public`. The login is interactive and no token is stored. Do this at the version in `typescript/package.json`; the CI publish of that same version would otherwise fail as already published. (0.7.0 is already tagged and on PyPI, so either publish 0.7.0 by hand now, or publish the next version by hand and tag it afterwards.)
3. On npmjs.com open the package, then Settings, then Trusted Publisher, choose GitHub Actions and enter organization `grey-flannel`, repository `usdol-wage-determination-model`, workflow filename `publish.yml` and environment `npm`. Allow `npm publish`. Or run `npm trust github usdol-wage-determination-model --repository grey-flannel/usdol-wage-determination-model --file publish.yml --environment npm --allow-publish` (npm 11.15.0 or later). npm does not check the configuration when it is saved, and an unused one expires after 2 days, so errors show up at the next publish.
4. Optional: in the package's Settings, Publishing access, choose "Require two-factor authentication and disallow tokens". Trusted publishers are not affected.

From then on a version tag publishes to npm with provenance, automatically. The workflow needs Node 22.14 or later and npm 11.5.1 or later; it uses Node 24.

## References

* [Wage Determination Search on SAM.gov](https://sam.gov/search/?index=dbra)
* [Davis-Bacon and Related Acts (DBRA)](https://www.dol.gov/agencies/whd/government-contracts/construction)
* [Instructions For Completing Davis-Bacon and Related Acts Weekly Certified Payroll Form, WH-347](https://www.dol.gov/agencies/whd/forms/wh347)
* [Davis-Bacon FAQ](https://www.dol.gov/agencies/whd/government-contracts/construction/faq)
