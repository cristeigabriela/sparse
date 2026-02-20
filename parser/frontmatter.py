import yaml


def extract_frontmatter(text):
    """Split on --- delimiters and parse YAML frontmatter."""
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None, text

    raw_yaml = parts[1]
    body = parts[2]

    try:
        meta = yaml.safe_load(raw_yaml)
    except yaml.YAMLError:
        return None, text

    if not isinstance(meta, dict):
        return None, text

    fm = {}
    fm["UID"] = meta.get("UID", "")
    fm["title"] = meta.get("title", "")

    fm["header"] = meta.get("req.header", "") or None
    fm["lib"] = meta.get("req.lib", "") or None
    fm["dll"] = meta.get("req.dll", "") or None
    fm["min_client_version"] = meta.get("req.target-min-winverclnt", "") or None
    fm["min_server_version"] = meta.get("req.target-min-winversvr", "") or None

    for key in ("api_type", "api_location", "api_name"):
        val = meta.get(key)
        if isinstance(val, list):
            fm[key] = val
        elif val is not None:
            fm[key] = val
        else:
            fm[key] = []

    return fm, body
