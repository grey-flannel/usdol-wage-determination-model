"""Verification level enum."""

from enum import StrEnum


class Verification(StrEnum):
    """How far a record has been checked against its source, from least to most.

    `parsed`: read from the source by a parser. `validated`: passed structural checks. `sample_audited`: belongs to a
    set a sample of which was checked against the source. `reviewed`: every rate block of the record's own document was
    checked against the source by one reader and confirmed by an independent second reader, either of which may be a
    model. `hand_checked`: checked against the source by a person.

    Levels compare in declaration order, not alphabetically, so `level >= Verification.sample_audited` works.
    """

    parsed = 'parsed'
    validated = 'validated'
    sample_audited = 'sample_audited'
    reviewed = 'reviewed'
    hand_checked = 'hand_checked'

    @property
    def rank(self) -> int:
        """Position of the level, 0 for the least checked."""
        return list(Verification).index(self)

    def _other_rank(self, other) -> int:
        # Raise rather than return NotImplemented, which would fall back to alphabetical str comparison
        try:
            return Verification(other).rank
        except ValueError:
            raise TypeError(f'Cannot compare Verification with {other!r}') from None

    def __lt__(self, other):
        """Compare by level."""
        return self.rank < self._other_rank(other)

    def __le__(self, other):
        """Compare by level."""
        return self.rank <= self._other_rank(other)

    def __gt__(self, other):
        """Compare by level."""
        return self.rank > self._other_rank(other)

    def __ge__(self, other):
        """Compare by level."""
        return self.rank >= self._other_rank(other)
