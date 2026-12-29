import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

st.set_page_config(page_title="B2B Benefit Simulator: bAV vs. AVD vs. ETF", layout="wide")

# --- LANGUAGE SELECTOR ---
lang = st.sidebar.radio("Sprache / Language", ["Deutsch 🇩🇪", "English 🇬🇧"], horizontal=True)
is_de = "Deutsch" in lang

# --- TEXT DICTIONARY ---
txt = {
    "title": "B2B Vorsorge-Simulator: bAV vs. AVD vs. ETF 📈" if is_de else "B2B Benefit Simulator: bAV vs. AVD vs. ETF 📈",
    "subtitle": "Vergleich für Arbeitnehmer auf Basis identischer Netto-Eigenleistung" if is_de else "Employee comparison based on equal out-of-pocket net budget",
    "hr_section": "🏢 HR-Unternehmenseinstellungen (bAV)" if is_de else "🏢 HR Company Settings (bAV)",
    "company_name": "Unternehmensname (Demo)" if is_de else "Company Name (Demo)",
    "bav_match": "Arbeitgeberzuschuss bAV (%)" if is_de else "Employer bAV Match (%)",
    "bav_match_help": "Gesetzliches Minimum: 15 % bei Sozialversicherungsersparnis" if is_de else "Statutory minimum in Germany is 15% when saving social security",
    "emp_section": "👤 Mitarbeiter-Parameter" if is_de else "👤 Employee Parameters",
    "net_budget": "Monatliches Netto-Sparbudget (€)" if is_de else "Monthly Net Out-of-Pocket Budget (€)",
    "net_budget_help": "So viel weniger Netto hast du tatsächlich auf dem Konto" if is_de else "Actual cash leaving your net paycheck each month",
    "years": "Anlagehorizont bis Rente (Jahre)" if is_de else "Years Until Retirement",
    "return": "Erwartete jährliche Rendite (%)" if is_de else "Expected Annual Return (%)",
    "children": "Kindergeldberechtigte Kinder" if is_de else "Eligible Children (Kinderzulage)",
    "tax_section": "⚖️ Steuer- & Abgabenannahmen" if is_de else "⚖️ Tax & Social Security Assumptions",
    "work_tax_save": "Steuer-/SV-Ersparnis bAV heute (%)" if is_de else "bAV Tax + Social Sec. Savings Today (%)",
    "work_tax_help": "Typisch 35 %–48 % Ersparnis durch Entgeltumwandlung (Brutto)" if is_de else "Typically 35%–48% saved via gross salary conversion (Entgeltumwandlung)",
    "retire_tax": "Steuersatz im Ruhestand (%)" if is_de else "Income Tax Rate in Retirement (%)",
    "bav_kvdr": "KV/PV-Beitrag im Ruhestand (bAV ~18 %)" if is_de else "Include Health/Care Ins. on bAV Payout (~18%)",
    "inf_check": "Inflation berücksichtigen (Heutige Kaufkraft)" if is_de else "Adjust for Inflation (Today's Purchasing Power)",
    "inf_rate": "Erwartete jährliche Inflation (%)" if is_de else "Expected Annual Inflation (%)",
    "bav_card": "🏢 Betriebliche Altersvorsorge (bAV)" if is_de else "🏢 Company Pension (bAV)",
    "avd_card": "🏛️ Altersvorsorgedepot (AVD 2027)" if is_de else "🏛️ Altersvorsorgedepot (AVD 2027)",
    "etf_card": "📊 Privates ETF-Depot (Normal)" if is_de else "📊 Normal Private ETF Depot",
    "gross_end": "Brutto-Endkapital" if is_de else "Gross Final Balance",
    "net_end": "Geschätztes Netto im Alter" if is_de else "Estimated Net at Retirement",
    "monthly_in": "Monatlicher Zufluss ins Depot:" if is_de else "Total Monthly Flow Into Plan:",
    "own_net_tot": "Eigener Netto-Einsatz gesamt:" if is_de else "Total Net Out-of-Pocket:",
    "chart_title": "Vermögensentwicklung im Vergleich (Brutto)" if is_de else "Projected Portfolio Growth Comparison (Gross)",
    "x_axis": "Jahre" if is_de else "Years",
    "y_axis": "Kapital (€)" if is_de else "Balance (€)",
    "disclaimer": "Hinweis: Unverbindliche Modellrechnung zu Informationszwecken (keine Anlage- oder Steuerberatung). Alle Berechnungen erfolgen lokal." if is_de else "Disclaimer: Illustrative mathematical simulation for educational HR benefit comparison only (not financial or tax advice)."
}

