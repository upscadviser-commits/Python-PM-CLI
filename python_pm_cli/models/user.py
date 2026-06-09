import re
from python_pm_cli.models.person import Person

class User(Person):
    """Class representing a User, inheriting from Person."""

    # Simple email validation regex
    EMAIL_REGEX = re.compile(r"^[^@]+@[^@]+\.[^@]+$")

    def __init__(self, name: str, email: str):
        super().__init__(name)
        self.email = email

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str):
        if not value or not isinstance(value, str):
            raise ValueError("Email must be a non-empty string.")
        cleaned_email = value.strip().lower()
        if not self.EMAIL_REGEX.match(cleaned_email):
            raise ValueError(f"Invalid email address format: {value}")
        self._email = cleaned_email

    def to_dict(self) -> dict:
        """Serialize User object to dictionary."""
        return {
            "name": self.name,
            "email": self.email
        }

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        """Deserialize dictionary to User object."""
        return cls(name=data["name"], email=data["email"])

    def __str__(self) -> str:
        return f"User: {self.name} <{self.email}>"

    def __repr__(self) -> str:
        return f"User(name={self.name!r}, email={self.email!r})"
