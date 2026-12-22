import importlib.util
import tomllib
import xml.etree.ElementTree as ElementTree  # nosec B405
from pathlib import Path

import pytest

from usdol_wage_determination_model import WageDetermination

ROOT = Path(__file__).resolve().parent.parent


def load_script():
    spec = importlib.util.spec_from_file_location('write_bindings', ROOT / 'bin' / 'write_bindings.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SCRIPT = load_script()


def test_committed_bindings_are_current():
    bindings = SCRIPT.get_bindings()
    for path, text in bindings.items():
        assert (ROOT / path).read_text(encoding='utf-8') == text, f'{path}: run: uv run bin/write_bindings.py'
    java_files = {path.relative_to(ROOT) for path in (ROOT / SCRIPT.JAVA_DIR).glob('*.java')}
    assert java_files == {path for path in bindings if path.suffix == '.java'}


@pytest.mark.parametrize('node', [
    {'title': 'New', 'type': 'object'},
    {'title': 'New', 'anyOf': [{'type': 'integer'}, {'type': 'boolean'}]},
    {'title': 'New', 'type': 'array', 'prefixItems': [{'type': 'integer'}, {'type': 'string'}]},
])
def test_unknown_schema_shape_is_an_error(node):
    with pytest.raises(ValueError, match='Model.new'):
        SCRIPT.read_field('Model', 'new', node, False, {'$defs': {}}, {})


def test_shared_records_are_as_the_model_writes_them():
    # The C#, Java and Go tests all read this file
    for line in (ROOT / 'tests' / 'records.jsonl').read_text(encoding='utf-8').splitlines():
        assert WageDetermination.model_validate_json(line).model_dump_json() == line


def test_java_version_matches_model():
    pom = ElementTree.parse(ROOT / 'java' / 'pom.xml').getroot()  # noqa: S314  # nosec B314
    pyproject = tomllib.loads((ROOT / 'pyproject.toml').read_text(encoding='utf-8'))
    version = pom.findtext('{http://maven.apache.org/POM/4.0.0}version')
    assert version == pyproject['project']['version'], 'bump java/pom.xml with the model'
    readme = (ROOT / 'java' / 'README.md').read_text(encoding='utf-8')
    assert f'<version>{version}</version>' in readme, 'bump java/README.md with the model'
