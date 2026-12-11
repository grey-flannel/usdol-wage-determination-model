"""Provenance model."""

from typing import Annotated

from pydantic import BaseModel, Field, HttpUrl


class Provenance(BaseModel):
    """Where a record came from: the source document and the software that produced the record."""

    source_sha256: Annotated[str, Field(
        description='SHA-256 digest of the source document text, as 64 lowercase hex digits',
        pattern=r'^[0-9a-f]{64}$',
    )]
    source_url: Annotated[HttpUrl, Field(
        description='URL the source document was retrieved from, if it was retrieved from one',
    )] = None
    parser_version: Annotated[str, Field(
        description='Name or version of the parser that produced the record',
        min_length=1,
    )] = None
