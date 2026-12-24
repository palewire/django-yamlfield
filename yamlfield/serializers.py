"""Custom YAML serializers that maintain their order."""

from collections import OrderedDict
from typing import Any

import yaml
from django.core.serializers.pyyaml import DjangoSafeDumper


class OrderedLoader(yaml.SafeLoader):
    """A safe YAML loader that returns mappings as ordered dictionaries."""


def construct_mapping(
    loader: OrderedLoader, node: yaml.MappingNode
) -> OrderedDict[Any, Any]:
    """Build an ordered dictionary from a YAML mapping.

    Args:
        loader: The loader that is reading the YAML.
        node: The mapping node to convert.

    Returns:
        An ordered dictionary with the keys in the order they were written.
    """
    loader.flatten_mapping(node)
    return OrderedDict(loader.construct_pairs(node))


OrderedLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct_mapping
)


class OrderedDumper(DjangoSafeDumper):
    """A YAML dumper that writes ordered dictionaries in their order."""


def _dict_representer(dumper: OrderedDumper, data: OrderedDict[Any, Any]) -> yaml.Node:
    """Represent an ordered dictionary as a YAML mapping.

    Args:
        dumper: The dumper that is writing the YAML.
        data: The ordered dictionary to write.

    Returns:
        The YAML mapping node.
    """
    return dumper.represent_mapping(
        yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, data.items()
    )


OrderedDumper.add_representer(OrderedDict, _dict_representer)
