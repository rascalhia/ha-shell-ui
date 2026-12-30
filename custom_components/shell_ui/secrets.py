"""Read values from secrets.yaml."""

from __future__ import annotations

from pathlib import Path

import yaml


class SecretsError(Exception):
    """secrets.yaml cannot be read. The message never includes its content."""


def read(path: Path) -> dict[str, str]:
    """Return the secrets exactly as written, so that 0123 is not a number."""
    try:
        node = yaml.compose(path.read_text("utf-8"), Loader=yaml.SafeLoader)
    except FileNotFoundError:
        return {}
    except yaml.YAMLError as err:
        # The original message quotes the file, which could reveal a value
        mark = getattr(err, "problem_mark", None)
        line = f" (line {mark.line + 1})" if mark else ""
        raise SecretsError(f"secrets.yaml is not valid{line}") from None
    except (OSError, UnicodeDecodeError):
        raise SecretsError("secrets.yaml cannot be read") from None
    if not isinstance(node, yaml.MappingNode):
        return {}
    return {
        key.value: "" if value.tag.endswith(":null") else value.value
        for key, value in node.value
        # Lists, maps and tags such as !include are not plain values
        if isinstance(key, yaml.ScalarNode)
        and isinstance(value, yaml.ScalarNode)
        and value.tag.startswith("tag:yaml.org,2002:")
    }
