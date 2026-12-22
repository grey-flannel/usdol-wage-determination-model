# usdol-wage-determination-model

Java types for USDOL Davis-Bacon prevailing wage determination records, generated from the JSON Schema of the [Python model](https://pypi.org/project/usdol-wage-determination-model/) in [grey-flannel/usdol-wage-determination-model](https://github.com/grey-flannel/usdol-wage-determination-model).

This package isn't on Maven Central, which has no keyless publishing. Install it into the local Maven repository from a checkout, with JDK 17 or later:

```bash
cd java && mvn install
```

```xml
<dependency>
  <groupId>com.greyflannelconsulting</groupId>
  <artifactId>usdol-wage-determination-model</artifactId>
  <version>1.1.0</version>
</dependency>
```

```java
ObjectMapper mapper = new ObjectMapper().registerModule(new JavaTimeModule());
WageDetermination record = mapper.readValue(line, WageDetermination.class);
```

The types are records with [Jackson](https://github.com/FasterXML/jackson) annotations. Bring your own `jackson-databind` and `jackson-datatype-jsr310`, which reads the dates. Decimal fields are `BigDecimal`, dates are `LocalDate`, and optional fields are `null` when absent. A missing required field or an unknown enum value throws, and an unknown field is ignored. The types don't check the Python model's other rules.
