import json
from pathlib import Path
from typing import Any

from app.config.settings import CONFIG_DIR

CONFIG_FILES = {
    "fraud-categories": "fraud_categories.json",
    "risk-rules": "risk_scoring_rules.json",
    "payment-indicators": "payment_indicators.json",
    "blacklist-sources": "blacklist_sources.json",
}
LIST_SECTIONS = {
    "fraud-categories": {"categories"},
    "payment-indicators": {"red_flags", "channels"},
    "blacklist-sources": {"sources"},
    "risk-rules": {"criteria.domain", "criteria.content", "criteria.payment", "criteria.intelligence_correlation"},
}


def config_path(name: str) -> Path:
    filename = CONFIG_FILES.get(name)
    if filename is None:
        raise KeyError("Unknown configuration file")
    return CONFIG_DIR / filename


def read_config(name: str) -> Any:
    with config_path(name).open("r", encoding="utf-8") as source:
        return json.load(source)


def validate_config(name: str, content: Any) -> None:
    if name not in CONFIG_FILES:
        raise KeyError("Unknown configuration file")
    if not isinstance(content, dict):
        raise ValueError("Configuration content must be a JSON object")
    if name == "fraud-categories":
        rows = content.get("categories")
        _validate_unique_items(rows, "categories")
    elif name == "payment-indicators":
        _validate_unique_items(content.get("red_flags"), "red_flags")
        channels = content.get("channels")
        if not isinstance(channels, list) or not all(isinstance(item, str) for item in channels):
            raise ValueError("channels must be a list of strings")
    elif name == "blacklist-sources":
        _validate_unique_items(content.get("sources"), "sources")
    elif name == "risk-rules":
        weights = content.get("dimension_weights")
        thresholds = content.get("thresholds")
        criteria = content.get("criteria")
        if not isinstance(weights, dict) or not isinstance(thresholds, list) or not isinstance(criteria, dict):
            raise ValueError("risk rules require dimension_weights, thresholds, and criteria")
        for section in criteria.values():
            _validate_unique_items(section, "criteria")


def _validate_unique_items(rows: Any, label: str) -> None:
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError(f"{label} must be a list of JSON objects")
    ids = [row.get("id") for row in rows]
    if any(not isinstance(item, str) or not item.strip() for item in ids) or len(ids) != len(set(ids)):
        raise ValueError(f"Each {label} item must have a unique, non-empty id")


def write_config(name: str, content: Any) -> Any:
    validate_config(name, content)
    target = config_path(name)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(target.suffix + ".tmp")
    temporary.write_text(json.dumps(content, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(target)
    return content


def append_config_item(name: str, section: str, item: dict[str, Any]) -> Any:
    if section not in LIST_SECTIONS.get(name, set()):
        raise ValueError("This list section is not supported for the selected configuration")
    content = read_config(name)
    parent: dict[str, Any] = content
    path_parts = section.split(".")
    for part in path_parts[:-1]:
        next_parent = parent.get(part)
        if not isinstance(next_parent, dict):
            raise ValueError("Configuration section does not exist")
        parent = next_parent
    rows = parent.get(path_parts[-1])
    if not isinstance(rows, list):
        raise ValueError("Configuration section is not a list")
    item_id = item.get("id")
    if not isinstance(item_id, str) or not item_id.strip():
        raise ValueError("Item must include a non-empty id")
    if any(isinstance(row, dict) and row.get("id") == item_id for row in rows):
        raise ValueError("An item with this id already exists")
    rows.append(item)
    return write_config(name, content)


def delete_config_item(name: str, item_id: str) -> Any:
    content = read_config(name)
    removed = False

    def filter_rows(value: Any) -> Any:
        nonlocal removed
        if isinstance(value, list):
            kept = []
            for row in value:
                if isinstance(row, dict) and row.get("id") == item_id:
                    removed = True
                else:
                    kept.append(filter_rows(row))
            return kept
        if isinstance(value, dict):
            return {key: filter_rows(child) for key, child in value.items()}
        return value

    updated = filter_rows(content)
    if not removed:
        raise KeyError("Configuration item was not found")
    return write_config(name, updated)
