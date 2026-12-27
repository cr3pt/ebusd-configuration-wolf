"""Offline interpretation of decimal TN readings using the CGG-2 layout."""
import json
import sys


def decode(values):
    result = {}
    for key, value in values.items():
        if type(value) is not int or not 0 <= value <= 65535:
            raise ValueError(f"{key}: oczekiwano liczby całkowitej 0..65535")
    for low, name in [(550, "starty"), (552, "godziny_zasilania")]:
        if f"tn{low}" in values and f"tn{low+1}" in values:
            result[name] = values[f"tn{low+1}"] * 65536 + values[f"tn{low}"]
    for n in range(555, 575, 2):
        if f"tn{n}" in values and f"tn{n+1}" in values:
            raw = values[f"tn{n}"]
            result[f"slot_{(n-555)//2+1}"] = {
                "kod": raw & 255, "bajt_dodatkowy": raw >> 8,
                "czas_lsw": values[f"tn{n+1}"],
            }
    return result


if __name__ == "__main__":
    print(json.dumps(decode(json.load(sys.stdin)), indent=2))
