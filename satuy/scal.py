"""Przygotuj osobną kopię sensors.yaml bez nadpisywania konfiguracji Satuy."""
import os
import argparse
from pathlib import Path
import yaml


def merge(original, profile):
    current = yaml.safe_load(original)
    entries = current["sensors"]
    if not isinstance(entries, list):
        raise ValueError("Oczekiwano listy sensors")
    names = {item["name"] for item in entries}
    topics = {item["mqtt_topic"] for item in entries}
    added, skipped = [], []
    for item in profile["sensors"]:
        if item["name"] in names or item["mqtt_topic"] in topics:
            skipped.append(item["name"])
            continue
        added.append(item)
        names.add(item["name"])
        topics.add(item["mqtt_topic"])
    if not added:
        return original, skipped
    root = yaml.compose(original, Loader=yaml.SafeLoader)
    node = next(v for k, v in root.value if k.value == "sensors")
    if not entries or node.flow_style:
        raise ValueError("Wymagana niepusta lista blokowa sensors")
    pos = node.end_mark.index
    prefix = original[:pos]
    indent = " " * node.start_mark.column
    block = yaml.safe_dump(added, allow_unicode=True, sort_keys=False)
    result = prefix + ("" if prefix.endswith("\n") else "\n")
    result += "".join(indent + line + "\n" for line in block.splitlines()) + original[pos:]
    if yaml.safe_load(result) != dict(current, sensors=entries + added):
        raise ValueError("Nie można zachować struktury pliku")
    return result, skipped


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    profile = Path(__file__).with_name("sensors.example.yaml")
    data, conflicts = merge(args.source.read_text(encoding="utf-8"),
                            yaml.safe_load(profile.read_text(encoding="utf-8")))
    with os.fdopen(os.open(args.output, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w", encoding="utf-8") as out:
        out.write(data)
    print("Pominięte nazwy lub tematy:", ", ".join(conflicts) or "brak")
