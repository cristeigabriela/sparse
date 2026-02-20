import re
from parser.frontmatter import extract_frontmatter
from parser.params import split_params
from parser.tables import extract_table_values

FUNC_HEADING_RE = re.compile(r"^#\s+(\S+)\s+function", re.MULTILINE)
# Matches "FuncName function (header.h)" or "IFoo::Bar (header.h)" or "IFoo::Bar"
TITLE_NAME_RE = re.compile(
    r"^(\S+?)(?:\s+(?:function|method))?\s*(?:\(|$)", re.IGNORECASE
)


def parse_md_file(filepath):
    """Parse a single nf-*.md file and return structured data."""
    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return None

    frontmatter, body = extract_frontmatter(text)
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
            "api_type": frontmatter.get("api_type", []),
            "api_location": frontmatter.get("api_location", []),
            "api_name": frontmatter.get("api_name", []),
        },
        "params": params,
    }

    return func_name, result
