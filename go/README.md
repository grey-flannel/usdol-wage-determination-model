# wagedetermination

Go types for USDOL Davis-Bacon prevailing wage determination records, generated from the JSON Schema of the [Python model](https://pypi.org/project/usdol-wage-determination-model/) in [grey-flannel/usdol-wage-determination-model](https://github.com/grey-flannel/usdol-wage-determination-model).

```bash
go get github.com/grey-flannel/usdol-wage-determination-model/go
```

```go
import wagedetermination "github.com/grey-flannel/usdol-wage-determination-model/go"

var record wagedetermination.WageDetermination
err := json.Unmarshal(line, &record)
```

The module uses only the standard library. Decimal fields are strings such as `"46.50"`, since Go has no decimal type: parse them with `math/big` or a decimal package, not as floats. Dates are a `Date` that wraps `time.Time`. An absent optional field is an empty string, a nil slice or a nil pointer.

`encoding/json` doesn't report a missing required field or an unknown enum value, so check for those if the source isn't trusted. `Verification` values are strings, so `<` compares them alphabetically and not by level. Versions match the Python package's.
