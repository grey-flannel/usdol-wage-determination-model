import importlib.util
import json
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_script():
    spec = importlib.util.spec_from_file_location('write_json_schema', ROOT / 'bin' / 'write_json_schema.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_committed_schema_is_current():
    committed = (ROOT / 'schema' / 'wage-determination.json').read_text(encoding='utf-8')
    assert committed == load_script().get_json_schema(), 'run: uv run bin/write_json_schema.py'


def test_schema_has_no_non_finite_numbers():
    assert 'Infinity' not in load_script().get_json_schema()


def test_typescript_package_version_matches_model():
    package = json.loads((ROOT / 'typescript' / 'package.json').read_text(encoding='utf-8'))
    pyproject = tomllib.loads((ROOT / 'pyproject.toml').read_text(encoding='utf-8'))
    assert package['version'] == pyproject['project']['version'], 'bump typescript/package.json with the model'
