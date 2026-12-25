# tools

Generators for the fixed report's model, report pages, docs and diagrams. Run them from the repo root after the notebook (`output/` and `output/numbers.json` must be current); they read `config/client.yaml`, `powerbi/*.md`, `powerbi/03-measures.dax` and `output/`, and they never touch `powerbi/before/`.
Model: `python tools/gen_pq_doc.py`, `python tools/gen_model_doc.py`, then `python tools/model22.py` (the TMDL, `powerbi/sales-after.SemanticModel`; `spec22.py` is the one description of the model's tables). Report: `python tools/report_v2.py` (`powerbi/sales-after.Report`, needs Chrome and the powerbi-kit plugin paths set at the top of the file), then `python tools/gen_pages_doc.py`.
Diagrams: `python tools/star_diagram.py docs/star-schema.drawio.svg tools/compact.json`, then `python tools/data_model_svg.py tools/compact.json`; check the first with the omar-drawio `check.py`.
