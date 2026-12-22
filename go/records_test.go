package wagedetermination

import (
	"bufio"
	"encoding/json"
	"os"
	"reflect"
	"testing"
)

// recordsPath returns the shared records, or the file named by RECORDS, for checking a whole published file.
func recordsPath() string {
	if path := os.Getenv("RECORDS"); path != "" {
		return path
	}
	return "../tests/records.jsonl"
}

func TestRecordsRoundTrip(t *testing.T) {
	file, err := os.Open(recordsPath())
	if err != nil {
		t.Fatal(err)
	}
	defer file.Close()
	scanner := bufio.NewScanner(file)
	scanner.Buffer(nil, 1<<24)
	count := 0
	for scanner.Scan() {
		count++
		var record WageDetermination
		if err := json.Unmarshal(scanner.Bytes(), &record); err != nil {
			t.Fatalf("record %d: %v", count, err)
		}
		written, err := json.Marshal(record)
		if err != nil {
			t.Fatalf("record %d: %v", count, err)
		}
		var expected, actual map[string]any
		if err := json.Unmarshal(scanner.Bytes(), &expected); err != nil {
			t.Fatal(err)
		}
		if err := json.Unmarshal(written, &actual); err != nil {
			t.Fatal(err)
		}
		// Published records leave out the default unit
		if wage, ok := expected["wage"].(map[string]any); ok && wage["unit"] == nil {
			wage["unit"] = "hour"
		}
		if !reflect.DeepEqual(expected, actual) {
			t.Fatalf("record %d changed:\n%s\n%s", count, scanner.Bytes(), written)
		}
	}
	if err := scanner.Err(); err != nil {
		t.Fatal(err)
	}
	if count == 0 {
		t.Fatal("no records")
	}
}

func TestDefaultsAndUnknownFields(t *testing.T) {
	var wage Wage
	if err := json.Unmarshal([]byte(`{"rate": "43.090", "fringe": {}, "added_later": 1}`), &wage); err != nil {
		t.Fatal(err)
	}
	if wage.Rate != "43.090" || wage.Currency != "USD" || wage.Unit != WageUnitHour {
		t.Errorf("unexpected wage: %+v", wage)
	}
	var dates DateRange
	if err := json.Unmarshal([]byte(`{"start_date": "2026-05-18"}`), &dates); err != nil {
		t.Fatal(err)
	}
	if dates.StartDate != NewDate(2026, 5, 18) || dates.EndDate != NewDate(9999, 12, 31) {
		t.Errorf("unexpected dates: %v", dates)
	}
}

func TestInvalidDateIsAnError(t *testing.T) {
	var dates DateRange
	if err := json.Unmarshal([]byte(`{"start_date": "05/18/2026"}`), &dates); err == nil {
		t.Error("expected an error")
	}
}
