test_date_range = {
    'start_date': '2025-01-01',
    'end_date': '2025-01-31',
}

test_zone = {
    'center': {
        'latitude': 32.7157,
        'longitude': 117.1611,
    },
    'radius_min': 0.0,
    'radius_max': 10.0,
}

test_location = {
    'state': 'CA',
    'county': 'San Diego',
    'county_fips': '06073',
    'area': 'within 25 miles of San Diego',
    'zone': test_zone,
}

test_job = {
    'classification': 'Welder',
    'subclassification': 'Plumber',
}

# MI20260101.2 TEAM0247-001: $456.70 per week, plus $67.10 per day, on top of 0.70 per hour
test_periodic = [
    {'amount': '456.70', 'period': 'week'},
    {'amount': '67.10', 'period': 'day'},
]

# WV20260043 ELEV0010-003: 6% for 6 months to 5 years of service, 8% for 5 years or more
test_vacation = [
    {'service_months_min': 6, 'service_months_max': 60, 'percentage': '0.06'},
    {'service_months_min': 60, 'percentage': '0.08'},
]

test_wage = {
    'currency': 'USD',
    'rate': '123.45',
    'unit': 'day',
    'fringe': {
        'fixed': '12.34',
        'percentage': '0.5925',
        'periodic': test_periodic,
        'holidays': [
            'New Year\'s Day',
            'Martin Luther King Jr. Day',
            'Memorial Day',
            'Independence Day',
            'Labor Day',
            'Veterans Day',
            'Thanksgiving Day',
            'Day After Thanksgiving',
            'Christmas Day',
        ],
    },
}

# The Executive Order 13658 minimum stated in 2026 documents
test_minimum_wage = {
    'order': 'Executive Order 13658',
    'rate': '13.65',
    'effective': {'start_date': '2026-05-11', 'end_date': '2026-12-31'},
}

test_provenance = {
    'source_sha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
    'source_url': 'https://sam.gov/api/prod/wdol/v1/wd/CA20250001/0',
    'source_lines': [412, 431],
    'parser_version': '1.2.3',
}

test_wage_determination = {
    'id': 'CA00000001.0-1',
    'decision_number': 'CA00000001',
    'modification_number': 0,
    'publication_date': '2025-01-01',
    'effective': test_date_range,
    'active': True,
    'location': test_location,
    'construction_type': 'building',
    'restrictions': 'Navajo Indian Reservation Only',
    'rate_identifier': 'SUCA2025-100',
    'survey_date': '2024-01-01',
    'job': test_job,
    'wage': test_wage,
    'minimum_wages': [test_minimum_wage],
    'notes': 'Extra context goes here',
    'verification': 'sample_audited',
    'provenance': test_provenance,
}

bad_decision_numbers = (
    '0CA000001',
    '0CA0000001',
    '0CA00000001',
    'CA0000001',
    'CA000000001',
    'C00000001',
    'C000000001',
    'C0000000001',
    'CAA000001',
    'CAA0000001',
    'CAA00000001',
    0,
    10000000,
    None,
)

bad_modification_numbers = (-1, 1.1, None)

test_wage_determination_tuple = (
    'CA00000001.0-1',
    'CA00000001',
    '0',
    '2025-01-01',
    '2025-01-01',
    '2025-01-31',
    'True',
    'Navajo Indian Reservation Only',
    'building',
    'CA',
    'San Diego',
    '06073',
    'within 25 miles of San Diego',
    '32.7157',
    '117.1611',
    '0.0',
    '10.0',
    'SUCA2025-100',
    '2024-01-01',
    'Welder',
    'Plumber',
    'USD',
    'day',
    '123.45',
    '12.34',
    '0.5925',
    '67.10',
    '456.70',
    '',
    '''['Christmas Day', 'Day After Thanksgiving', 'Independence Day', '''
    ''''Labor Day', 'Martin Luther King Jr. Day', 'Memorial Day', '''
    '''"New Year's Day", 'Thanksgiving Day', 'Veterans Day']''',
    '',
    '[{"order":"Executive Order 13658","rate":"13.65",'
    '"effective":{"start_date":"2026-05-11","end_date":"2026-12-31"}}]',
    'Extra context goes here',
    'sample_audited',
    'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
    'https://sam.gov/api/prod/wdol/v1/wd/CA20250001/0',
    '412',
    '431',
    '1.2.3',
)

# Column names of test_wage_determination_tuple, in order
test_wage_determination_tuple_columns = (
    'id',
    'decision_number',
    'modification_number',
    'publication_date',
    'effective.start_date',
    'effective.end_date',
    'active',
    'restrictions',
    'construction_type',
    'location.state',
    'location.county',
    'location.county_fips',
    'location.area',
    'location.zone.center.latitude',
    'location.zone.center.longitude',
    'location.zone.radius_min',
    'location.zone.radius_max',
    'rate_identifier',
    'survey_date',
    'job.classification',
    'job.subclassification',
    'wage.currency',
    'wage.unit',
    'wage.rate',
    'wage.fringe.fixed',
    'wage.fringe.percentage',
    'wage.fringe.periodic.day',
    'wage.fringe.periodic.week',
    'wage.fringe.periodic.month',
    'wage.fringe.holidays',
    'wage.fringe.vacation',
    'minimum_wages',
    'notes',
    'verification',
    'provenance.source_sha256',
    'provenance.source_url',
    'provenance.source_lines.first',
    'provenance.source_lines.last',
    'provenance.parser_version',
)

# A record exactly as version 0.6.0 serialized it, from the data repo; new versions must read it and write it unchanged
legacy_wage_determination_json = (
    '{"decision_number":"AL20260001","modification_number":1,"publication_date":"2026-05-18",'
    '"effective":{"start_date":"2026-05-18","end_date":"9999-12-31"},"active":true,"construction_type":"heavy",'
    '"location":{"state":"AL","county":"Autauga"},"rate_identifier":"SUAL1998-001","survey_date":"1998-03-26",'
    '"job":{"classification":"SELF-PROPELLED HOPPER DREDGE DRAG TENDERS"},'
    '"wage":{"currency":"USD","rate":"20.36","fringe":{"fixed":"7.24","percentage":"0.123",'
    '"holidays":["New Year\'s Day","Labor Day","Christmas Day"]}},"notes":"a footnote"}'
)
