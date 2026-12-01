"""Write a read-only Markdown copy of an estimator workbook.

Usage: python3 xlsx_to_md.py <workbook.xlsx> <output.md>

The workbook stays the thing you edit. The Markdown copy exists so the numbers
can be read on GitHub and so changes show up in a diff. It reads the values
Excel last calculated, so open and save the workbook in Excel (or rebuild it
with the build script) before running this.
"""
import sys

import openpyxl


def fmt(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return str(v)
    if isinstance(v, float):
        if v == int(v):
            return fmt(int(v))
        return f"{v:.4f}".rstrip("0") if abs(v) < 1 else f"{v:,.2f}"
    if isinstance(v, int):
        if 1990 <= v <= 2040:  # almost always a model year, so no thousands comma
            return str(v)
        return f"{v:,}" if abs(v) >= 1000 else str(v)
    return str(v).replace("\n", " ").replace("|", "\\|").strip()


def cell_md(c, v):
    text = fmt(v.value)
    link = c.hyperlink
    if text and link is not None and link.target and link.target.startswith("http"):
        return f"[{text}]({link.target})"
    return text


def sheet_md(ws, wv):
    out = [f"## {ws.title}", ""]
    in_table = False
    for row, vals in zip(ws.iter_rows(), wv.iter_rows()):
        cells = [cell_md(c, v) for c, v in zip(row, vals)]
        while cells and not cells[-1]:
            cells.pop()
        filled = [x for x in cells if x]
        if not filled:
            if in_table:
                out.append("")
            in_table = False
            continue
        if filled == ["Back to Summary"]:
            continue
        if in_table:
            cells += [""] * (width - len(cells))
            out.append("| " + " | ".join(cells[:width]) + " |")
            continue
        all_text = all(isinstance(v.value, str) for v in vals if v.value is not None)
        if len(filled) >= 3 and all_text and len(filled) == len(cells):
            width = len(cells)
            out += ["| " + " | ".join(cells) + " |", "|" + " --- |" * width]
            in_table = True
        elif len(filled) == 1:
            text = filled[0]
            if vals[0].row == 1:
                out += [f"**{text}**", ""]
            elif text.split(":")[0].split("(")[0].isupper():
                if out[-1]:
                    out.append("")
                out += [f"### {text}", ""]
            else:
                out += [text, ""]
        else:
            label = filled[0].rstrip(":")
            out.append(f"- **{label}:** " + " · ".join(filled[1:]))
    return out


def main(src, dst):
    wb = openpyxl.load_workbook(src)
    wd = openpyxl.load_workbook(src, data_only=True)
    name = src.replace("\\", "/").split("/")[-1]
    lines = [
        f"# {name[:-5]}",
        "",
        f"Read-only copy of `{name}`, made with `source/xlsx_to_md.py`. "
        "Edit the workbook, not this file.",
        "",
    ]
    for ws in wb.worksheets:
        lines += sheet_md(ws, wd[ws.title]) + [""]
    text = "\n".join(lines)
    while "\n\n\n" in text:
        text = text.replace("\n\n\n", "\n\n")
    with open(dst, "w") as f:
        f.write(text.rstrip() + "\n")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
