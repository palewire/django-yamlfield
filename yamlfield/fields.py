"""A Django model field that stores Python objects as YAML text."""

from typing import Any

import yaml
from django.core.exceptions import ValidationError
from django.db import models

from .serializers import OrderedDumper, OrderedLoader


class YAMLField(models.TextField):
    """A database field for storing YAML data.

    Python dictionaries and lists are written to the database as YAML text and
    read back as Python objects. Mappings keep their order.

    Examples:
        >>> from django.db import models
        >>> class Example(models.Model):  # doctest: +SKIP
        ...     data = YAMLField()
    """

    def from_db_value(
        self, value: Any, expression: Any, connection: Any, context: Any = None
    ) -> Any:
        """Convert the text loaded from the database to a Python object.

        Args:
            value: The raw value from the database.
            expression: The expression that produced the value. Unused.
            connection: The database connection. Unused.
            context: Extra context from older versions of Django. Unused.

        Returns:
            The Python object, or None if the stored text is empty.
        """
        return self.to_python(value)

    def to_python(self, value: Any) -> Any:
        """Convert our YAML string to a Python object after we load it from the DB.

        Args:
            value: A YAML string, or an object that is already converted.

        Returns:
            The Python object, or None if the string is empty.

        Raises:
            ValidationError: If the string cannot be read as YAML.

        Examples:
            >>> YAMLField().to_python("a: 1")["a"]
            1
            >>> YAMLField().to_python("") is None
            True
        """
        if value == "":
            return None
        try:
            if isinstance(value, str):
                return yaml.load(value, OrderedLoader)
        except (ValueError, yaml.YAMLError) as error:
            raise ValidationError("Enter valid YAML") from error
        return value

    def get_prep_value(self, value: Any) -> Any:
        r"""Convert our Python object to a string of YAML before we save.

        Args:
            value: A dictionary, a list, or a string that is already YAML.

        Returns:
            The YAML string, or an empty string if the value is empty.

        Examples:
            >>> YAMLField().get_prep_value({"a": 1})
            'a: 1\n'
            >>> YAMLField().get_prep_value(None)
            ''
        """
        if not value or value == "":
            return ""
        if isinstance(value, (dict, list)):
            value = yaml.dump(value, Dumper=OrderedDumper, default_flow_style=False)
        return value

    def value_from_object(self, obj: models.Model) -> Any:
        """Return the value of this field in the given model instance.

        We need to override this so that the YAML comes out properly formatted
        in the admin widget.

        Args:
            obj: The model instance to read from.

        Returns:
            The field's value as a YAML string, or the empty value as it is.
        """
        value = getattr(obj, self.attname)
        if not value or value == "":
            return value
        return yaml.dump(value, Dumper=OrderedDumper, default_flow_style=False)
