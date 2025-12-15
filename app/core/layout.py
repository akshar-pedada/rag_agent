import re

def extract_tables(markdown: str):
    pattern = r"\|.*?\|(?:\n\|.*?\|)+"
    return re.findall(pattern, markdown)

def identify_layout(md_text: str):
    sections = re.findall(r"^#+\s.*", md_text, flags=re.MULTILINE)
    return {"headings": sections, "tables": extract_tables(md_text)}
