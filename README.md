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
* `provenance`: `source_sha256` of the source document, plus an optional `source_url` and `parser_version`.
* `id`: an optional non-empty record identifier whose scheme the publisher sets.

`model_dump_tuple` flattens a record into a fixed-order tuple of strings for CSV. Columns added in 0.7.0 follow the original 22, so earlier columns keep their positions: `location.county_fips`, `location.area`, `wage.unit`, `wage.fringe.periodic.day`, `wage.fringe.periodic.week`, `wage.fringe.periodic.month` (each the total for that period), `minimum_wages` (a JSON array), `restrictions`, `verification`, `provenance.source_sha256`, `provenance.source_url`, `provenance.parser_version`, `id`.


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
