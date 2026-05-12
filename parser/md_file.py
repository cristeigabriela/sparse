import re
from parser.frontmatter import extract_frontmatter
from parser.params import split_params
from parser.tables import extract_table_values

FUNC_HEADING_RE = re.compile(r"^#\s+(\S+)\s+(?:function|macro|method)", re.MULTILINE)
# Matches "FuncName function (header.h)" or "IFoo::Bar (header.h)" or "IFoo::Bar"
TITLE_NAME_RE = re.compile(
    r"^(\S+?)(?:\s+(?:function|macro|method))?\s*(?:\(|$)", re.IGNORECASE
)


def parse_md_file(filepath, mode="sdk"):
    """Parse a single nf-*.md file and return (func_name, data).

    `mode` is forwarded to extract_frontmatter; "driver" emits the additional
    driver-only fields (irql, target_type, kmdf_ver, …).
    """
    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return None

    frontmatter, body = extract_frontmatter(text, mode=mode)
    if frontmatter is None:
        return None

    # Extract function name from heading, fallback to title field
    func_match = FUNC_HEADING_RE.search(body)
    if func_match:
        func_name = func_match.group(1)
    else:
        title = frontmatter.get("title", "")
        title_match = TITLE_NAME_RE.match(title)
        func_name = title_match.group(1) if title_match else ""

    # Parse parameters
    param_list = split_params(body)

    params = {}
    for name, directions, text_block in param_list:
        values = extract_table_values(text_block)
        params[name] = {
            "directions": directions,
            "values": values,
        }

    result = {
        "header": frontmatter.get("header"),
        "lib": frontmatter.get("lib"),
        "dll": frontmatter.get("dll"),
        "min_client_version": frontmatter.get("min_client_version"),
        "min_server_version": frontmatter.get("min_server_version"),
        "metadata": {
            "UID": frontmatter.get("UID", ""),
            "title": frontmatter.get("title", ""),
            "description": frontmatter.get("description"),
            "api_type": frontmatter.get("api_type", []),
            "api_location": frontmatter.get("api_location", []),
            "api_name": frontmatter.get("api_name", []),
        },
        "params": params,
    }

    if mode == "driver":
        result["include_header"] = frontmatter.get("include_header")
        result["target_type"] = frontmatter.get("target_type")
        result["construct_type"] = frontmatter.get("construct_type")
        result["kmdf_ver"] = frontmatter.get("kmdf_ver")
        result["umdf_ver"] = frontmatter.get("umdf_ver")
        result["tech_root"] = frontmatter.get("tech_root")
        result["irql"] = frontmatter.get("irql")
        result["irql_raw"] = frontmatter.get("irql_raw")

    return func_name, result
