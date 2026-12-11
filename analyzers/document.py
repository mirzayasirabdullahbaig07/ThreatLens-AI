"""Static PDF and DOCX/DOCM checks. Nothing in a file is ever executed or opened externally."""
import hashlib, html, io, re, zipfile
from urllib.parse import urlsplit
from analyzers import url as ua

MAX_BYTES, MAX_UNZIPPED = 10 * 1024 * 1024, 50 * 1024 * 1024
AGENT = "Document agent"
PDF_NAMES = {"JavaScript|JS": ("JavaScript", 30), "OpenAction|AA": ("Automatic action", 15),
             "Launch": ("Launch action", 40), "EmbeddedFile": ("Embedded file", 25), "SubmitForm": ("Form submission", 15)}

def _add(out, title, points, detail):
    out.append(ua.finding(title, points, detail, AGENT))

def _pdf(data, out, notes):
    import pymupdf
    links, found = set(), set()
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        if doc.needs_pass:
            _add(out, "Password-protected PDF", 20, "Content could not be inspected.")
            notes.append("Encrypted file: inspection is incomplete.")
            return links, {}
        for i in range(1, min(doc.xref_length(), 20000)):
            obj = re.sub(r"\((?:\\.|[^\\)])*\)", "()", doc.xref_object(i, compressed=True))  # drop strings
            found |= {k for k in PDF_NAMES if re.search(rf"/({k})(?![A-Za-z])", obj)}
        for n in range(min(doc.page_count, 200)):
            links |= {l["uri"] for l in doc[n].get_links() if l.get("uri")}
        if doc.page_count > 200 or doc.xref_length() > 20000:
            notes.append("Large PDF: only part of it was inspected.")
        meta = {k: v for k, v in doc.metadata.items() if v}
    for k in sorted(found):
        title, pts = PDF_NAMES[k]
        _add(out, title, pts, "PDF object present. It was not executed.")
    return links, meta

def _macros(data, out, notes):
    try:
        from oletools.olevba import VBA_Parser
        parser = VBA_Parser("vbaProject.bin", data=data)
        kinds = {}
        for kind, word, _ in parser.analyze_macros() or []:
            kinds.setdefault(kind, set()).add(word)
        parser.close()
        for kind, pts in (("AutoExec", 25), ("Suspicious", 20)):
            if kind in kinds:
                _add(out, f"Macro: {kind} keywords", pts, ", ".join(sorted(kinds[kind])[:10]))
    except Exception as e:
        notes.append(f"Macro code was not analyzed ({type(e).__name__}).")

def _docx(data, out, notes):
    links, meta = set(), {}
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        infos = z.infolist()
        if len(infos) > 2000 or sum(i.file_size for i in infos) > MAX_UNZIPPED:
            raise ValueError("The archive expands beyond the safe limit.")
        names = [i.filename for i in infos]
        if "word/document.xml" not in names:
            raise ValueError("This is not a Word document.")
        for name in names:
            low = name.lower()
            if low.endswith("vbaproject.bin"):
                _add(out, "Office macros", 35, "The file contains VBA code.")
                _macros(z.read(name), out, notes)
            elif low.startswith(("word/embeddings/", "word/activex/")):
                _add(out, "Embedded object", 25, name)
            elif low.endswith(".rels"):
                for tag in re.findall(r"<(?:\w+:)?Relationship\b[^>]*>", z.read(name).decode("utf-8", "ignore")):
                    a = {k: html.unescape(v1 or v2) for k, v1, v2 in re.findall(r"(\w+)\s*=\s*(?:\"([^\"]*)\"|'([^']*)')", tag)}
                    if a.get("TargetMode") != "External":
                        continue
                    kind, target = a.get("Type", "").rsplit("/", 1)[-1], a.get("Target", "")
                    links.add(target)
                    if kind != "hyperlink":
                        _add(out, "External content reference", 40, f"Type: {kind}")
            if low.startswith("word/") and low.endswith(".xml"):
                x = z.read(name).decode("utf-8", "ignore")
                fields = "".join(re.findall(r"<w:instrText[^>]*>([^<]*)<", x)) + " ".join(re.findall(r'w:instr="([^"]*)"', x))
                if re.search(r"\bDDE(AUTO)?\b", fields):
                    _add(out, "DDE field", 40, "A field can start an external program.")
        if "docProps/core.xml" in names:
            core = z.read("docProps/core.xml").decode("utf-8", "ignore")
            meta = {k: html.unescape(v) for k, v in re.findall(r"<(?:dc|cp|dcterms):(\w+)[^>]*>([^<]+)<", core)}
    return links, meta

def analyze(name, data):
    if not data or len(data) > MAX_BYTES:
        raise ValueError("Upload a non-empty file up to 10 MB.")
    out, notes = [], []
    if b"%PDF-" in data[:1024]:
        kind, parse = "PDF", _pdf
    elif data[:4] == b"PK\x03\x04":
        kind, parse = "Word", _docx
    else:
        raise ValueError("Only PDF, DOCX and DOCM files are supported.")
    try:
        links, meta = parse(data, out, notes)
    except (ValueError, ImportError):
        raise
    except Exception as e:
        raise ValueError(f"The file could not be parsed ({type(e).__name__}). Treat it with caution.")
    if (kind == "PDF") != name.lower().endswith(".pdf"):
        _add(out, "Extension does not match content", 25, f"Content is {kind}.")
    risky = {}
    for link in list(links)[:100]:
        try:
            if urlsplit(link).scheme in ("http", "https"):
                host, hits = ua.inspect(ua.normalize(link))
                if sum(h["points"] for h in hits) >= 25:
                    risky[host] = ", ".join(h["title"] for h in hits)
        except ValueError:
            pass
    for host, why in list(risky.items())[:3]:
        _add(out, "Risky embedded link", 20, f"{host}: {why}")
    return {"kind": kind, "findings": out, "limitations": notes, "links": sorted(links)[:100],
            "meta": meta, "sha256": hashlib.sha256(data).hexdigest()}
