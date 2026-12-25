# USDOL Wage Determination Model

[![License](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![PyPI](https://img.shields.io/pypi/v/usdol-wage-determination-model?color=blue)](https://pypi.org/project/usdol-wage-determination-model/)
[![npm](https://img.shields.io/npm/v/usdol-wage-determination-model?color=blue)](https://www.npmjs.com/package/usdol-wage-determination-model)

Pydantic models for USDOL Davis-Bacon prevailing wage determination records, as published on [SAM.gov](https://sam.gov/search/?index=dbra), with a JSON Schema and TypeScript, C#, Java and Go types generated from them.

## Installation

Python 3.11 or later:

```bash
uv add usdol-wage-determination-model
```

TypeScript types only, no runtime code:

```bash
npm install --save-dev usdol-wage-determination-model
```

C#, Java and Go types, each with its own README:

- [C#](csharp/README.md): `dotnet add package GreyFlannel.UsdolWageDeterminationModel`
- [Go](go/README.md): `go get github.com/grey-flannel/usdol-wage-determination-model/go`
- [Java](java/README.md): `com.greyflannelconsulting:usdol-wage-determination-model` on Maven Central

## Usage

```python
from usdol_wage_determination_model import WageDetermination

record = WageDetermination.model_validate({
    'decision_number': 'CA20250001',
    'modification_number': 3,
    'publication_date': '2025-03-07',
    'effective': {'start_date': '2025-03-07'},
    'active': True,
    'construction_type': 'building',
    'location': {'state': 'CA', 'county': 'San Diego', 'county_fips': '06073'},
    'rate_identifier': 'ELEC0569-001',
    'survey_date': '2024-06-01',
    'job': {'classification': 'Electrician'},
    'wage': {'rate': '58.10', 'fringe': {'fixed': '31.42', 'holidays': ['Labor Day', 'Christmas Day']}},
})
record.model_dump_json()
record.model_dump_tuple()
```

```ts
import type { WageDetermination } from 'usdol-wage-determination-model';
```

Invalid input raises a Pydantic `ValidationError`. All models and enums are importable from the package root.

## Record shape

`WageDetermination` is one job's wage in one county under one construction type, for one modification of a decision. Every field has a description in the JSON Schema (`WageDetermination.model_json_schema()`). Optional fields are left out of `model_dump_json` output when they are unset.

Required:

- `decision_number`: state, year and sequence (`CA20250001`), and `modification_number`, with `0` the original.
- `publication_date`, and `effective` dates with a `start_date` not before publication and an optional `end_date`. An open-ended range is written with `9999-12-31`.
- `active`: whether this modification is the current one on SAM.gov.
- `construction_type`: `building`, `highway`, `heavy` or `residential`.
- `location`: `state` (a USPS code for a state, DC or territory), `county`, an optional five-digit `county_fips` that must belong to `state`, an optional free-text `area` for part of a county ("north of the 63rd parallel"), and an optional distance `zone` of a `center` coordinate and a `radius_min` and `radius_max` in miles.
- `rate_identifier`: union crafts (`LABO0324-012`), surveys (`SUCA2025-100`, `SUWY2004`), state-adopted rates (`SANV2025-001`), union averages (`UAVG-NY-0001`), surveys from a union average (`SUUAVG-AZ-0006`), or empty when the source lists none. Sources that drop the hyphens from the last two forms must restore them.
- `survey_date`: the CBA effective date or survey completion date behind the rate, not after publication.
- `job`: `classification` and an optional `subclassification`, as the document lists them.

Optional:

- `wage`: `rate` per `unit` (`hour`, the default and left out of output, or `day`), a `currency` (default `USD`), and a `fringe` of a `fixed` hourly amount, a `percentage` of the rate as a fraction to four places (`0.5925`), `periodic` amounts paid per `day`, `week` or `month`, paid `holidays`, and `vacation` tiers by length of service. A fringe needs at least one of `fixed`, `percentage` or `periodic`. Holidays are the `Holiday` enum values and are written in calendar order.
  - Each `vacation` tier has a `service_months_min` (inclusive), an optional `service_months_max` (exclusive), and one kind of benefit: a `percentage` of the rate, a `fixed` hourly amount, or `weeks` and/or `days` off per year. Tiers are in order of service and don't overlap. At most one applies to an employee, in addition to the other fringe amounts, so `percentage` on the fringe itself is only for a credit everyone gets.
- `minimum_wages`: the minimums the document states, each an `order` such as `Executive Order 13658`, an hourly `rate` and `effective` dates. The published `rate` is kept as listed even when it is lower.
- `restrictions`: free text limiting the whole decision ("Navajo Indian Reservation Only").
- `notes`: footnotes, conditional premiums and any other source text the structured fields do not hold.
- `verification`: `parsed`, `validated`, `sample_audited`, `reviewed` (every rate block of the record's document read against the source by one reader and confirmed by an independent second, either of which may be a model) or `hand_checked` (checked by a person). `Verification` values compare by that order, not alphabetically.
- `provenance`: `source_sha256` of the source document, plus an optional `source_url`, `source_lines` (the first and last line of the document the record was read from, counted from 1) and `parser_version`.
- `id`: a non-empty record identifier whose scheme the publisher sets.

`model_dump_tuple` flattens a record into a tuple of strings for CSV, and `TUPLE_COLUMNS` names its columns in order: identity and dates first, then location, rate identifier, job, pay, notes, and last verification and provenance. Each period of `periodic` gets its own column holding the total for that period, and `minimum_wages` and `wage.fringe.vacation` are each one column holding a JSON array.

## JSON Schema and TypeScript types

`schema/wage-determination.json` is the JSON Schema of `WageDetermination`, written by `bin/write_json_schema.py`. `typescript/wage-determination.d.ts` holds TypeScript types generated from that schema with [json-schema-to-typescript](https://github.com/bcherny/json-schema-to-typescript). The types describe records as published (serialized), which is narrower than what the Python model accepts: decimal fields are strings (`"46.50"`), coordinates are numbers and a zone `center` is a `Coordinate` object. `generate.mjs` does the narrowing and the schema file stays as the model writes it. The package in `typescript/` is published to npm with the same version as the Python package.

```bash
uv run bin/write_json_schema.py
cd typescript && npm ci && npm run generate
npm test                                # compiles test/records.ts, which assigns real records to the types, with tsc --noEmit
```

Both files are committed, and `.github/workflows/test.yml` and `tests/test_json_schema.py` fail when they are stale. Regenerate them after any change to a model's fields, descriptions or constraints.

## C#, Java and Go types

`bin/write_bindings.py` writes the types in `csharp/`, `java/` and `go/` from the JSON Schema, using only the standard library. Like the TypeScript types, they describe records as published. Unlike them, `currency` is a plain string. All three write `"unit": "hour"`, which published records leave out.

```bash
uv run bin/write_bindings.py
dotnet test csharp/Tests                # each reads and rewrites tests/records.jsonl and compares the JSON
(cd java && mvn test)
(cd go && go test ./...)
```

Set `RECORDS` to the absolute path of an uncompressed `.jsonl` file to run the same check on a whole published file. The generated files are committed, and `tests/test_bindings.py` fails when they are stale.

## Development

```bash
bin/test.bash                           # safety scan, ruff, flake8, bandit and pytest with coverage
```

`safety scan` needs an interactive login, so CI runs the other checks without it.

To release, bump the version, set the same version in `typescript/package.json`, `java/pom.xml` and `java/README.md`, and push a signed tag named for the bare version:

```bash
uv version --bump patch
git commit -am "Bump patch version."
git tag -s "$(uv version --short)" -m "One-line summary of the release."
git push --follow-tags
```

The tag runs `.github/workflows/publish.yml`, which reruns the Python and TypeScript checks, verifies the tag equals both versions, and then publishes to PyPI, npm, NuGet and Maven Central and tags the Go module (`go/v1.2.0` for `1.2.0`) in five independent jobs. PyPI, npm and NuGet use trusted publishing (OIDC, no stored credentials). Maven Central has none, so its job uses secrets stored in the GitHub environment `maven`. The NuGet, Maven and Go jobs run their own tests first, and NuGet takes its version from the tag. `bin/publish.bash` publishes to PyPI manually from a local keyring token.

## Publishing setup

The one-time setup behind the publish jobs, for re-creating it.

PyPI: the project's trusted publisher is this repository, the workflow `publish.yml` and the GitHub environment `pypi`.

npm, as the package owner:

1. In the repository settings on GitHub, create an environment named `npm` (add required reviewers if releases should wait for approval).
1. npm cannot attach a trusted publisher to a package that does not exist yet, so a new package's first version is published by hand. Use npm 11.5.1 or later with an account that has two-factor authentication on, run `npm login`, then `cd typescript && npm ci && npm test && npm publish --access public`. The login is interactive and no token is stored. CI cannot then publish that same version.
1. On npmjs.com open the package, then Settings, then Trusted Publisher, choose GitHub Actions and enter organization `grey-flannel`, repository `usdol-wage-determination-model`, workflow filename `publish.yml` and environment `npm`. Allow `npm publish`. Or run `npm trust github usdol-wage-determination-model --repository grey-flannel/usdol-wage-determination-model --file publish.yml --environment npm --allow-publish` (npm 11.15.0 or later). npm does not check the configuration when it is saved, and an unused one expires after 2 days, so errors show up at the next publish.
1. Optional: in the package's Settings, Publishing access, choose "Require two-factor authentication and disallow tokens". Trusted publishers are not affected.

From then on a version tag publishes to npm with provenance. The workflow needs Node 22.14 or later and npm 11.5.1 or later; it uses Node 24.

NuGet, as the package owner:

1. In the repository settings on GitHub, create an environment named `nuget` with a variable (not a secret) `NUGET_USER` holding the nuget.org profile name.
1. On nuget.org, under the account menu, Trusted Publishing, add a policy for GitHub Actions with repository owner `grey-flannel`, repository `usdol-wage-determination-model`, workflow file `publish.yml` and environment `nuget`. Let it publish new packages as well as new versions, so that it can create the package.

Maven Central, as the owner of the `com.greyflannelconsulting` namespace on central.sonatype.com:

1. In the repository settings on GitHub, create an environment named `maven` and limit its deployments to tags matching `*.*.*`, so that no branch can read its secrets.
1. Create a signing key used for nothing else, and send its public half to a key server Central checks. Central only accepts signatures from a primary key, so it must have no signing subkey.

   ```bash
   gpg --quick-generate-key "Grey Flannel Consulting <contact@greyflannelconsulting.com>" rsa4096 sign 2y
   gpg --keyserver keyserver.ubuntu.com --send-keys <fingerprint>
   ```

1. Generate a user token on central.sonatype.com, and store it and the key as secrets of the environment. The first three commands prompt for the value.

   ```bash
   gh secret set MAVEN_CENTRAL_USERNAME --env maven --repo grey-flannel/usdol-wage-determination-model
   gh secret set MAVEN_CENTRAL_PASSWORD --env maven --repo grey-flannel/usdol-wage-determination-model
   gh secret set MAVEN_GPG_PASSPHRASE --env maven --repo grey-flannel/usdol-wage-determination-model
   gpg --armor --export-secret-keys <fingerprint> | gh secret set MAVEN_GPG_KEY --env maven --repo grey-flannel/usdol-wage-determination-model
   ```

Replace the token and extend the key before they expire. A version on Maven Central can't be replaced or deleted.

## References

- [Wage Determination Search on SAM.gov](https://sam.gov/search/?index=dbra)
- [Davis-Bacon and Related Acts (DBRA)](https://www.dol.gov/agencies/whd/government-contracts/construction)
- [Instructions For Completing Davis-Bacon and Related Acts Weekly Certified Payroll Form, WH-347](https://www.dol.gov/agencies/whd/forms/wh347)
- [Davis-Bacon FAQ](https://www.dol.gov/agencies/whd/government-contracts/construction/faq)
- [Open issues and known gaps](https://github.com/grey-flannel/usdol-wage-determination-model/issues)
