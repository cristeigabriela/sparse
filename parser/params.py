import re

# Matches ### -param name [annotations] or ## -param name [annotations]
PARAM_RE = re.compile(r"^#{2,3}\s+-param\s+(\w+)\s*(.*?)$", re.MULTILINE)

DIRECTIONS = {"in", "out", "optional", "retval"}

# Matches annotations like [in], [out, optional], [in, out, retval]
ANNOTATION_RE = re.compile(r"\[([^\]]+)\]")


def parse_annotations(annotation_str):
    """Parse direction annotations from bracket notation."""
    directions = []
    for match in ANNOTATION_RE.finditer(annotation_str):
        parts = [p.strip().lower() for p in match.group(1).split(",")]
        for p in parts:
            if p in DIRECTIONS:
                directions.append(p)
    return directions


def split_params(body):
    """Split body into param blocks. Returns list of (name, directions, text_block)."""
    matches = list(PARAM_RE.finditer(body))
    if not matches:
        return []

    params = []
    for i, m in enumerate(matches):
        name = m.group(1)
        directions = parse_annotations(m.group(2))

        start = m.end()
        if i + 1 < len(matches):
            end = matches[i + 1].start()
        else:
            # End at next ## section (like ## -returns, ## -remarks, ## -see-also)
            rest = body[start:]
            end_match = re.search(r"^## -", rest, re.MULTILINE)
            if end_match:
                end = start + end_match.start()
            else:
                end = len(body)

        text_block = body[start:end]
        params.append((name, directions, text_block))

    return params
