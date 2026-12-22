// Type-level test: real records from the data repo's wage-determinations/0.7.0 must be assignable to
// WageDetermination, and malformed ones must not be. Run with `npm test` (tsc --noEmit).
import type { WageDetermination } from '../wage-determination';

// PA20240101.7, record 29
export const withHolidays: WageDetermination = {
  "decision_number": "PA20240101",
  "modification_number": 7,
  "publication_date": "2024-11-01",
  "effective": {
    "start_date": "2024-11-01",
    "end_date": "2024-12-06"
  },
  "active": false,
  "construction_type": "building",
  "location": {
    "state": "PA",
    "county": "Northampton",
    "county_fips": "42095"
  },
  "rate_identifier": "SHEE0019-015",
  "survey_date": "2024-06-01",
  "job": {
    "classification": "SHEET METAL WORKER (Includes HVAC Duct Installation)"
  },
  "wage": {
    "currency": "USD",
    "rate": "43.09",
    "fringe": {
      "fixed": "42.52",
      "holidays": [
        "Election Day"
      ]
    }
  },
  "minimum_wages": [
    {
      "order": "Executive Order 14026",
      "rate": "17.20",
      "effective": {
        "start_date": "2024-01-01",
        "end_date": "2024-12-31"
      }
    },
    {
      "order": "Executive Order 13658",
      "rate": "12.90",
      "effective": {
        "start_date": "2024-01-01",
        "end_date": "2024-12-31"
      }
    }
  ],
  "notes": "FOOTNOTE: Paid Holiday: Election Day"
};

// NY20260002.2, record 887
export const withArea: WageDetermination = {
  "decision_number": "NY20260002",
  "modification_number": 2,
  "publication_date": "2026-05-18",
  "effective": {
    "start_date": "2026-05-18",
    "end_date": "2026-12-03"
  },
  "active": false,
  "construction_type": "heavy",
  "location": {
    "state": "NY",
    "county": "Saratoga",
    "county_fips": "36091",
    "area": "REMAINDER OF COUNTY"
  },
  "rate_identifier": "PLUM0773-002",
  "survey_date": "2025-05-01",
  "job": {
    "classification": "PLUMBER/PIPEFITTER (SARATOGA (REMAINDER OF COUNTY); WASHINGTON COUNTY:)"
  },
  "wage": {
    "currency": "USD",
    "rate": "44.88",
    "fringe": {
      "fixed": "33.60"
    }
  },
  "minimum_wages": [
    {
      "order": "Executive Order 13658",
      "rate": "13.65",
      "effective": {
        "start_date": "2026-05-11",
        "end_date": "2026-12-31"
      }
    }
  ]
};

// @ts-expect-error construction_type is one of four strings
export const badConstructionType: WageDetermination['construction_type'] = 'commercial';

// @ts-expect-error holidays are Holiday names
export const badHoliday: NonNullable<NonNullable<WageDetermination['wage']>['fringe']['holidays']> = ['Arbor Day'];

// @ts-expect-error job is required
export const missingJob: WageDetermination = { ...withArea, job: undefined };

export const extraKey: WageDetermination = {
  ...withArea,
  // @ts-expect-error the schema allows no other properties
  surprise: true,
};

// @ts-expect-error published rates are decimal strings, never numbers
export const numericRate: NonNullable<WageDetermination['wage']>['rate'] = 43.09;

export const zoned: WageDetermination = {
  ...withArea,
  location: { state: 'CA', county: 'San Diego', zone: { center: { latitude: 32.7157, longitude: -117.1611 } } },
};

// @ts-expect-error a published zone center is a Coordinate object, not a string
export const stringCenter: NonNullable<NonNullable<WageDetermination['location']>['zone']>['center'] = '32.7,-117.1';

export const withVacation: WageDetermination = {
  ...withArea,
  wage: {
    currency: 'USD',
    rate: '58.88',
    fringe: {
      fixed: '38.435',
      vacation: [
        { service_months_min: 6, service_months_max: 60, percentage: '0.06' },
        { service_months_min: 60, percentage: '0.08' },
      ],
    },
  },
};

type VacationTiers = NonNullable<NonNullable<WageDetermination['wage']>['fringe']['vacation']>;

// @ts-expect-error a tier states where its service starts
export const missingService: VacationTiers = [{ weeks: 1 }];
