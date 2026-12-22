# GreyFlannel.UsdolWageDeterminationModel

C# types for USDOL Davis-Bacon prevailing wage determination records, generated from the JSON Schema of the [Python model](https://pypi.org/project/usdol-wage-determination-model/) in [grey-flannel/usdol-wage-determination-model](https://github.com/grey-flannel/usdol-wage-determination-model).

```bash
dotnet add package GreyFlannel.UsdolWageDeterminationModel
```

```csharp
using System.Text.Json;
using GreyFlannel.UsdolWageDeterminationModel;

var record = JsonSerializer.Deserialize<WageDetermination>(line);
```

Requires .NET 10 and has no dependencies. The attributes on the types do all the mapping, so `JsonSerializer` needs no options. Decimal fields are `decimal`, dates are `DateOnly`, and optional fields are `null` when absent. A missing required field or an unknown enum value throws `JsonException`, and an unknown field is ignored. The types don't check the Python model's other rules. Versions match the Python package's.
