# USDOL Wage Determination Model

Pydantic model for USDOL prevailing wage determination records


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


## To-Do

Planned model changes are tracked in [GitHub issues](https://github.com/grey-flannel/usdol-wage-determination-model/issues).
