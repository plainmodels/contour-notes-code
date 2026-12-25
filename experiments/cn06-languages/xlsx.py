"""Minimal XLSX reader (stdlib only: zipfile + xml.etree). rows(path) -> list of lists of cell values (str or float),
first sheet only, shared strings resolved, empty cells as None. Enough for the Census of India C-16 tables."""
import re, zipfile
import xml.etree.ElementTree as ET
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
def _col(ref):
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group(0): n = n * 26 + ord(ch) - 64
    return n - 1
def rows(path, sheet="xl/worksheets/sheet1.xml"):
    z = zipfile.ZipFile(path)
    ss = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
            ss.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
    out = []
    for r in ET.fromstring(z.read(sheet)).find("m:sheetData", NS).findall("m:row", NS):
        vals = {}
        for c in r.findall("m:c", NS):
            v = c.find("m:v", NS); t = c.get("t")
            if t == "inlineStr":
                x = "".join(e.text or "" for e in c.iter("{%s}t" % NS["m"]))
            elif v is None: continue
            elif t == "s": x = ss[int(v.text)]
            elif t in ("str", "b", "e"): x = v.text
            else:
                try: x = float(v.text)
                except ValueError: x = v.text
            vals[_col(c.get("r"))] = x
        if vals: out.append([vals.get(i) for i in range(max(vals) + 1)])
    return out
