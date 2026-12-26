"""Selected factual observations, not third-party bulk data."""
from datetime import date,timedelta
BOG="Board of Governors of the Federal Reserve System (US)"
CENSUS="U.S. Census Bureau"
FHFA="U.S. Federal Housing Finance Agency"
HUD="U.S. Census Bureau, U.S. Department of Housing and Urban Development"
FREDDIE="Freddie Mac"
NAR="National Association of Realtors"
MSCI="MSCI Real Capital Analytics via Federal Reserve"
ZILLOW="Zillow Research"

def records():
    out=[]
    def add(sid,concept,code,frequency,unit,scale,kind,price,publisher,period,end,value,day,url,note,adjustment="NSA",status="observed",geography="US"):
        out.append(dict(sid=sid,concept=concept,code=code,frequency=frequency,unit=unit,scale=scale,kind=kind,
            price=price,publisher=publisher,period=period,end=end,value=str(value),date=day,url=url,note=note,
            adjustment=adjustment,status=status,geography=geography))
    for day,rate in [("2019-11-27",3.68),("2020-11-25",2.72),("2021-11-24",3.10),("2022-11-23",6.58),
        ("2023-11-30",7.22),("2024-11-27",6.81),("2025-11-26",6.23),("2026-11-25",7.21),("2026-12-24",7.21)]:
        url=f"https://www.freddiemac.com/pmms/archive?year={day[:4]}" if day[:4]!="2026" else "https://www.freddiemac.com/pmms/pmms_archives"
        if day=="2026-11-25": url="https://www.freddiemac.com/pmms/archive?year=2026"
        add("pmms_30yr","30-year fixed mortgage rate, PMMS selected weekly releases","PMMS 30-year FRM","weekly","percent",1,"rate","not applicable",
            FREDDIE,(date.fromisoformat(day)-timedelta(days=6)).isoformat(),day,rate,day,url,
            "Last published week of November, plus Dec 24 2026. Weekly release-ending interval marker; holiday weeks may have different collection windows. PMMS revised methodology Nov 2022 from lender survey to loan applications; contemporary observations retained. Quoted rate, not APR; selected facts only.")
    # Same-vintage November 2025/26 values. 2024 distinct published vintage.
    for sid,concept,code,kind,adj,unit,scale,vals in [
        ("existing_sales","Existing-home sales","EXHOSLUSM495S","flow_rate","SAAR","units",1,[4170000,4090000,3490000]),
        ("existing_inventory","Existing-home for-sale inventory","HOSINVUSM495N","stock","NSA","units",1,[1330000,1440000,1500000]),
        ("existing_supply","Existing-home months of supply","NAR EHS months supply","duration","NSA","months",1,[3.8,4.2,5.2]),
        ("existing_price","Existing-home median sale price","HOSMEDUSM052N","rate","NSA","USD",1,[406100,410000,409400])]:
        for y,v in zip((2024,2025,2026),vals):
            url="https://www.nar.realtor/newsroom/existing-home-sales-decreased-6-2-percent-in-november" if y!=2024 else ("https://www.nar.realtor/sites/default/files/2025-11/ehs-10-2025-overview-2025-11-20.pdf?id=319176" if sid!="existing_price" else "https://cms.nar.realtor/sites/default/files/2025-02/2025-01-residential-real-estate-market-snapshot-report-02-19-2025.pdf")
            day="2026-12-09" if y!=2024 else ("2025-11-20" if sid!="existing_price" else "2025-02-19")
            add(sid,concept,code,"monthly",unit,scale,kind,"nominal" if unit=="USD" else "not applicable",NAR,f"{y}-11-01",f"{y}-11-30",v,day,url,
                "Selected published November observations; 2024 separate vintage. Sales all existing housing types; median mix-sensitive; inventory NSA. Do not add inventory to new-home stocks without scope reconciliation.",adj)
    releases={2019:"2020-09-17",2021:"2022-09-15",2022:"2023-09-14",2023:"2024-09-12",2024:"2025-09-11",2025:"2026-10-29"}
    for y,v in [(2019,1097),(2021,1191),(2022,1300),(2023,1406),(2024,1487),(2025,1557)]:
        add("acs_rent","ACS median gross monthly rent","B25064_001E","annual","USD/month",1,"rate","nominal",CENSUS,
            f"{y}-01-01",f"{y}-12-31",v,releases[y],f"https://data.census.gov/table/ACSDT1Y{y}.B25064",
            "Cash-rent-paying occupied units; contract rent plus applicable utilities and fuels. Year-specific current dollars. Standard 2020 ACS 1-year not released.")
    for sid,concept,code,vals in [
        ("acs_owner_mortgage","Median monthly selected owner costs, with mortgage","B25088_002E",[2035,2163]),
        ("acs_owner_no_mortgage","Median monthly selected owner costs, without mortgage","B25088_003E",[664,703])]:
        for y,v in zip([2024,2025],vals):
            add(sid,concept,code,"annual","USD/month",1,"rate","nominal",CENSUS,
                f"{y}-01-01",f"{y}-12-31",v,releases[y],f"https://data.census.gov/table/ACSDT1Y{y}.B25088",
                "Selected owner costs include mortgage where applicable, real estate taxes, insurance, utilities and applicable fees; separate tenure groups.")
    for sid,c,v in [("acs_rent_total","B25070_001E",46101640),("acs_rent_30_34","B25070_007E",4056945),("acs_rent_35_39","B25070_008E",2966608),
        ("acs_rent_40_49","B25070_009E",4012728),("acs_rent_50plus","B25070_010E",11200981),("acs_rent_not_computed","B25070_011E",3147163)]:
        add(sid,sid.replace("_"," "),c,"annual","housing units",1,"stock","not applicable",CENSUS,
            "2024-01-01","2024-12-31",v,releases[2024],"https://data.census.gov/table?tid=ACSDT1Y2024.B25070",
            "2024 ACS renter occupied units by gross rent as percentage of household income; denominator excludes not computed. 2025 national distribution not verified.")
    # Fed FSR accessibility tables: selected, rounded annual anchor facts only.
    fsr="https://www.federalreserve.gov/publications/2026-november-financial-stability-report-accessibility-tables.htm"
    for sid,concept,code,unit,kind,basis,month,vals in [
        ("cre_real_price","CRE real transaction price index","FSR Fig 1.13","index Jan 2001=100","index","CPI-deflated",9,
         [(2019,127.07),(2022,138.31),(2023,120.24),(2024,116.38),(2025,114.95),(2026,111.82)]),
        ("cre_cap_rate","CRE income-to-price capitalization rate","FSR Fig 1.14","percent","rate","not applicable",8,
         [(2019,6.00),(2022,5.21),(2023,5.99),(2024,6.18),(2025,6.28),(2026,6.65)])]:
        for y,v in vals:
            add(sid,concept,code,"monthly",unit,1,kind,basis,MSCI,f"{y}-{month:02d}-01",f"{y}-{month:02d}-"+("30" if month==9 else "31"),v,"2026-12-04",fsr,
                "Selected rounded values from November 2026 FSR accessibility tables; page last updated Dec 4. CRE transaction price deflated by CPI; capitalization rates transaction-volume-weighted across office, retail, multifamily and industrial; Aug 2026 cap rate estimated. No raw MSCI series.",status="preliminary" if sid=="cre_cap_rate" and y==2026 else "observed")
    zurl="https://www.zillow.com/research/november-2026-rent-report/"
    note="Selected published Zillow rental listing figures; asking-rent index is not CPI occupied-rent or ACS gross rent; listing concessions are not effective rents. No bulk data."
    for sid,concept,code,unit,kind,basis,period,v,geo in [
        ("zori_rent","Zillow typical asking rent","ZORI USD","USD/month","rate","nominal","2026-11",1893,"US"),
        ("zori_yoy","Zillow typical asking rent annual growth","ZORI YoY","percent","rate","not applicable","2026-11",3.1,"US"),
        ("zori_sj_yoy","San Jose asking rent annual growth","ZORI YoY San Jose","percent","rate","not applicable","2026-11",9.0,"Zillow San Jose metro"),
        ("zori_austin_yoy","Austin asking rent annual growth","ZORI YoY Austin","percent","rate","not applicable","2026-11",1.6,"Zillow Austin metro"),
        ("zillow_concessions","Share of listings with concessions","Zillow listings concessions","percent","rate","not applicable","2025-11",39.3,"US"),
        ("zillow_concessions","Share of listings with concessions","Zillow listings concessions","percent","rate","not applicable","2026-11",40.9,"US")]:
        add(sid,concept,code,"monthly",unit,1,kind,basis,ZILLOW,period+"-01",period+"-30",v,"2026-12-14",zurl,note,"not specified",geography=geo)
    return out
