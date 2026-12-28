#!/usr/bin/env python3
"""Fill a two-table Topic MOM DOCX from reviewed JSON, retaining its template."""
import argparse
import copy
import json
import re
from datetime import date
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.table import _Row
from docx.text.paragraph import Paragraph


def fail(message):
    raise ValueError(message)


def norm(text):
    return re.sub(r"[\s:：.]", "", text).lower()


def format_date(value):
    d = date.fromisoformat(value)
    suffix = "th" if 11 <= d.day % 100 <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(d.day % 10, "th")
    months = ["Jan.", "Feb.", "Mar.", "Apr.", "May", "Jun.", "Jul.", "Aug.", "Sep.", "Oct.", "Nov.", "Dec."]
    return f"{d.day}{suffix} {months[d.month-1]} {d.year}"


def blank_or(value, fallback=""):
    if value is None:
        return fallback
    if isinstance(value, (str, int, float)):
        return str(value)
    fail("Expected a text value")


def required(obj, key):
    value = blank_or(obj.get(key)).strip()
    if not value:
        fail(f"Missing {key}; use confirmed data or an explicit pending marker")
    return value


def set_paragraph(p, text, source=None):
    source = source or p
    old_run = next((r for r in source.runs if r.text), source.runs[0] if source.runs else None)
    rpr = copy.deepcopy(old_run._r.rPr) if old_run is not None and old_run._r.rPr is not None else None
    for child in list(p._p):
        if child.tag != qn("w:pPr"):
            p._p.remove(child)
    run = p.add_run(text)
    if rpr is not None:
        run._r.insert(0, rpr)


def set_cell_lines(cell, values, prototypes=None):
    defaults = [copy.deepcopy(p._p) for p in cell.paragraphs]
    default = defaults[0] if defaults else None
    for child in list(cell._tc):
        if child.tag != qn("w:tcPr"):
            cell._tc.remove(child)
    if not values:
        values = [""]
    for i, text in enumerate(values):
        proto = prototypes[i] if prototypes else None
        elem = copy.deepcopy(proto if proto is not None else default) if proto is not None or default is not None else None
        if elem is None:
            p = cell.add_paragraph()
        else:
            cell._tc.append(elem)
            p = Paragraph(elem, cell)
        set_paragraph(p, text)


def set_cell(cell, text):
    set_cell_lines(cell, [text])


def paragraph_prototypes(table):
    result = {}
    for row in table.rows[1:]:
        pars = row.cells[1].paragraphs
        if pars and pars[0].text.strip() and "title" not in result:
            result["title"] = copy.deepcopy(pars[0]._p)
        for p in pars[1:]:
            s = p.text.strip()
            for key, pattern in [
                ("discussion_en", r"^Discussion\s*\(EN\)[:：]"),
                ("discussion_zh", r"^讨论[（(]中文[）)][:：]"),
                ("conclusion_en", r"^(Conclusion|Preliminary understanding)[:：]"),
                ("conclusion_zh", r"^(会议结论|初步共识)[:：]"),
                ("action_en", r"^Action[:：]"),
                ("action_zh", r"^行动项[:：]"),
                ("combined_en", r"^Conclusion\s*/\s*Action[:：]"),
                ("combined_zh", r"^结论及行动项[:：]"),
            ]:
                if key not in result and re.match(pattern, s, flags=re.I):
                    result[key] = copy.deepcopy(p._p)
    return result


def description(item):
    lines = [("title", required(item, "title_en") + "｜" + required(item, "title_zh"))]
    for en, zh, en_label, zh_label, mandatory in [
        ("discussion_en", "discussion_zh", "Discussion (EN)", "讨论（中文）", True),
        ("conclusion_en", "conclusion_zh", "Conclusion", "会议结论", False),
        ("preliminary_en", "preliminary_zh", "Preliminary understanding", "初步共识", False),
        ("combined_en", "combined_zh", "Conclusion / Action", "结论及行动项", False),
        ("action_en", "action_zh", "Action", "行动项", False),
    ]:
        ev, zv = blank_or(item.get(en)).strip(), blank_or(item.get(zh)).strip()
        if mandatory or ev or zv:
            if not ev or not zv:
                fail(f"Bilingual pair incomplete: {en}/{zh}")
            lines.extend([(en, f"{en_label}: {ev}"), (zh, f"{zh_label}：{zv}")])
    return lines


def deadline(value):
    s = blank_or(value).strip()
    if not s:
        return "TBC"
    if s.upper() == "TBC":
        return "TBC"
    return format_date(s)


def attachment_text(value):
    """Return reviewed attachment text, defaulting unknown values to TBC."""
    text = blank_or(value).strip()
    if text.casefold() in {"", "tbc", "++", "xxx", "待确认", "待定"}:
        return "TBC"
    # An explicit confirmed "None" or file names supplied as text are retained.
    return text


def set_attachments(doc, data):
    # Always replace the template's attachment paragraph, even when omitted.
    attached = [p for p in doc.paragraphs if re.match(r"^\s*Attached\s*[:：]", p.text, re.I)]
    if len(attached) != 1:
        fail("Expected one Attached paragraph; use manual template editing")
    expected = "Attached: " + attachment_text(data.get("attached"))
    set_paragraph(attached[0], expected)
    return expected


