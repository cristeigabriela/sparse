import yaml

from parser.irql import normalize_irql


def extract_frontmatter(text, mode="sdk"):
    """Split on --- delimiters and parse YAML frontmatter.

    `mode` selects the frontmatter dialect:
      - "sdk":    sdk-api (MSDN Windows SDK)
      - "driver": windows-driver-docs-ddi (DDI/WDK)

    Both dialects share the same YAML keys; driver mode pulls additional
    fields that sdk-api files typically leave empty (req.irql, req.target-type,
    req.kmdf-ver, etc.) and structures the IRQL value.
    """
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
    fm["description"] = meta.get("description", "") or None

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

    if mode == "driver":
        fm["include_header"] = meta.get("req.include-header", "") or None
        fm["target_type"] = meta.get("req.target-type", "") or None
        fm["construct_type"] = meta.get("req.construct-type", "") or None
        # YAML auto-parses "1.0"/"2.0" as floats; coerce to string so values
        # like "1.10" and "1.27" don't get clobbered.
        kmdf = meta.get("req.kmdf-ver", "") or None
        umdf = meta.get("req.umdf-ver", "") or None
        fm["kmdf_ver"] = str(kmdf) if kmdf is not None else None
        fm["umdf_ver"] = str(umdf) if umdf is not None else None
        fm["tech_root"] = meta.get("tech.root", "") or None

        irql_raw = meta.get("req.irql", "") or None
        fm["irql_raw"] = irql_raw
        fm["irql"] = normalize_irql(irql_raw)

    return fm, body
