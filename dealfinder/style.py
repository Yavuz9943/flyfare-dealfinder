"""Logo und Aussehen der Kontroll-Übersicht."""

LOGO = (
    '<svg width="150" height="52" viewBox="0 0 320 110" role="img" aria-label="flyfare">'
    '<circle cx="50" cy="55" r="38" fill="var(--blue)"/>'
    '<path d="M20 74 Q44 30 80 36" fill="none" stroke="var(--on-blue)" stroke-width="5" stroke-linecap="round"/>'
    '<circle cx="82" cy="36" r="7" fill="var(--orange)"/>'
    '<text x="104" y="72" font-family="Inter, system-ui, sans-serif" font-size="50" font-weight="800" '
    'fill="var(--ink)" letter-spacing="-2.6">flyfare</text></svg>'
)

CSS = """
:root{--bg:#F7F8FA;--card:#FFFFFF;--line:#E6EAF0;--ink:#0F2A55;--muted:#5A6B85;--blue:#123E8C;--on-blue:#FFFFFF;--orange:#FF6A13;--deal:#C2410C;--good:#0F7B4F}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#0B1424;--card:#121E33;--line:#22324D;--ink:#E8EEF8;--muted:#9BAAC2;--blue:#3B74D9;--on-blue:#FFFFFF;--orange:#FF8A3D;--deal:#FF9A5C;--good:#4CC38A}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Inter,system-ui,-apple-system,Segoe UI,sans-serif}
.wrap{max-width:1100px;margin:0 auto;padding:28px 16px 64px}
header{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap}
h1{font-size:28px;letter-spacing:-.02em;margin:24px 0 4px}
h2{font-size:20px;letter-spacing:-.01em;margin:36px 0 12px}
.muted{color:var(--muted)}
.demo{background:#FFF4E5;color:#7A3A00;border:1px solid #F5C98F;padding:10px 14px;border-radius:12px;font-weight:600}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin-top:16px}
.stat{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px 16px}
.stat b{display:block;font-size:26px;letter-spacing:-.02em}
.deals{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}
.deal{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px;display:flex;flex-direction:column;gap:8px}
.tags{display:flex;gap:6px;flex-wrap:wrap}
.tag{font-size:12px;font-weight:700;padding:3px 9px;border-radius:999px;border:1px solid var(--line);color:var(--muted)}
.tag.t0{background:var(--deal);border-color:var(--deal);color:#fff}
.tag.t1{background:var(--orange);border-color:var(--orange);color:#fff}
.tag.t2{background:var(--blue);border-color:var(--blue);color:#fff}
.msg{width:100%;font:13px/1.4 ui-monospace,Consolas,monospace;border:1px solid var(--line);border-radius:10px;padding:8px;background:var(--bg);color:var(--ink);resize:vertical}
.tag.hot{color:var(--good);border-color:var(--good)}
.deal .route{font-size:20px;font-weight:800;letter-spacing:-.02em;color:var(--blue)}
.deal .price{font-size:28px;font-weight:800;letter-spacing:-.02em}
.deal .price s{font-size:16px;font-weight:500;color:var(--muted);margin-left:6px}
.badge{align-self:flex-start;background:var(--orange);color:#0B1F42;font-weight:800;font-size:14px;padding:4px 10px;border-radius:999px}
.btn{display:inline-block;margin-top:6px;background:var(--blue);color:#fff;text-decoration:none;font-weight:700;padding:10px 14px;border-radius:10px;align-self:flex-start}
.btn:hover{filter:brightness(1.1)}
.small{font-size:14px}
.tbl{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:16px}
table{border-collapse:collapse;width:100%;min-width:720px;font-size:14px}
th,td{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);white-space:nowrap}
th{color:var(--muted);font-weight:600}
td.num{text-align:right;font-variant-numeric:tabular-nums}
tr:last-child td{border-bottom:0}
.low{color:var(--good);font-weight:700}
.empty{background:var(--card);border:1px dashed var(--line);border-radius:16px;padding:24px;text-align:center}
a{color:var(--blue)}
"""
