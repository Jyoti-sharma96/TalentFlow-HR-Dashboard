"""SQL views se 2-page HTML dashboard banao.
Page 1: Executive Attrition & Cost Overview
Page 2: Recruitment Bottleneck & Compa-Ratio Matrix
(Power BI .pbix Linux par nahi banta — docs/powerbi-guide.md mein DAX + steps hain.)
"""
import sqlite3
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
con = sqlite3.connect(ROOT / "talentflow.db")
q = lambda sql: pd.read_sql(sql, con)

CSS = """
*{box-sizing:border-box;font-family:'Segoe UI',Arial,sans-serif}
body{margin:0;background:#0f1b2d;color:#e8eef6;padding:28px 36px}
h1{margin:0 0 4px;font-size:30px} .sub{color:#9db4cc;margin-bottom:22px}
.cards{display:flex;gap:16px;margin-bottom:24px}
.card{flex:1;background:#1a2c44;border-radius:14px;padding:18px 20px;border-top:4px solid #f2b138}
.card .v{font-size:34px;font-weight:700} .card .l{color:#9db4cc;font-size:13px;margin-top:4px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.panel{background:#1a2c44;border-radius:14px;padding:18px 20px}
.panel h2{margin:0 0 14px;font-size:17px;color:#f2b138}
.row{display:flex;align-items:center;gap:10px;margin:8px 0;font-size:13px}
.row .name{width:210px;color:#c9d8ea}
.bar{flex:1;background:#0f1b2d;border-radius:6px;height:20px;overflow:hidden}
.bar i{display:block;height:100%;background:linear-gradient(90deg,#2e86de,#54c8e8);border-radius:6px}
.bar.red i{background:linear-gradient(90deg,#d64545,#f28b38)}
.row .val{width:110px;text-align:right;font-weight:600}
.note{background:#243a57;border-left:4px solid #f2b138;border-radius:8px;padding:14px 18px;margin-top:18px;font-size:14px;line-height:1.55}
"""

def bars(df, name_col, val_col, fmt="{:.1f}%", red=False, scale=None):
    mx = scale or df[val_col].max()
    out = ""
    for _, r in df.iterrows():
        w = 100 * r[val_col] / mx if mx else 0
        out += (f'<div class="row"><div class="name">{r[name_col]}</div>'
                f'<div class="bar{" red" if red else ""}"><i style="width:{w:.1f}%"></i></div>'
                f'<div class="val">{fmt.format(r[val_col])}</div></div>')
    return out

def page(title, sub, cards, panels, note):
    card_html = "".join(f'<div class="card"><div class="v">{v}</div><div class="l">{l}</div></div>'
                        for v, l in cards)
    panel_html = "".join(f'<div class="panel"><h2>{h}</h2>{b}</div>' for h, b in panels)
    return (f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{title}</title>"
            f"<style>{CSS}</style></head><body><h1>{title}</h1><div class='sub'>{sub}</div>"
            f"<div class='cards'>{card_html}</div><div class='grid'>{panel_html}</div>"
            f"<div class='note'>{note}</div></body></html>")

# ---- Page 1: Attrition ----
dept = q("SELECT * FROM v_attrition_cost ORDER BY attrition_rate_pct DESC")
role = q("""SELECT job_role, ROUND(100.0*AVG(attrition='Yes'),1) rate, COUNT(*) n
            FROM dim_employees GROUP BY job_role ORDER BY rate DESC""")
overtime = q("""SELECT overtime, ROUND(100.0*AVG(attrition='Yes'),1) rate
                FROM dim_employees GROUP BY overtime ORDER BY rate DESC""")
