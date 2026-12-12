# usdol-wage-determination-model

TypeScript types for USDOL Davis-Bacon prevailing wage determination records, generated from the JSON Schema of the [Python model](https://pypi.org/project/usdol-wage-determination-model/) in [grey-flannel/usdol-wage-determination-model](https://github.com/grey-flannel/usdol-wage-determination-model).

```ts
import type { WageDetermination } from 'usdol-wage-determination-model';
```

The package holds types only and no runtime code. The types describe records as published, which is narrower than what the Python model accepts as input: decimal fields (`wage.rate`, `wage.fringe.fixed`, `wage.fringe.percentage`, periodic `amount` and `minimum_wages[].rate`) are strings such as `"46.50"`, and a zone `center` is a `{ latitude, longitude }` object. Every field has a description in the type definitions. Versions match the Python package's.
