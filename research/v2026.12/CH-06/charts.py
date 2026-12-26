"""Chapter-specific views using the shared deterministic SVG primitives."""
from pathlib import Path
from tools.charting import Figure, COLORS

BASE, BASE22, NOV = "2019-11-01", "2022-11-01", "2026-11-01"

def draw_charts(out: Path, p, ce, qrows, release):
    dates=sorted(x for x in p["CPIAUCSL"] if x>="2019-01-01")
    def shift(p,n):
        y,m=map(int,p[:7].split("-"));k=y*12+m-1+n
        return f"{k//12:04d}-{k%12+1:02d}-01"
    def val(s,d): return p[s].get(d)
    def pct(s,d,b):
        a,z=val(s,d),val(s,b)
        return 100*(a/z-1) if a is not None and z is not None and z>0 else None
    def group(s,label,color,mode="level"):
        if mode=="yoy": vs=[pct(s,d,shift(d,-12)) for d in dates]
        elif mode=="index": vs=[100+pct(s,d,BASE) if pct(s,d,BASE) is not None else None for d in dates]
        else:vs=[val(s,d) for d in dates]
        return label,vs,COLORS[color]
    def f(title,subtitle,notes,panels=2):
        return Figure(title,subtitle,notes,panels=panels)
    common="Vintage: December 2026, through November. Gaps not interpolated (including October 2025)."
    fig=f("Inflation rates vs the price level","U.S. CPI-U and PCE · monthly, January 2019–November 2026",
          ["Sources: BLS CPI-U (CPIAUCSL, CPILFESL), BEA PCE (PCEPI, PCEPILFE), via FRED.",
           "12-month changes calculated from seasonally adjusted levels; published CPI YoY uses unadjusted data.",common])
    specs=[("CPIAUCSL","CPI-U",0),("CPILFESL","Core CPI-U",1),("PCEPI","PCE prices",2),("PCEPILFE","Core PCE",3)]
    fig.line(0,"12-month inflation",dates,[group(s,l,c,"yoy") for s,l,c in specs],"Percent change",zero=True)
    fig.line(1,"Cumulative price levels",dates,[group(s,l,c,"index") for s,l,c in specs],"November 2019 = 100")
    fig.save(out/"01_inflation_rates_levels.svg")

    fig=f("Everyday essentials: cumulative price increases","U.S. city average CPI-U component indexes, January 2019–November 2026",
          ["Source: BLS CPI-U, via FRED; seasonally adjusted series: food, shelter, electricity, medical care.",
           "Each category is rebased separately; these are prices, not bills or additive contributions.",common])
    a=[("CUSR0000SAF11","Food at home",0),("CUSR0000SEFV","Food away from home",1),("CUSR0000SAH1","Shelter",2),("CPIMEDSL","Medical care",3)]
    fig.line(0,"Essential price levels",dates,[group(s,l,c,"index") for s,l,c in a],"November 2019 = 100")
    fig.line(1,"Annual change in component levels",dates,[group(s,l,c,"yoy") for s,l,c in a],"Percent change",zero=True)
    fig.save(out/"02_essentials.svg")

    fig=f("Energy prices diverge across fuel and utilities","U.S. city average CPI-U, January 2019–November 2026",
          ["Source: BLS CPI-U (energy, all gasoline, electricity, utility piped gas), via FRED; SA.",
           "CPI measures price changes, not physical use, household bills or utility company revenues.",common])
    energy=[("CPIENGSL","Energy CPI",0),("CUSR0000SETB01","Gasoline",2),("CUSR0000SEHF01","Electricity",1),("CUSR0000SEHF02","Piped utility gas",3)]
    fig.line(0,"Energy category price levels",dates,[group(s,l,c,"index") for s,l,c in energy],"November 2019 = 100")
    fig.line(1,"12-month changes",dates,[group(s,l,c,"yoy") for s,l,c in energy],"Percent change",zero=True)
    fig.save(out/"03_energy_prices.svg")

    cats=[("CPIAUCSL","All-items CPI-U",0),("CUSR0000SAF11","Food at home",1),("CUSR0000SEFV","Food away from home",1),
          ("CUSR0000SAH1","Shelter",2),("CUSR0000SEHF01","Electricity",3),("CUSR0000SEHF02","Piped utility gas",3),
          ("CUSR0000SETB01","Gasoline",3),("CPIMEDSL","Medical care",4)]
    fig=f("How much higher are prices entering 2027?","Matched November levels · U.S. city average · seasonally adjusted",
          ["Source: BLS CPI-U, through FRED; November 2026 versus November 2019 and November 2022.",
           "Percent changes in separate indexes; no equal-weight basket or household-specific cost estimate."])
    for i,b in enumerate([BASE,BASE22]):
        fig.bar(i,f"November {b[:4]} to November 2026",[(l,pct(s,NOV,b),COLORS[c]) for s,l,c in cats],
                "Cumulative percent change",fmt=lambda x:f"{x:+.1f}%")
    fig.save(out/"04_price_level_comparison.svg")

    fig=f("Wage purchasing power vs consumer prices","Private hourly earnings, real disposable income per person, and private-industry wage-cost benchmark · U.S.",
          ["Sources: BLS CES0500000003, ECIWAG, CPIAUCSL; BEA A229RX0; FRED. Same accepted CH-03/04 evidence.",
           "Real hourly proxy = nominal hourly earnings / CPI-U, rebased. Wage mix, taxes and benefits not controlled.",
           "Real DPI is national per-capita disposable income in chained 2017 dollars at annual rate.",
           "ECI wages/salaries: fixed-composition private-industry wage-cost index / complete quarterly mean CPI.",common],panels=3)
    fig.line(0,"Nominal wage and CPI price level",dates,[group("CES0500000003","Nominal hourly wage",0,"index"),group("CPIAUCSL","CPI-U",2,"index")],"November 2019 = 100")
    fig.line(1,"Real purchasing power measures",dates,[group("real_hourly_2019nov100","Real hourly wage proxy",0),group("A229RX0","Real DPI per capita",1,"index")],"November 2019 = 100")
    q=[r for r in qrows if r["period_start"]>="2019-01-01"]
    fig.line(2,"Real ECI wage-cost benchmark (quarterly)",[r["period_start"] for r in q],
             [("Real ECI wage cost",[float(r["real_eci_2019q3_100"]) if r["real_eci_2019q3_100"] else None for r in q],COLORS[1])],
             "2019 Q3 = 100",freq="quarterly")
    fig.save(out/"05_wages_purchasing_power.svg")

    fig=f("Upstream price pressure: producer and import prices","U.S. PPI and import/export price indexes, January 2019–November 2026",
          ["Sources: BLS PPI (PPIFIS, PPIFDG, PPIFDS) and import/export prices (IR, IQ), FRED December vintage.",
           "Final-demand headline PPI SA; goods/services PPI and import/export indexes NSA. Recent data preliminary.",
           "Import prices exclude duties; PPI measures domestic producer prices. Neither equals household CPI.",common])
    fig.line(0,"Final-demand producer prices",dates,[group("PPIFIS","Final demand (SA)",0,"yoy"),group("PPIFDG","Goods (NSA)",2,"yoy"),group("PPIFDS","Services (NSA)",1,"yoy")],"12-month percent change",zero=True)
    fig.line(1,"Import and export price changes",dates,[group("IR","Import prices (NSA)",2,"yoy"),group("IQ","Export prices (NSA)",1,"yoy")],"12-month percent change",zero=True)
    fig.save(out/"06_upstream_prices.svg")

    fig=f("Latest inflation readings: upstream and downstream","Published November 2026 12-month percentage changes; different economic price concepts",
          ["Sources: BLS Dec 10 CPI, Dec 15 PPI, Dec 17 import/export releases; BEA Dec 23 PCE release.",
           "Official CPI/PPI/import 12-month rates are unadjusted; PCE is chain-type. PPI/import/PCE preliminary.",
           "Fuel and nonfuel are components of all imports; bars do not imply causality or additive contributions."])
    categories=[("cpi_u_yoy_release","CPI-U",0),("cpi_core_yoy_release","Core CPI-U",0),("pce_head_yoy_release","PCE prices",1),("pce_core_yoy_release","Core PCE",1),
                ("ppi_final_yoy_release","PPI final demand",2),("ppi_ex_food_energy_trade_yoy_release","PPI ex food/energy/trade",2)]
    fig.bar(0,"Consumer and producer prices",[(l,release[s],COLORS[c]) for s,l,c in categories],"Percent change",fmt=lambda v:f"{v:.1f}%")
    fig.bar(1,"Import prices",[(l,release[s],COLORS[c]) for s,l,c in [("import_all_yoy_release","All imports",0),("import_fuel_yoy_release","Fuel imports",2),("import_nonfuel_yoy_release","Nonfuel imports",1)]],"Percent change",fmt=lambda v:f"{v:.1f}%")
    fig.save(out/"07_latest_published_rates.svg")

    fig=f("PCE goods versus services prices","BEA chain-type price indexes, U.S. · monthly, January 2019–November 2026",
          ["Source: BEA PCE chain-type price indexes DGDSRG3M086SBEA, DSERRG3M086SBEA, PCEPI; FRED.",
           "Seasonally adjusted; latest estimates preliminary. Growth in component indexes is not additive.",common])
    specs=[("DGDSRG3M086SBEA","Goods",2),("DSERRG3M086SBEA","Services",1),("PCEPI","All PCE",0)]
    fig.line(0,"Relative cumulative price levels",dates,[group(s,l,c,"index") for s,l,c in specs],"November 2019 = 100")
    fig.line(1,"12-month change",dates,[group(s,l,c,"yoy") for s,l,c in specs],"Percent change",zero=True)
    fig.save(out/"08_pce_goods_services.svg")

    labels=[("ce_housing","Housing",0),("ce_food","Food",1),("ce_transport","Transportation",2),("ce_health","Healthcare",3)]
    ys=[f"{y}-01-01" for y in range(2019,2026)]
    index={(r["series_id"],str(r["year"])):r for r in ce}
    def ce_group(s,l,c,key):
        return (l,[float(index[s,d[:4]][key]) if index[s,d[:4]][key] else None for d in ys],COLORS[c])
    fig=f("Realized consumer-unit spending differs from inflation","BLS Consumer Expenditure Surveys · all consumer units · calendar 2019–2025",
          ["Source: BLS annual CE, Table 1; same frozen CH-04 observations. 2025 release October 29, 2026.",
           "Annual nominal USD per consumer unit. Shares are ratios of means; four categories are disjoint.",
           "Expenditures reflect quantities, mix and prices. No 2026 annual CE actual at December 2026 cutoff."])
    fig.line(0,"Mean annual expenditures",ys,[ce_group(s,l,c,"usd_consumer_unit_year") for s,l,c in labels],"USD/consumer unit/year",freq="annual",fmt=lambda x:f"${x:,.0f}")
    fig.line(1,"Share of total mean expenditure",ys,[ce_group(s,l,c,"share_pct") for s,l,c in labels],"Percent",freq="annual",fmt=lambda x:f"{x:.1f}%")
    fig.save(out/"09_consumer_expenditure.svg")