def fill(template, data, output):
    if template.resolve() == output.resolve() or output.exists():
        fail("Output must be a new DOCX; do not overwrite any existing file")
    if template.suffix.lower() != ".docx" or output.suffix.lower() != ".docx":
        fail("Use a DOCX template and DOCX output; convert legacy DOC separately")
    doc = Document(template)
    if len(doc.tables) != 2:
        fail("Unsupported template: expected cover and issue tables only")
    cover, issues = doc.tables
    if len(cover.columns) != 5 or len(issues.columns) != 5 or len(cover.rows) < 4 or len(issues.rows) < 2:
        fail("Unsupported table layout; use manual template editing")
    rows = list(cover.rows)
    if [norm(rows[0].cells[i].text) for i in (0, 2)] != ["date", "venue"]:
        fail("Cover date/venue labels not found")
    if [norm(rows[1].cells[i].text) for i in (0, 2)] != ["chairperson", "recorder"]:
        fail("Cover chair/recorder labels not found")
    if norm(rows[-1].cells[0].text) != "subject":
        fail("Cover subject row not found")
    if [norm(c.text) for c in issues.rows[0].cells] != ["no", "description", "pic", "deadline", "remarks"]:
        fail("Expected five-column issue table")
    code_pars = [p for p in doc.paragraphs if re.match(r"^\s*Doc\.\s*Code\s*[:：]", p.text, re.I)]
    footer_dates = [p for p in doc.paragraphs if re.match(r"^\s*Date\s*[:：]", p.text, re.I)]
    if len(code_pars) != 1 or len(footer_dates) != 1:
        fail("Expected one document-code paragraph and one final Date paragraph")
    doc_code = required(data, "doc_code")
    meeting_date = format_date(required(data, "meeting_date"))
    invitees, agenda = data.get("attendees"), data.get("items")
    if not isinstance(invitees, list) or not invitees or not isinstance(agenda, list) or not agenda:
        fail("At least one attendee and issue required; use manual editing if template differs")
    set_paragraph(code_pars[0], "Doc. Code：" + doc_code)
    set_paragraph(footer_dates[0], "Date：   " + meeting_date + "   ")
    set_cell(cover.rows[0].cells[1], required(data, "meeting_time") + " " + meeting_date)
    set_cell(cover.rows[0].cells[3], required(data, "venue"))
    set_cell(cover.rows[1].cells[1], required(data, "chairperson"))
    set_cell(cover.rows[1].cells[3], required(data, "recorder"))
    set_cell(cover.rows[-1].cells[1], required(data, "subject_en") + " / " + required(data, "subject_zh"))
    first = copy.deepcopy(rows[2]._tr)
    continuation = copy.deepcopy(rows[3]._tr if len(rows) > 4 else rows[2]._tr)
    first_cell = first.tc_lst[0]
    cont_cell = continuation.tc_lst[0]
    first_merge = first_cell.tcPr.vMerge
    cont_merge = cont_cell.tcPr.vMerge
    if first_merge is not None:
        if first_merge.val != "restart":
            fail("Unsupported merged participant label")
        if cont_merge is None:
            fail("Participant table continuation merge is missing")
        cont_merge.val = "continue"
        for node in cont_cell.iter(qn("w:t")):
            node.text = ""
    subject = rows[-1]._tr
    for row in rows[2:-1]:
        cover._tbl.remove(row._tr)
    for index, attendee in enumerate(invitees):
        tr = copy.deepcopy(first if index == 0 else continuation)
        subject.addprevious(tr)
        row = _Row(tr, cover)
        if len(row.cells) != 5 or row.cells[2]._tc is not row.cells[3]._tc:
            fail("Unsupported attendee columns")
        set_cell(row.cells[1], required(attendee, "name"))
        set_cell(row.cells[2], blank_or(attendee.get("email"), "待确认") or "待确认")
        set_cell(row.cells[4], required(attendee, "organization"))
    prototypes = paragraph_prototypes(issues)
    item_row = copy.deepcopy(issues.rows[1]._tr)
    for row in list(issues.rows)[1:]:
        issues._tbl.remove(row._tr)
    for index, item in enumerate(agenda, 1):
        lines = description(item)
        tr = copy.deepcopy(item_row)
        issues._tbl.append(tr)
        row = _Row(tr, issues)
        set_cell(row.cells[0], str(index))
        pars = [prototypes.get(k) for k, _ in lines]
        set_cell_lines(row.cells[1], [s for _, s in lines], pars)
        pic = item.get("pic")
        if isinstance(pic, list):
            pic_lines = [blank_or(p).strip() for p in pic if blank_or(p).strip()] or ["待确认"]
        else:
            pic_lines = [blank_or(pic).strip() or "待确认"]
        set_cell_lines(row.cells[2], pic_lines)
        set_cell(row.cells[3], deadline(item.get("deadline")))
        set_cell(row.cells[4], blank_or(item.get("remarks")))
    expected_attachment = set_attachments(doc, data)
    output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output)
    check = Document(output)
    if len(check.tables[0].rows) != len(invitees)+3 or len(check.tables[1].rows) != len(agenda)+1:
        fail("Output row count mismatch")
    if meeting_date not in check.tables[0].rows[0].cells[1].text or not any(meeting_date in p.text for p in check.paragraphs if p.text.startswith("Date")):
        fail("Output date mismatch")
    if not any(doc_code in p.text for p in check.paragraphs if p.text.startswith("Doc.")):
        fail("Output document code mismatch")
    if len(check.sections) != len(doc.sections):
        fail("Output section count mismatch")
    output_attachments = [p.text for p in check.paragraphs if re.match(r"^\s*Attached\s*[:：]", p.text, re.I)]
    if output_attachments != [expected_attachment]:
        fail("Output attachment mismatch")
    print(f"Created {output} ({len(invitees)} attendees, {len(agenda)} issues). Review bilingual accuracy, fixed structure and pending fields before delivery.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("template", type=Path)
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    try:
        fill(args.template, json.loads(args.input.read_text(encoding="utf-8")), args.output)
    except (ValueError, KeyError, TypeError, IndexError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
