from pathlib import Path
import re
import time
import uuid
import pyperclip

TMDL_PATH = Path(
    r"C:\Users\usama\Desktop\offline_RAG\powerbi_report"
    r"\OfflineDemo.SemanticModel\definition\tables\fee_vouchers.tmdl"
)

# Matches the exact escaped dollar format from fee_vouchers.tmdl, plus cents
CURRENCY_FORMAT = r"\$#,0.00;(\$#,0.00);\$#,0.00"

# Guard so random clipboard text (notes, URLs) never triggers a prompt
DAX_KEYWORDS = re.compile(
    r"\b(CALCULATE|SUM|SUMX|COUNT|COUNTROWS|AVERAGE|AVERAGEX|FILTER|RELATED|"
    r"DIVIDE|IF|SWITCH|DISTINCTCOUNT|MIN|MAX)\b",
    re.IGNORECASE,
)


def parse_dax_measure(raw_text: str):
    text = raw_text.strip()
    if not text:
        return None

    # Strip ```dax ... ``` code fences if copied straight from chat output
    fence = re.search(r"```(?:dax)?\s*\n(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if fence:
        text = fence.group(1).strip()

    # Split on the FIRST '=' only so comparisons like = "No" stay untouched
    if "=" not in text:
        return None

    left, right = text.split("=", 1)
    if not right.strip() or not DAX_KEYWORDS.search(right):
        return None

    left_lines = [line.strip() for line in left.splitlines() if line.strip()]
    if not left_lines:
        return None

    header = left_lines[-1]
    # Remove optional leading "measure" word and table prefix like 'fee_vouchers'[Name]
    header = re.sub(r"^measure\s+", "", header, flags=re.IGNORECASE)
    header = re.sub(
        r"^(?:'[^']+'|[A-Za-z_][A-Za-z0-9_]*)\s*\[([^\]]+)\]$",
        r"\1",
        header,
    )
    name = header.strip().strip("'").strip("[]").strip()

    if not re.match(r"^[A-Za-z][A-Za-z0-9 _\-()/%]*$", name) or len(name) > 80:
        return None

    # Drop blank lines inside DAX so TMDL does not close the measure block early
    dax_lines = [line.rstrip() for line in right.strip().splitlines() if line.strip()]
    return name, dax_lines


def build_measure_block(name: str, dax_lines: list[str], lineage_tag: str) -> str:
    quoted = f"'{name}'" if any(ch in name for ch in " -/()%.") else name
    if len(dax_lines) == 1:
        expr = f"\tmeasure {quoted} = {dax_lines[0]}\n"
    else:
        body = "\n".join(f"\t\t\t{line}" for line in dax_lines)
        expr = f"\tmeasure {quoted} =\n{body}\n"

    return (
        f"{expr}"
        f"\t\tformatString: {CURRENCY_FORMAT}\n"
        f"\t\tlineageTag: {lineage_tag}\n"
    )


def inject_measure(name: str, dax_lines: list[str]) -> str:
    raw = TMDL_PATH.read_text(encoding="utf-8")
    uses_crlf = "\r\n" in raw
    content = raw.replace("\r\n", "\n")

    esc = re.escape(name)
    existing_pattern = re.compile(
        rf"\tmeasure (?:'{esc}'|{esc}) =.*?(?=\n\t(?:measure |column |partition |annotation )|\Z)",
        re.DOTALL,
    )
    existing = existing_pattern.search(content)

    if existing:
        # Keep the existing unique ID (lineageTag) so visuals stay attached
        tag_match = re.search(r"\t\tlineageTag:\s*(\S+)", existing.group(0))
        lineage_tag = tag_match.group(1) if tag_match else str(uuid.uuid4())
        new_block = build_measure_block(name, dax_lines, lineage_tag).rstrip("\n")
        updated = content[: existing.start()] + new_block + content[existing.end() :]
        action = "Updated"
    else:
        marker = "\tpartition fee_vouchers = m"
        if marker not in content:
            raise ValueError(f"Could not find '{marker}' inside {TMDL_PATH.name}")
        new_block = build_measure_block(name, dax_lines, str(uuid.uuid4()))
        updated = content.replace(marker, f"{new_block}\n{marker}", 1)
        action = "Added"

    if uses_crlf:
        updated = updated.replace("\n", "\r\n")
    TMDL_PATH.write_text(updated, encoding="utf-8")
    return action


def main():
    if not TMDL_PATH.exists():
        raise FileNotFoundError(f"TMDL file not found: {TMDL_PATH}")

    print(f"Watching clipboard for DAX measures -> {TMDL_PATH.name}")
    print("Copy a DAX measure (e.g., Measure Name = CALCULATE(...)). Ctrl+C here to quit.\n")

    # Ignore whatever was already on your clipboard at startup
    last_seen = pyperclip.paste()

    try:
        while True:
            current = pyperclip.paste()
            if current != last_seen:
                last_seen = current
                parsed = parse_dax_measure(current)
                if parsed:
                    name, dax_lines = parsed
                    print("\nDetected DAX measure:")
                    print(f"  Name: {name}")
                    for line in dax_lines:
                        print(f"    {line}")
                    answer = input("Inject into fee_vouchers.tmdl? (y/n): ").strip().lower()
                    if answer == "y":
                        action = inject_measure(name, dax_lines)
                        print(f"{action} '{name}' in {TMDL_PATH.name}.\n")
                    else:
                        print("Skipped.\n")
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()