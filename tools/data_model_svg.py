"""docs/data-model.svg: the 'before' half is kept as it is; the 'after' half is rebuilt from the compact json that
star_diagram.py writes. usage: python tools/data_model_svg.py <compact.json>"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
old = (ROOT / "docs" / "data-model.svg").read_text(encoding="utf-8").split("\n")
d = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
r = d["rows"]
i_after = next(i for i, l in enumerate(old) if l.lstrip().startswith("<text") and "After: the Semantic layer" in l)
head = old[:i_after]
TOP, Y0 = 520, 100                      # the nested drawing starts at y 520 and its own y 100 (below its title)
w_in = 920
h_in = round((d["h"] - Y0) * w_in / d["w"])
H = TOP + h_in + 50
aria_before = re.search(r'aria-label="(.*?)"', head[0]).group(1)
aria_before = aria_before[:aria_before.index(" After:")]
aria = aria_before + " After: " + d["label"] + "."
head[0] = re.sub(r'viewBox="0 0 1000 853" width="1000" height="853"', f'viewBox="0 0 1000 {H}" width="1000" height="{H}"', head[0])
head[0] = re.sub(r'aria-label=".*?"', lambda m: f'aria-label="{html.escape(aria, quote=True)}"', head[0], count=1)
out = "\n".join(head).replace('<rect width="1000" height="853" rx="22"', f'<rect width="1000" height="{H}" rx="22"')
out = re.sub(r"The same 2,098,633 order lines\. [^<]*",
             f"The same {r['Sales']} order lines. One flat table of 41 columns becomes {d['tables']} tables: two facts, a header, a bridge, {d['dims']} dimensions and the measures.", out)
out += "\n" + '  <text x="40" y="507" class="layer" style="fill:#0F172A">After: the Semantic layer, a normalized model, auto date/time off</text>\n'
out += (f'  <svg x="40" y="{TOP}" width="{w_in}" height="{h_in}" viewBox="0 {Y0} {d["w"]} {d["h"] - Y0}">'
        f'<style>text {{ font-family: "Segoe UI", -apple-system, Helvetica, Arial, sans-serif; }}</style>{d["body"]}</svg>\n')
out += (f'  <text x="40" y="{H - 22}" class="where">blue facts and header · teal dimensions · dashed outline bridge · purple measures · one to many, single direction · dashed line inactive</text>'
        + chr(10) + '</svg>' + chr(10))
(ROOT / "docs" / "data-model.svg").write_text(out, encoding="utf-8")
print("wrote data-model.svg", H, len(out))
