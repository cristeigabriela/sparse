import re
from bs4 import BeautifulSoup

# Column headers that indicate a "name" column in value tables
NAME_HEADERS = re.compile(
    r"^(value|flag|attribute|security\s+flag|constant|member|type)$", re.IGNORECASE
)

MEANING_HEADERS = re.compile(r"^meaning$", re.IGNORECASE)

# UPPER_SNAKE_CASE constant name
CONST_NAME_RE = re.compile(r"^[A-Z][A-Z0-9_]*$")

# Numeric value patterns
HEX_RE = re.compile(r"0x[0-9a-fA-F]+")
DECIMAL_RE = re.compile(r"^-?\d+$")
# Pattern like "32 (0x20)" or "16384 (0x4000)"
DECIMAL_HEX_RE = re.compile(r"^-?\d+\s*\(0x[0-9a-fA-F]+\)$")


def parse_numeric(text):
    """Parse a numeric string to int. Returns int or None."""
    text = text.strip()
    if not text:
        return None

    # Try hex first
    hex_match = HEX_RE.search(text)
    if hex_match:
        return int(hex_match.group(), 16)

    # Try plain decimal
    if DECIMAL_RE.match(text):
        return int(text)

    return None


def is_value_table(table):
    """Check if a table qualifies as a value/meaning table."""
    headers = table.find_all("th")
    if not headers:
        return False

    header_texts = [th.get_text(strip=True) for th in headers]

    has_name_col = any(NAME_HEADERS.match(h) for h in header_texts)
    has_meaning_col = any(MEANING_HEADERS.match(h) for h in header_texts)

    return has_name_col and has_meaning_col


def extract_values_from_table(table):
    """Extract constant name -> numeric value mappings from a qualified table."""
    values = {}

    rows = table.find_all("tr")
    for row in rows:
        cells = row.find_all("td")
        if len(cells) < 2:
            continue

        name_cell = cells[0]

        # Look for <dt><b>NAME</b></dt> pattern
        dts = name_cell.find_all("dt")
        const_name = None
        numeric_val = None

        for dt in dts:
            b_tag = dt.find("b")
            if b_tag:
                candidate = b_tag.get_text(strip=True)
                if CONST_NAME_RE.match(candidate):
                    const_name = candidate
            else:
                # This dt might contain the numeric value
                dt_text = dt.get_text(strip=True)
                if dt_text:
                    parsed = parse_numeric(dt_text)
                    if parsed is not None:
                        numeric_val = parsed

        if const_name is not None:
            values[const_name] = numeric_val

    return values


def extract_table_values(text_block):
    """Extract all constant values from HTML tables in a text block."""
    # Fast-path: most -param blocks have no HTML table at all. Skip the
    # parser setup cost entirely for those.
    if "<table" not in text_block:
        return {}

    all_values = {}

    soup = BeautifulSoup(text_block, "lxml")
    tables = soup.find_all("table")

    for table in tables:
        if is_value_table(table):
            values = extract_values_from_table(table)
            all_values.update(values)

    return all_values