# --- 1. SIDEBAR CONTROLS ---
st.sidebar.header(txt["hr_section"])
company_name = st.sidebar.text_input(txt["company_name"], value="Hamburg Tech GmbH")
bav_match_pct = st.sidebar.slider(txt["bav_match"], 15, 100, 20, 5, help=txt["bav_match_help"])

st.sidebar.markdown("---")
st.sidebar.header(txt["emp_section"])
net_monthly_budget = st.sidebar.number_input(txt["net_budget"], min_value=25, max_value=2000, value=150, step=25, help=txt["net_budget_help"])
years = st.sidebar.slider(txt["years"], 5, 45, 32, 1)
annual_return = st.sidebar.slider(txt["return"], 2.0, 12.0, 8.0, 0.5)
num_children = st.sidebar.number_input(txt["children"], min_value=0, max_value=10, value=0, step=1)

st.sidebar.markdown("---")
st.sidebar.header(txt["tax_section"])
bav_tax_savings_pct = st.sidebar.slider(txt["work_tax_save"], 20, 55, 42, 1, help=txt["work_tax_help"])
retirement_tax_rate = st.sidebar.slider(txt["retire_tax"], 0, 42, 20, 1)
include_kvdr = st.sidebar.checkbox(txt["bav_kvdr"], value=True)

adjust_inflation = st.sidebar.checkbox(txt["inf_check"], value=False)
inflation_rate = st.sidebar.slider(txt["inf_rate"], 0.5, 5.0, 2.5, 0.1) if adjust_inflation else 0.0

# --- HEADER ---
st.title(f"{company_name} — {txt['title']}")
st.caption(f"{txt['subtitle']}: **€{net_monthly_budget:,.2f} / Monat**")

# --- 2. MONTHLY FLOWS FOR EQUAL NET BUDGET (€net_monthly_budget) ---
# A) bAV (Entgeltumwandlung): Net sacrifice = Gross sacrifice * (1 - tax_savings)
# Therefore, Gross sacrifice = Net budget / (1 - tax_savings)
bav_gross_employee = net_monthly_budget / (1 - (bav_tax_savings_pct / 100))
bav_employer_bonus = bav_gross_employee * (bav_match_pct / 100)
bav_total_monthly = bav_gross_employee + bav_employer_bonus

# B) AVD (2027): Paid from net income + Annual Gov Subsidy (Zulage)
avd_monthly_own = net_monthly_budget
annual_avd_own = avd_monthly_own * 12
if annual_avd_own < 120:
    avd_annual_subsidy = 0.0
else:
    part1 = min(annual_avd_own, 360.0) * 0.50
    part2 = max(0.0, min(annual_avd_own, 1800.0) - 360.0) * 0.25
    kinderzulage = min(annual_avd_own, 300.0 * num_children)
    avd_annual_subsidy = part1 + part2 + kinderzulage

# C) Normal ETF: Paid from net income
etf_monthly_own = net_monthly_budget

# --- 3. COMPOUNDING SIMULATION ---
if adjust_inflation:
    eff_return = ((1 + annual_return / 100) / (1 + inflation_rate / 100) - 1) * 100
else:
    eff_return = annual_return

monthly_rate = (eff_return / 100) / 12
total_months = years * 12

bav_bal, avd_bal, etf_bal = 0.0, 0.0, 0.0
bav_hist, avd_hist, etf_hist, net_hist = [0.0], [0.0], [0.0], [0.0]
total_net_spent = 0.0

