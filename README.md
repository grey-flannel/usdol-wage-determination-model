# USDOL Wage Determination Model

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

`schema/wage-determination.json` is the JSON Schema of `WageDetermination`, written by `bin/write_json_schema.py`. `typescript/wage-determination.d.ts` holds TypeScript types generated from that schema with [json-schema-to-typescript](https://github.com/bcherny/json-schema-to-typescript). The types describe records as published (serialized), which is narrower than what the Python model accepts: decimal fields are strings (`"46.50"`), coordinates are numbers and a zone `center` is a `Coordinate` object. `generate.mjs` does the narrowing and the schema file stays as the model writes it. The package in `typescript/` is private and not published; its version matches the model's.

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

Pushing a version tag runs `.github/workflows/publish.yml`, which runs the checks and publishes to PyPI using trusted publishing. `bin/publish.bash` publishes manually from a local keyring token.


## References

* [Wage Determination Search on SAM.gov](https://sam.gov/search/?index=dbra)
* [Davis-Bacon and Related Acts (DBRA)](https://www.dol.gov/agencies/whd/government-contracts/construction)
* [Instructions For Completing Davis-Bacon and Related Acts Weekly Certified Payroll Form, WH-347](https://www.dol.gov/agencies/whd/forms/wh347)
* [Davis-Bacon FAQ](https://www.dol.gov/agencies/whd/government-contracts/construction/faq)
