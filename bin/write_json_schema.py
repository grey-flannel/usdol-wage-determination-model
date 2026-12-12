"""Write schema/wage-determination.json from the model."""
import json
import math
from pathlib import Path

from usdol_wage_determination_model import WageDetermination

SCHEMA_PATH = Path(__file__).resolve().parent.parent / 'schema' / 'wage-determination.json'


def drop_non_finite(value):
    """Replace infinite and NaN floats with None, since JSON has no such numbers (orjson writes null for them)."""
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, dict):
        return {key: drop_non_finite(item) for key, item in value.items()}
    if isinstance(value, list):
        return [drop_non_finite(item) for item in value]
    return value


def get_json_schema() -> str:
    """Return the JSON Schema of WageDetermination as the text of the schema file."""
    json_schema = {
        '$schema': 'https://json-schema.org/draft/2020-12/schema',
        '$id': 'https://greyflannelconsulting.com/schemas/wage-determination.json',
    }
    json_schema.update(drop_non_finite(WageDetermination.model_json_schema()))
    return json.dumps(json_schema, indent=2, ensure_ascii=False)


if __name__ == '__main__':
    SCHEMA_PATH.write_text(get_json_schema(), encoding='utf-8')
