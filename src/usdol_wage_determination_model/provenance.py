"""Provenance model."""

from typing import Annotated

from pydantic import BaseModel, Field, HttpUrl, PositiveInt, model_validator


class Provenance(BaseModel):
    """Where a record came from: the source document and the software that produced the record."""

    source_sha256: Annotated[str, Field(
        description='SHA-256 digest of the source document text, as 64 lowercase hex digits',
        pattern=r'^[0-9a-f]{64}$',
    )]
    source_url: Annotated[HttpUrl, Field(
        description='URL the source document was retrieved from, if it was retrieved from one',
    )] = None
    source_lines: Annotated[tuple[PositiveInt, PositiveInt], Field(
        description='First and last line of the source document, counted from 1, that the record was read from: '
                    'its rate block, with the block\'s footnotes',
    )] = None
    parser_version: Annotated[str, Field(
        description='Name or version of the parser that produced the record',
        min_length=1,
    )] = None

    @model_validator(mode='after')
    def check_source_lines(self):
        """Check that the line range runs forward."""
        if self.source_lines and self.source_lines[1] < self.source_lines[0]:
            raise ValueError('Last source line must not be before the first')
        return self
