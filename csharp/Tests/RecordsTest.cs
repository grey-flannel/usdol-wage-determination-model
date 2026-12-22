using System.Text.Json;
using System.Text.Json.Nodes;
using GreyFlannel.UsdolWageDeterminationModel;
using Xunit;

public class RecordsTest
{
    // RECORDS names another file, for checking a whole published file
    private static readonly string RecordsPath =
        Environment.GetEnvironmentVariable("RECORDS") ?? Path.Combine(AppContext.BaseDirectory, "records.jsonl");

    [Fact]
    public void RecordsRoundTrip()
    {
        var count = 0;
        foreach (var line in File.ReadLines(RecordsPath))
        {
            count++;
            var record = JsonSerializer.Deserialize<WageDetermination>(line)!;
            var expected = JsonNode.Parse(line)!;
            // Published records leave out the default unit
            if (expected["wage"] is JsonObject wage && wage["unit"] is null)
            {
                wage["unit"] = "hour";
            }
            var written = JsonSerializer.Serialize(record);
            Assert.True(JsonNode.DeepEquals(expected, JsonNode.Parse(written)), $"record {count}:\n{line}\n{written}");
        }
        Assert.NotEqual(0, count);
    }

    [Fact]
    public void DefaultsAreSetAndUnknownFieldsIgnored()
    {
        var wage = JsonSerializer.Deserialize<Wage>("""{"rate": "43.090", "fringe": {}, "added_later": 1}""")!;
        Assert.Equal(43.09m, wage.Rate);
        Assert.Equal("USD", wage.Currency);
        Assert.Equal(WageUnit.Hour, wage.Unit);
        Assert.Contains("\"43.090\"", JsonSerializer.Serialize(wage));
        var dates = JsonSerializer.Deserialize<DateRange>("""{"start_date": "2026-05-18"}""")!;
        Assert.Equal(new DateOnly(9999, 12, 31), dates.EndDate);
    }

    [Fact]
    public void VerificationLevelsAreOrdered() => Assert.True(Verification.HandChecked > Verification.SampleAudited);

    [Theory]
    [InlineData("""{"start_date": "05/18/2026"}""")]
    [InlineData("""{"end_date": "2026-05-18"}""")]
    public void InvalidDatesAreAnError(string json) =>
        Assert.Throws<JsonException>(() => JsonSerializer.Deserialize<DateRange>(json));

    [Fact]
    public void UnknownHolidayIsAnError() =>
        Assert.Throws<JsonException>(() => JsonSerializer.Deserialize<Fringe>("""{"holidays": ["Arbor Day"]}"""));
}