for month in range(1, total_months + 1):
    total_net_spent += net_monthly_budget
    
    # bAV compounds tax-free during accumulation
    bav_bal = (bav_bal + bav_total_monthly) * (1 + monthly_rate)
    
    # AVD compounds tax-free + receives annual state subsidy
    avd_bal = (avd_bal + avd_monthly_own) * (1 + monthly_rate)
    if month % 12 == 0:
        avd_bal += avd_annual_subsidy
        
    # Normal ETF
    etf_bal = (etf_bal + etf_monthly_own) * (1 + monthly_rate)
    
    if month % 12 == 0:
        bav_hist.append(bav_bal)
        avd_hist.append(avd_bal)
        etf_hist.append(etf_bal)
        net_hist.append(total_net_spent)

# --- 4. ESTIMATED NET PAYOUT AT RETIREMENT ---
# bAV: Deferred personal tax + optional ~18% KVdR health/care insurance
bav_deduction_rate = (retirement_tax_rate / 100) + (0.18 if include_kvdr else 0.0)
bav_net = bav_bal * max(0.0, 1 - bav_deduction_rate)

# AVD: Deferred personal tax (no KVdR health insurance on private AVD)
avd_net = avd_bal * (1 - (retirement_tax_rate / 100))

# Normal ETF: 30% Teilfreistellung + €1,000 allowance + 26.375% Abgeltungsteuer on profit
etf_profit = max(0.0, etf_bal - total_net_spent)
etf_taxable = max(0.0, (etf_profit * 0.70) - 1000.0)
etf_net = etf_bal - (etf_taxable * 0.26375)

# --- 5. THREE-COLUMN COMPARISON CARDS ---
c1, c2, c3 = st.columns(3)

with c1:
    st.subheader(txt["bav_card"])
    st.metric(txt["gross_end"], f"€{bav_bal:,.0f}")
    st.metric(txt["net_end"], f"€{bav_net:,.0f}")
    st.caption(f"{txt['monthly_in']} **€{bav_total_monthly:,.2f}** (€{bav_gross_employee:,.0f} Brutto + €{bav_employer_bonus:,.0f} AG)")

with c2:
    st.subheader(txt["avd_card"])
    st.metric(txt["gross_end"], f"€{avd_bal:,.0f}")
    st.metric(txt["net_end"], f"€{avd_net:,.0f}")
    st.caption(f"{txt['monthly_in']} **€{avd_monthly_own + (avd_annual_subsidy/12):,.2f}** (€{avd_monthly_own:,.0f} + €{avd_annual_subsidy/12:,.2f} Zulage)")

with c3:
    st.subheader(txt["etf_card"])
    st.metric(txt["gross_end"], f"€{etf_bal:,.0f}")
    st.metric(txt["net_end"], f"€{etf_net:,.0f}")
    st.caption(f"{txt['monthly_in']} **€{etf_monthly_own:,.2f}** ({txt['own_net_tot']} €{total_net_spent:,.0f})")

st.markdown("---")

# --- 6. UNIFIED COMPARISON CHART ---
fig, ax = plt.subplots(figsize=(10, 4.3))
years_range = list(range(0, years + 1))

ax.plot(years_range, bav_hist, label="bAV (Company Pension + Match)", color="#7c3aed", linewidth=2.5)
ax.plot(years_range, avd_hist, label="AVD (2027 Gov. Subsidized)", color="#16a34a", linewidth=2.5)
ax.plot(years_range, etf_hist, label="Normal Private ETF", color="#2563eb", linewidth=2.5)
ax.plot(years_range, net_hist, label="Your Net Out-of-Pocket Cash", color="#f97316", linestyle="--", linewidth=1.8)

def euro_formatter(x, pos):
    if x >= 1_000_000:
        return f"€{x / 1_000_000:.1f}M"
    elif x >= 1_000:
        return f"€{x / 1_000:.0f}k"
    return f"€{x:.0f}"

ax.yaxis.set_major_formatter(ticker.FuncFormatter(euro_formatter))
ax.set_title(txt["chart_title"])
ax.set_xlabel(txt["x_axis"])
ax.set_ylabel(txt["y_axis"])
ax.grid(True, linestyle=":", alpha=0.6)
ax.legend(loc="upper left")

st.pyplot(fig)
st.caption(txt["disclaimer"])
