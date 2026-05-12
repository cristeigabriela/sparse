import orjson


def merge_results(chunk_results):
    """Merge list of chunk result dicts into a single dict."""
    merged = {}
    for chunk in chunk_results:
        if chunk:
            merged.update(chunk)
    return merged


def write_json(data, output_path):
    """Serialize data to a pretty-printed UTF-8 JSON file."""
    payload = orjson.dumps(data, option=orjson.OPT_INDENT_2)
    with open(output_path, "wb") as f:
        f.write(payload)
