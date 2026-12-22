// Package wagedetermination has types for USDOL Davis-Bacon prevailing wage determination records as published.
package wagedetermination

import (
	"encoding/json"
	"time"
)

// Date is a calendar date, written in JSON as YYYY-MM-DD. The time is midnight UTC.
type Date struct {
	time.Time
}

// NewDate returns the date of a year, month and day.
func NewDate(year int, month time.Month, day int) Date {
	return Date{time.Date(year, month, day, 0, 0, 0, 0, time.UTC)}
}

// String returns the date as YYYY-MM-DD.
func (d Date) String() string {
	return d.Format(time.DateOnly)
}

// MarshalJSON writes the date as YYYY-MM-DD.
func (d Date) MarshalJSON() ([]byte, error) {
	return json.Marshal(d.String())
}

// UnmarshalJSON reads a YYYY-MM-DD date.
func (d *Date) UnmarshalJSON(data []byte) error {
	var text string
	if err := json.Unmarshal(data, &text); err != nil {
		return err
	}
	parsed, err := time.Parse(time.DateOnly, text)
	if err != nil {
		return err
	}
	d.Time = parsed
	return nil
}
