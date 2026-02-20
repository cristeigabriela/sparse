import json


def merge_results(chunk_results):
    """Merge list of chunk result dicts into a single dict."""
    merged = {}
    for chunk in chunk_results:
        if chunk:
            merged.update(chunk)
    return merged


def write_json(data, output_path, indent=2):
    """Serialize data to JSON file."""
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=indent, ensure_ascii=False)
