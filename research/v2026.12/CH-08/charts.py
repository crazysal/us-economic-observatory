"""Standalone chart views of CH-08 frozen observations."""
from tools.charting import Figure, COLORS

def draw_charts(out,by,get,window,pv,fuel):
    def val(s,p,geo="US"):return float(get(s,p,geo=geo)["value"])
    def win(s,y,k="YTD"):return float(window(s,y,k)["value"])
    def pct(a,b):return 100*(a/b-1)
    def group(s,l,c,dates,scale=1,geo="US",base=None):
        ix={r["period_start"]:float(r["value"]) for r in by[s,geo] if r["value"]}
        return l,[(ix[p]/scale if base is None else 100*ix[p]/ix[base]) if p in ix else None for p in dates],COLORS[c]
    def ds(s,geo="US"):return sorted(r["period_start"] for r in by[s,geo])
    def gwin(s,l,c,years,kind="YTD",scale=1):return l,[win(s,y,kind)/scale for y in years],COLORS[c]
    annual=ds("epm_sales_all_annual");monthly=ds("epm_sales_all_monthly")
    sectors=[("res","Residential",0),("com","Commercial",1),("ind","Industrial",2)]
    fig=Figure("U.S. retail electricity sales are rising unevenly","Retail electricity sales to ultimate customers · actual annual and matched partial-year flows · TWh",
        ["Source: EIA Electric Power Monthly (EPM), Dec 22, 2026, table 5.1; 2026 preliminary.",
         "Commercial is the customer class, not a direct measure of electricity consumed by data centers.",
         "Annual 2016–25 and Jan–Oct 2024–26 are displayed separately; no full-year 2026 estimate."])
    fig.line(0,"Full calendar-year retail electricity sales",annual,[group("epm_sales_"+s+"_annual",l,c,annual,1000) for s,l,c in sectors],"TWh/year",freq="annual",zero=True,fmt=lambda x:f"{x:,.0f} TWh")
    fig.bar(1,"January–October 2026, relative to January–October 2025",[(l+f" ({win('epm_sales_'+s,2026)/1000:,.0f} TWh)",pct(win("epm_sales_"+s,2026),win("epm_sales_"+s,2025)),COLORS[c]) for s,l,c in sectors+[("all","All sectors",4)]],"Year-over-year percent change",fmt=lambda x:f"{x:+.2f}%")
    fig.save(out/"01_electricity_demand.svg")

    fig=Figure("Retail electricity revenue reflects prices and volume","U.S. utility retail rates and revenue · nominal · EIA through October 2026",
        ["Source: EIA EPM Dec 22, 2026 tables 5.1, 5.2, 5.3. Average prices are revenue-weighted; 2026 preliminary.",
         "Revenue changes in USD billions: symmetric midpoint decomposition using exact revenue and sales, P = 100R/Q.",
         "Price effect includes customer/region mix; no causal attribution. Retail price is not a household bill."])
    fig.line(0,"Monthly retail electricity price, Jan 2024–Oct 2026",monthly,[group("epm_price_"+s+"_monthly",l,c,monthly) for s,l,c in sectors],"Cents/kWh",fmt=lambda x:f"{x:.2f}¢")
    vals=[("Price effect",float(pv[-1]["price_effect_usd_million"])/1000,COLORS[2]),("Volume effect",float(pv[-1]["volume_effect_usd_million"])/1000,COLORS[0]),("Total revenue increase",float(pv[-1]["revenue_delta_usd_million"])/1000,COLORS[1])]
    fig.bar(1,"All-sector retail revenue change, Jan–Oct 2025 to Jan–Oct 2026",vals,"Nominal USD billion",fmt=lambda x:f"${x:+.1f}B")
    fig.save(out/"02_electricity_price_revenue.svg")

    states=[("CA","California"),("NY","New York"),("OH","Ohio"),("VA","Virginia"),("TX","Texas"),("AZ","Arizona"),("WA","Washington"),("GA","Georgia")]
    fig=Figure("Utility costs and commercial demand differ by state","Selected states · retail electricity, October 2026 vs October 2025 · EIA monthly observations",
        ["Source: EIA EPM Dec 22, 2026 tables 5.4A, 5.6A; 2026 preliminary. Selected comparison states, not national ranking.",
         "Prices are average realized retail cents/kWh, not tariff schedules, taxes alone or complete monthly household bills.",
         "Commercial sales include many end uses; weather and customer mix can affect state comparisons."])
    fig.bar(0,"Residential retail electricity prices, October 2026",[(l,val("epm_state_price_res","2026-10-01","US-"+s),COLORS[0]) for s,l in states],"Cents/kWh",fmt=lambda x:f"{x:.2f}¢")
    fig.bar(1,"Commercial electricity sales, October 2026 year-over-year",[(l,pct(val("epm_state_sales_com","2026-10-01","US-"+s),val("epm_state_sales_com","2025-10-01","US-"+s)),COLORS[1]) for s,l in states],"Percent change",fmt=lambda x:f"{x:+.1f}%")
    fig.save(out/"03_state_retail.svg")

    gen=[("gas","Natural gas",0),("coal","Coal",2),("nuclear","Nuclear",1),("hydro","Hydro",4),("all_solar","Total solar",5),("other_renewables","Other renewables",3)]
    fig=Figure("More electricity is being generated, with a changing mix","US net electricity generation · annual 2016–25 and matched Jan–Oct 2025/26 · TWh",
        ["Source: EIA EPM Dec 22, 2026 table 1.1; preliminary 2026. Other renewables include wind, exclude hydro and solar.",
         "Total solar includes estimated small-scale; other series utility-scale. Selected sources do not sum to total.",
         "Generation differs from retail sales due to losses, own-use, trade and scope. No dispatch or firm-capacity inference."])
    fig.line(0,"Annual generation by selected energy source",annual,[group("epm_generation_"+s+"_annual",l,c,annual,1000) for s,l,c in gen],"TWh/year",freq="annual",zero=True,fmt=lambda x:f"{x:,.0f} TWh")
    fig.bar(1,"Jan–Oct 2026 vs Jan–Oct 2025 generation",[(l+f" ({win('epm_generation_'+s,2026)/1000:,.0f} TWh)",pct(win("epm_generation_"+s,2026),win("epm_generation_"+s,2025)),COLORS[c]) for s,l,c in gen],"Percent change",fmt=lambda x:f"{x:+.1f}%")
    fig.save(out/"04_generation_mix.svg")

    caps=[("gas","Natural gas",0),("coal","Coal",2),("nuclear","Nuclear",1),("wind","Wind",3),("all_solar","Total solar",5)]
    fig=Figure("Installed electricity capacity is expanding","U.S. net summer capacity · annual year-end 2015–25; actual October 2026 reported changes",
        ["Sources: EIA Electric Power Annual (EPA) 2025 tables 4.2A/B; EPM Dec 22, 2026 table 6.1.",
         "Capacity in GW is not energy in TWh, reliable peak capacity or instantaneous demand. Battery duration not shown.",
         "Change refers to reported net summer capacity (incl. uprates/derates); 2026 preliminary, no planned projects included."])
    yrs=ds("epa_capacity_total")
    fig.line(0,"Year-end net summer capacity, selected energy sources",yrs,[group("epa_capacity_"+s,l,c,yrs,1000) for s,l,c in caps],"GW",freq="annual",zero=True,fmt=lambda x:f"{x:,.1f} GW")
    spec=[("solar_utility","Utility solar",5),("batteries","Batteries",1),("wind","Wind",3),("gas","Natural gas",0),("coal","Coal",2),("total","All utility-scale",4)]
    fig.bar(1,"Reported net capacity change, January–October 2026",[(l+f" ({val('epm_capacity_'+s,'2026-10-01')/1000:,.1f} GW Oct)",float(get("epm_capacity_"+s+"_change","2026-01-01","2026-10-31")["value"])/1000,COLORS[c]) for s,l,c in spec],"GW net change",fmt=lambda x:f"{x:+.1f} GW")
    fig.save(out/"05_capacity.svg")

    ys=[f"{y}-01-01" for y in range(2019,2027)]
    fig=Figure("Physical fuel supply and trade","U.S. January–September matched physical flows · 2019–2026 · no annualization",
        ["Source: EIA petroleum/natural gas monthly historical tables, Nov 30, 2026; 2026 preliminary.",
         "Crude oil only; imports and exports gross, not total petroleum trade. Daily averages use actual calendar days.",
         "Dry production and LNG exports are different scopes: exports not all gas trade; no allocation or causal inference."])
    fig.line(0,"Crude oil production and gross trade (Jan–Sep daily average)",ys,[(l,[float(fuel[s,int(y[:4])]["daily_average"])/1000 for y in ys],COLORS[c]) for s,l,c in [("crude_production","Production",0),("crude_imports","Gross imports",2),("crude_exports","Gross exports",1)]],"Million barrels/day",freq="annual",zero=True,fmt=lambda x:f"{x:.2f}")
    fig.line(1,"Natural gas production and LNG exports (Jan–Sep total)",ys,[(l,[float(fuel[s,int(y[:4])]["total"])/1e6 for y in ys],COLORS[c]) for s,l,c in [("dry_gas","Dry gas production",0),("lng_exports","LNG exports",1)]],"Trillion cubic feet",freq="annual",zero=True,fmt=lambda x:f"{x:.2f} Tcf")
    fig.save(out/"06_fuel_supply.svg")

    fp=ds("gasoline")
    fig=Figure("Oil and retail fuel prices rose sharply in 2026","Monthly nominal benchmarks and retail prices · Jan 2019–Nov 2026",
        ["Source: EIA petroleum history, Dec 22, 2026; EIA crude benchmarks via FRED, Dec 2, 2026.",
         "WTI Cushing and Brent Europe are spot benchmarks. Retail U.S. regular gasoline and No. 2 diesel include taxes.",
         "Prices not adjusted for inflation; no attribution to any specific policy or event."])
    fig.line(0,"Crude benchmarks",fp,[group("MCOILWTICO","WTI (Cushing)",0,fp),group("MCOILBRENTEU","Brent (Europe)",1,fp,geo="EUROPE")],"USD/barrel",fmt=lambda x:f"${x:.2f}")
    fig.line(1,"U.S. retail transport fuels",fp,[group("gasoline","Regular gasoline",0,fp),group("diesel","No. 2 diesel",2,fp)],"USD/gallon",fmt=lambda x:f"${x:.3f}")
    fig.save(out/"07_fuel_prices.svg")

    fig=Figure("Wholesale gas and household utility costs are different measures","U.S. monthly natural gas prices and consumer energy price indexes",
        ["Sources: EIA Henry Hub Dec 23 and residential gas Nov 30, 2026; BLS CPI via FRED reused from CH-06.",
         "Spot in USD/MMBtu vs delivered household gas in USD/thousand cubic feet: distinct units/markets.",
         "CPI indexes seasonally adjusted; EIA monthly prices unadjusted. CPI is price change, not a utility bill or rate."],panels=3)
    d=ds("henry_hub");rg=ds("res_gas")
    fig.line(0,"Henry Hub spot natural gas price, Jan 2019–Nov 2026",d,[group("henry_hub","Henry Hub",0,d)],"USD/MMBtu",fmt=lambda x:f"${x:.2f}")
    fig.line(1,"Residential delivered natural gas, Jan 2019–Sep 2026",rg,[group("res_gas","Residential gas",2,rg)],"USD/thousand cubic feet",fmt=lambda x:f"${x:.2f}")
    cpi=ds("CUSR0000SEHF01")
    cpi=[p for p in cpi if p>="2019-01-01"]
    fig.line(2,"Consumer energy price indexes, independently rebased",cpi,[group(s,l,c,cpi,base="2019-01-01") for s,l,c in [("CUSR0000SEHF01","Electricity",0),("CUSR0000SEHF02","Piped utility gas",1),("CUSR0000SETB01","Gasoline",2),("CPIENGSL","All energy",4)]],"January 2019 = 100")
    fig.save(out/"08_household_energy.svg")

    fig=Figure("Data center demand estimates are not measured current load","Berkeley Lab June 2026 update · United States · modeled annual electricity use",
        ["Source: LBNL, United States Data Center Energy Usage Report: 2025 Update, June 2026, Fig. 1/Table 2.",
         "2024 modeled historical estimate (4.7% of US electricity). 2028 and 2030 are projections, not observations.",
         "2030 low/high are compounded uncertainty cases, not a statistical confidence interval; no 2026 point digitized."])
    fig.bar(0,"Historical model estimate compared with reference projections",[(l,val(s,f"{y}-01-01"),COLORS[c]) for s,y,l,c in [("dc_energy_historical",2024,"2024 model estimate",0),("dc_energy_reference",2028,"2028 scenario (reference)",2),("dc_energy_reference",2030,"2030 scenario (reference)",2)]],"TWh/year",fmt=lambda x:f"{x:.0f} TWh")
    fig.bar(1,"2030 scenario range (not actual or guaranteed)",[(l,val(s,"2030-01-01"),COLORS[c]) for s,l,c in [("dc_energy_low","Compounded low",4),("dc_energy_reference","Reference",2),("dc_energy_high","Compounded high",3)]],"TWh/year",fmt=lambda x:f"{x:.0f} TWh")
    fig.save(out/"09_data_center_scenarios.svg")

    fig=Figure("Grid interconnection requests are not installed capacity","U.S. transmission-connected generation and storage · end-2025 queue and historical outcomes",
        ["Source: Berkeley Lab / Interconnection.fyi, Queued Up release July 1, 2026; ~98% installed generation coverage.",
         "Active requests are proposals; not operational supply, peak demand or load queue. Capacity by technology not exhaustive.",
         "Historical request cohort outcomes by capacity, not a completion probability for the existing queue."])
    fig.bar(0,"Active requests by technology, year-end 2025 (2,061 GW total)",[(l,val("queue_"+s,"2025-01-01"),COLORS[c]) for s,l,c in [("solar","Solar",5),("storage","Storage",1),("gas","Natural gas",0),("wind","Wind",3)]],"Requested GW",fmt=lambda x:f"{x:,.0f} GW")
    fig.bar(1,"Outcomes of capacity requested 2000–2020, as of end-2025",[(l,val("queue_cohort_"+s,"2025-01-01"),COLORS[c]) for s,l,c in [("online","Online",0),("withdrawn","Withdrawn",2)]],"Percent of requested capacity",fmt=lambda x:f"{x:.0f}%")
    fig.save(out/"10_interconnection.svg")

    fig=Figure("Water withdrawals and consumption are not equivalent","Lower 48 United States · modeled/estimated calendar 2020 rates · not current water use",
        ["Source: USGS Total Water Use (Dec 7, 2026) and Thermoelectric Water Use (Sep 2, 2026).",
         "All-sector withdrawals include freshwater and saline; livestock and aquaculture use 2022/23 proxies.",
         "Thermoelectric withdrawal includes water returned; consumptive use is freshwater not returned locally."],panels=1)
    g="US lower 48";fig.bar(0,"Water use by scope, 2020",[(l,val("water_"+s,"2020-01-01",g)/1000,COLORS[c]) for s,l,c in [("total","All-sector withdrawals",4),("thermo_all","Power withdrawals, all water",0),("thermo_fresh","Power withdrawals, freshwater",1),("thermo_consumed","Power freshwater consumption",2)]],"Billion gallons/day",fmt=lambda x:f"{x:.2f} Bgal/d")
    fig.save(out/"11_water.svg")
