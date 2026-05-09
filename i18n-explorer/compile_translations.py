"""Pure-Python .po to .mo compiler.

This avoids requiring the external GNU msgfmt executable on Windows.
"""
from __future__ import annotations

import ast
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOCALES = ROOT / "locales"


def _unquote_po_string(raw: str) -> str:
    raw = raw.strip()
    if not raw:
        return ""
    return ast.literal_eval(raw)


def parse_po(path: Path) -> dict[str, str]:
    messages: dict[str, str] = {}
    msgid = None
    msgstr = None
    mode = None

    def finish():
        nonlocal msgid, msgstr
        if msgid is not None and msgstr is not None:
            messages[msgid] = msgstr

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("msgid "):
            finish()
            msgid = _unquote_po_string(line[6:].strip())
            msgstr = None
            mode = "msgid"
        elif line.startswith("msgstr "):
            msgstr = _unquote_po_string(line[7:].strip())
            mode = "msgstr"
        elif line.startswith('"'):
            if mode == "msgid" and msgid is not None:
                msgid += _unquote_po_string(line)
            elif mode == "msgstr" and msgstr is not None:
                msgstr += _unquote_po_string(line)
    finish()
    return messages


def write_mo(messages: dict[str, str], path: Path) -> None:
    ids = sorted(messages.keys())
    encoded_ids = [s.encode("utf-8") for s in ids]
    encoded_strs = [messages[s].encode("utf-8") for s in ids]

    n = len(ids)
    keystart = 7 * 4 + n * 16
    valuestart = keystart + sum(len(s) + 1 for s in encoded_ids)

    koffsets = []
    offset = keystart
    for s in encoded_ids:
        koffsets.append((len(s), offset))
        offset += len(s) + 1

    voffsets = []
    offset = valuestart
    for s in encoded_strs:
        voffsets.append((len(s), offset))
        offset += len(s) + 1

    output = []
    output.append(struct.pack("Iiiiiii", 0x950412DE, 0, n, 7 * 4, 7 * 4 + n * 8, 0, 0))
    output.extend(struct.pack("ii", length, offset) for length, offset in koffsets)
    output.extend(struct.pack("ii", length, offset) for length, offset in voffsets)
    output.append(b"\0".join(encoded_ids) + b"\0")
    output.append(b"\0".join(encoded_strs) + b"\0")
    path.write_bytes(b"".join(output))


def compile_all() -> None:
    count = 0
    for po_path in LOCALES.glob("*/LC_MESSAGES/messages.po"):
        mo_path = po_path.with_suffix(".mo")
        messages = parse_po(po_path)
        write_mo(messages, mo_path)
        print(f"Compiled {po_path.relative_to(ROOT)} -> {mo_path.relative_to(ROOT)} ({len(messages)} messages)")
        count += 1
    print(f"Done. Compiled {count} catalog(s).")


if __name__ == "__main__":
    compile_all()
