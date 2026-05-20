from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile
from io import BytesIO
import re
import json
from typing import List, Dict, Iterable

# matches AP_Coll_Parsed_1.zip ... AP_Coll_Parsed_9.zip
INNER_ZIP_PATTERN = re.compile(r"AP_Coll_Parsed_(\d+)\.zip$")


def _parse_chunks_to_docs(text: str, source: str = "<unknown>") -> List[Dict]:
    # split into chunks separated by blank lines
    #chunks = re.split(r"\r?\n\s*\r?\n", text)
    chunks = text.split("<DOC>")
    documents = []

    for chunk in chunks:
        if chunk == "<DOC>" or not chunk.strip():
            continue
        
        chunk = chunk.strip()
        if '<DOC>' not in chunk:
            chunk = f'<DOC>{chunk}'
        if not chunk:
            continue

        try:
            # try parse directly; if fails wrap in <root>...</root>
            root = ET.fromstring(chunk)
            docno = root.find(".//DOCNO")
            if docno is None or not docno.text:
                continue

            doc_id = docno.text.strip()
            if not doc_id:
                continue

            # gather text from all TEXT tags
            text_elems = root.findall(".//TEXT")
            full_text = "".join(e.text or "" for e in text_elems)
            doc_terms = full_text.split()

            documents.append({
                "doc_id": doc_id,
                "doc_terms": doc_terms
            })

        except ET.ParseError as e:
            print(f"Skip empty document or malformed XML, id: {Path(source).name}")
            print(chunk)
            continue

    return documents


def load_documents_from_zip(zip_path: Path) -> List[Dict]:
    """
    Given the outer ZIP file path, loads *all* nested AP_Coll_Parsed_*.zip files,
    parses all contained docs, returns a list of dicts.

    Output format:
        [
          { "doc_id": "AP880212-0001", "doc_terms": ["This", "is", "text", ...] },
          { "doc_id": "AP880212-0002", "doc_terms": ["Another", "document", ...] },
          ...
        ]
    """
    documents: List[Dict] = []

    with ZipFile(zip_path, "r") as outer_zip:
        for name in outer_zip.namelist():
            if not INNER_ZIP_PATTERN.search(name):
                continue

            print(f"==> Found inner zip: {name}")
            inner_bytes = outer_zip.read(name)
            inner_buf = BytesIO(inner_bytes)

            with ZipFile(inner_buf, "r") as inner_zip:
                for info in inner_zip.infolist():
                    # skip directories (zipfile is blissfully unhelpful here)
                    if info.filename.endswith("/") or (hasattr(info, "is_dir") and info.is_dir()):
                        continue

                    raw = inner_zip.read(info.filename)

                    # decode file content (UTF-8 fallback latin-1)
                    try:
                        text = raw.decode("utf-8")
                    except UnicodeDecodeError:
                        text = raw.decode("latin-1", errors="replace")

                    docs = _parse_chunks_to_docs(text, source=f"{name}/{info.filename}")
                    documents.extend(docs)

    return documents


# ---- Example usage ----
if __name__ == "__main__":
    zip_file = Path(__file__).parent.parent.parent / "data-20251103.zip"
    #zip_file = Path("data-20251103.zip")
    docs = load_documents_from_zip(zip_file)

    print(f"Total docs: {len(docs)}")
    print(json.dumps(docs[:3], indent=2, ensure_ascii=False))  # preview first 3