total_cost = q("SELECT SUM(attrition_cost) c FROM fact_attrition").c[0]
p1 = page(
    "TalentFlow — Executive Attrition & Cost Overview",
    "Asli IBM HR Attrition data (1,470 employees) · Attrition cost = annual salary × 0.5",
    [("1,470", "Total employees"), ("237", "Employees left"),
     ("16.1%", "Overall attrition rate"), (f"${total_cost/1e6:.2f}M", "Total attrition cost")],
    [("Attrition rate by department (%)", bars(dept, "department", "attrition_rate_pct", red=True)),
     ("Attrition cost by department ($)",
      bars(dept.assign(cost_m=dept.attrition_cost/1e6), "department", "cost_m", fmt="${:.2f}M")),
     ("Attrition rate by job role (%)", bars(role, "job_role", "rate", red=True)),
     ("Overtime vs attrition (%)",
      bars(overtime.assign(label="Overtime: " + overtime.overtime), "label", "rate", red=True))],
    "<b>Insight:</b> Sales mein attrition sabse zyada hai (20.6%) aur Sales Representative "
    "role mein 39.8% — har 5 mein se 2 log chale jaate hain. Overtime karne walon ka attrition "
    "30.5% hai, bina overtime walon ka sirf 10.4% — lagbhag 3 guna. Jo log gaye unki median "
    "monthly income $3,202 thi, rukne walon ki $5,204. <b>Action:</b> Sales Rep pay-band review + "
    "overtime cap se sabse bada cost bachega.")
(ROOT/"dashboard"/"page1-attrition.html").write_text(p1)

# ---- Page 2: Funnel + Compa ----
conv = q("SELECT * FROM v_stage_conversion ORDER BY stage_order")
med = q("SELECT * FROM v_median_stage_days")
med = med.set_index("stage_gap").reindex(
    ["Applied -> Screening","Screening -> Interview","Interview -> Offer",
     "Offer -> Hired","Applied -> Hired (total)"]).reset_index()
compa = q("SELECT * FROM v_compa_matrix")
order = ["Below 0.80 (well below market)","0.80-0.90 (below market)","0.90-1.00 (near market)",
         "1.00-1.10 (at/above market)","Above 1.10 (above market)"]
compa = compa.set_index("compa_band").reindex(order).reset_index()
src = q("SELECT * FROM v_source_yield ORDER BY hire_rate_pct DESC")
p2 = page(
    "TalentFlow — Recruitment Bottleneck & Compa-Ratio Matrix",
    "ATS funnel: 5,000 applications (synthetic log) · Compa-ratio: IBM employees, role+level median ke against",
    [("5,000", "Applications"), ("749", "Hires (15.0%)"),
     ("37 days", "Median time-to-hire"), ("51.9%", "Interview conversion — bottleneck")],
    [("Funnel: candidates per stage",
      bars(conv, "stage", "candidates", fmt="{:,.0f}")),
     ("Median days per stage", bars(med, "stage_gap", "median_days", fmt="{:.0f} days")),
     ("Attrition rate by compa-ratio band (%)",
      bars(compa, "compa_band", "attrition_rate_pct", red=True)),
     ("Hire rate by source (%)", bars(src, "source", "hire_rate_pct"))],
    "<b>Insight:</b> Sabse tang stage Interview hai — screening pass karne walon mein se sirf "
    "51.9% interview clear karte hain, aur wahan median 10 din lagte hain. Compa-ratio 0.80 se "
    "neeche walon ka attrition 21.9% hai, market ke paas walon ka 14.6%. Referral se hire rate "
    "31.1% hai, Agency se sirf 4.6% — referral program badhao, agency spend ghatao. "
    "<b>Action:</b> Interview panel capacity + structured scorecard, aur below-0.85 compa walon ki pay correction.")
(ROOT/"dashboard"/"page2-funnel-compa.html").write_text(p2)

(ROOT/"dashboard"/"index.html").write_text(
    "<!DOCTYPE html><html><head><meta charset='utf-8'><title>TalentFlow Dashboard</title>"
    f"<style>{CSS}</style></head><body><h1>TalentFlow Dashboard</h1>"
    "<div class='sub'>HR Funnel & Attrition Analytics</div>"
    "<div class='panel'><h2>Pages</h2>"
    "<p><a style='color:#54c8e8' href='page1-attrition.html'>Page 1 — Executive Attrition & Cost Overview</a></p>"
    "<p><a style='color:#54c8e8' href='page2-funnel-compa.html'>Page 2 — Recruitment Bottleneck & Compa-Ratio Matrix</a></p>"
    "</div></body></html>")
print("dashboard pages ready")
