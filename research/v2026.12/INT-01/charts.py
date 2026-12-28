"""Standalone figures consuming the selected integrated metric history."""
from tools.charting import Figure, COLORS


def draw_charts(out,specs,history):
    m={(r["metric_id"],r["year"]):r for r in history}
    years=list(range(2019,2027))
    dates=[f"{y}-01-01" for y in years]
    def vals(k,field="value",base=0):
        return [float(m[k,y][field])+base if m[k,y][field]!="" else None for y in years]
    def s(k,label,c,field="value",base=0):
        return label,vals(k,field,base),COLORS[c]
    def idx(k,label,c,base=2019):
        return s(k,label,c,f"from_{base}",100)
    def bar(k,label,c,field="value",year=2026):
        return label,float(m[k,year][field]),COLORS[c]
    pc=lambda v:f"{v:.1f}%"
    pct=lambda v:f"{v:+.1f}%"
    fv=lambda v:f"{v:.1f}"
    f=Figure("Real output and productivity expanded faster than work hours",
             "US annual Q3 anchors · 2019–2026 · each series rebased Q3 2019=100",
             ["Sources: CH-01 BEA NIPA (Dec 23 2026), BLS nonfarm business productivity (Dec 8 2026); exact rows in INT-01 metric_history.",
              "All indices rebase each series separately; GDP economy-wide, output/hour and hours nonfarm business; not an accounting identity.",
              "Real hourly compensation includes benefits; not average wages or household median income. Latest Q3 values as frozen."])
    f.line(0,"Aggregate real production and work inputs",dates,[idx("real_gdp","Real GDP",1),idx("productivity","Output per hour",0),idx("hours","Hours worked",2)],"Index Q3 2019=100",fmt=fv,freq="annual")
    f.line(1,"Per-resident output and nonfarm business compensation",dates,[idx("real_gdp_pc","Real GDP per resident",1),idx("real_comp","Real hourly compensation",0),idx("labor_share_index","Labor share index",2)],"Index Q3 2019=100",fmt=fv,freq="annual")
    f.save(out/"01_output_labor.svg")

    f=Figure("Student inflows fell while the existing OPT stock grew",
             "US education and immigration measures · AY/FY ending year, 2019–2026",
             ["Sources: CH-02 IIE Open Doors, USCIS H-1B electronic registration, DOL OFLC PERM fiscal statistics.",
              "Panel A: academic year ending June, international students/persons. Panel B: fiscal year ending September, registrations/applications.",
              "These are separate aggregate stages, not linked cohorts, transition probabilities or visa approvals. Missing observations break lines."])
    f.line(0,"International education inflows versus existing enrollment / OPT",dates,[s("od_new","New enrollment",1),s("od_grad","Graduate enrollment",2),s("od_opt","OPT",0)],"Thousand persons, academic year",zero=True,fmt=fv,freq="annual")
    f.line(1,"Employer petition pipeline indicators",dates,[s("hcap_eligible","H-1B eligible registrations",1),s("perm_receipts","PERM receipts",2),s("perm_certifications","PERM certifications",0)],"Thousand registrations or applications; distinct universes",zero=True,fmt=fv,freq="annual")
    f.save(out/"02_talent_pipeline.svg")

    f=Figure("Investment and payroll employment diverged by sector",
             "US Q3 investment, November payrolls and Jan–Sep issuer cash flows · matched windows",
             ["Sources: CH-03 BLS CES/JOLTS December 2026 vintage; CH-07 BEA real fixed investment; SEC issuer filings.",
              "Panel A separately rebases Q3 investment and November payrolls to 2022=100; dates differ, so no estimated causal relationship.",
              "Panel B cash PP&E and operating cash flow are global consolidated Jan–Sep amounts, not US GDP investment."])
    f.line(0,"Domestic real investment vs selected payroll populations",dates[3:],[(l,v[3:],c) for l,v,c in [idx("nonres_investment","Nonresidential investment",1,2022),idx("info_equipment","Information equipment & software",0,2022),idx("payroll","Total nonfarm payrolls",5,2022),idx("information","Information payrolls",2,2022),idx("systems_design","Computer systems design",4,2022)]],"Index: each measure's 2022 matched window=100",fmt=fv,freq="annual")
    f.line(1,"Four firms: Amazon, Alphabet, Meta, Microsoft",dates,[s("four_capex","Global cash PP&E",1),s("four_ocf","Global operating cash flow",0)],"Nominal USD billion, Jan–Sep",zero=True,fmt=fv,freq="annual")
    f.save(out/"03_capital_payroll.svg")

    f=Figure("Housing costs and purchasing power have different trajectories",
             "US matched September / November / completed calendar-year anchors · 2019–2026",
             ["Sources: CH-04 BEA/Census income, CH-05 FHFA/BLS/Freddie Mac; CH-03 earnings and CPI-U.",
              "Panel A separate levels rebased 2019=100: September house prices, November rent/CPI/hourly earnings, CY median real income.",
              "Panel B hypothetical fixed USD 400,000 home, 20% down, 30-year fixed; principal+interest only. Not median borrower costs."])
    f.line(0,"House prices, rent, CPI, nominal earnings and real median income",dates,[idx("house_hpi","FHFA house prices",1),idx("rent_cpi","Occupied rent CPI",2),idx("cpi","All-item CPI",4),idx("ahe","Nominal hourly earnings",0),idx("median_income","Real median income (CY)",5)],"Index: each measure's 2019 window=100",fmt=fv,freq="annual")
    f.line(1,"Monthly principal and interest at selected November rate",dates,[s("mortgage_payment","Fixed-home P&I",1)],"USD per month",zero=True,fmt=lambda v:f"${v:,.0f}",freq="annual")
    f.save(out/"04_households_housing.svg")

    f=Figure("Electricity demand and import composition point to physical investment",
             "Jan–Oct matched 2026 versus 2025 · US sales volumes, nominal and real import flows",
             ["Sources: CH-08 EIA Electric Power Monthly vintage Dec 2026; CH-09 Census/BEA end-use imports, Dec 2026.",
              "All bars are percent changes over matched Jan–Oct windows. Sales measure delivered retail electricity, not data-center use alone.",
              "Nominal Census capital/consumer/industrial totals are distinct from chained real capital imports; real categories not additive."])
    f.bar(0,"Retail electricity sales, TWh (volume)",[bar(k,l,c,"yoy") for k,l,c in [
        ("electricity_total","All sectors",4),("electricity_com","Commercial",1),("electricity_res","Residential",0),("electricity_ind","Industrial",2)]],"Percent change",fmt=pct)
    f.bar(1,"Census goods imports (matched Jan–Oct)",[bar(k,l,c,"yoy") for k,l,c in [
        ("cap_imports","Capital goods · nominal",1),("real_cap_imports","Capital goods · real",0),("consumer_imports","Consumer goods · nominal",2),("industrial_imports","Industrial supplies · nominal",2)]],"Percent change",fmt=pct)
    f.save(out/"05_resources_trade.svg")

    f=Figure("More expensive market funding meets a growing fiscal burden",
             "US November rates and federal fiscal year ending September · 2019–2026",
             ["Sources: CH-10 Fed H.15, CH-05 Freddie Mac PMMS, CH-11 Treasury MTS, CH-01 BEA GDP.",
              "Market yields differ from average interest on outstanding debt; deficits/receipts are fiscal-year flows.",
              "Federal net interest / receipts is a budget ratio, not an interest rate. Debt/GDP uses matched four-quarter nominal output."])
    f.line(0,"Nominal and real market borrowing benchmarks",dates,[s("fedfunds","Effective federal funds",0),s("yield10","10-year nominal",1),s("yield_real","10-year real",2),s("mortgage","30-year PMMS",4)],"Percent, November monthly or selected weekly rate",zero=True,fmt=pc,freq="annual")
    f.line(1,"Federal fiscal flow burden",dates,[s("deficit_gdp","Deficit / FY GDP",1),s("interest_receipts","Net interest / receipts",2)],"Percent, fiscal year",zero=True,fmt=pc,freq="annual")
    f.save(out/"06_rates_fiscal.svg")

    f=Figure("Rising aggregate equity valuations alongside net external liabilities",
             "US Q3 end-period stocks, 2019–2026 · nominal or scaled to annualized GDP",
             ["Sources: CH-12 Federal Reserve Financial Accounts & BEA international investment position, Dec 2026; CH-01 BEA GDP.",
              "Domestic corporate equity liabilities are a market-value stock; not GDP, equity issuance or a market index.",
              "NIIP = external assets less liabilities. Stocks/GDP use annualized same-quarter GDP; not flows or a debt-service ratio."])
    f.line(0,"Corporate equity liability market value",dates,[s("equity_value","Domestic corporate equity",1)],"Nominal USD trillion, end Q3",zero=True,fmt=lambda v:f"${v:.2f}T",freq="annual")
    f.line(1,"External balances and valuation relative to output",dates,[s("equity_gdp","Equities / annualized GDP",1),s("niip_gdp","NIIP / annualized GDP",2)],"Percent of annualized nominal GDP",zero=True,fmt=pc,freq="annual")
    f.save(out/"07_markets_external.svg")

    f=Figure("Regional output and labor-market growth do not move uniformly",
             "Selected US states and metros · Q3 real GSP and November payrolls, 2019–2026",
             ["Sources: CH-01 BEA gross state product; CH-03 BLS state/metro payrolls, December 2026 vintage.",
              "Each series independently rebased to its 2019 matched window. State output is not metropolitan employment.",
              "California/Texas state comparison uses explicit state codes; Austin/San Francisco are separately defined MSAs. No metro-to-state summation."])
    f.line(0,"Real state economic output",dates,[idx("gdp_ca","California",1),idx("gdp_tx","Texas",0),idx("gdp_fl","Florida",2)],"Index Q3 2019=100",fmt=fv,freq="annual")
    f.line(1,"Payroll jobs",dates,[idx("jobs_ca","California",1),idx("jobs_tx","Texas",0),idx("jobs_austin","Austin MSA",2),idx("jobs_sf","San Francisco MSA",4)],"Index November 2019=100",fmt=fv,freq="annual")
    f.save(out/"08_regions.svg")
