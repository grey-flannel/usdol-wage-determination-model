"""Job classification model."""

from typing import Annotated

from pydantic import BaseModel, Field


class Job(BaseModel):
    """Job classification and optional subclassification, as listed in the wage determination."""

    classification: Annotated[str, Field(description='Job classification as listed in the wage determination')]
    subclassification: Annotated[str, Field(
        description='Job subclassification as listed in the wage determination',
    )] = None
