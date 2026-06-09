class Person:
    """Base class representing a person with a name."""

    def __init__(self, name: str):
        self.name = name

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str):
        if not value or not isinstance(value, str) or not value.strip():
            raise ValueError("Name must be a non-empty string.")
        self._name = value.strip()

    def __str__(self) -> str:
        return f"Person: {self.name}"

    def __repr__(self) -> str:
        return f"Person(name={self.name!r})"
