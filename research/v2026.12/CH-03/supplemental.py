"""Small set of selected published facts, not publisher files.

Records retain release-specific locators and observation periods.  Challenger
counts are announcements through November, not JOLTS realized separations.
NY Fed current page is a retrieval-dated observation, not a dated release.
"""
BLS = "U.S. Bureau of Labor Statistics"
CGC = "Challenger, Gray & Christmas"
NYFED = "Federal Reserve Bank of New York"
QCEW = "https://www.bls.gov/news.release/archives/cewqtr_12022026.htm"
OEWS25 = "https://www.bls.gov/news.release/ocwage.t01.htm"
SJ24 = "https://www.bls.gov/regions/west/news-release/2025/occupationalemploymentandwages_sanjose_20250501.htm"
SJ25 = "https://www.bls.gov/regions/west/news-release/2026/occupationalemploymentandwages_sanjose_20260709.htm"
NY = "https://www.newyorkfed.org/research/college-labor-market"
CG26 = "https://www.challengergray.com/blog/challenger-report-november-2026-job-cut-plans-rise-71/"
CG25 = "https://www.challengergray.com/wp-content/uploads/2026/01/Challenger-Report-November-2025.pdf"
CG23 = "https://www.challengergray.com/wp-content/uploads/2023/12/Challenger-Report-November-23-1.pdf"
CG24 = "https://www.challengergray.com/blog/november-2024-job-cuts-surge-auto-and-tech-industries-lead-amid-economic-pressures/"

def records():
    rows = []
    def add(sid, concept, code, geog, start, end, freq, unit, scale, kind, value, date, url,
            note, publisher=BLS, status="observed"):
        rows.append(dict(sid=sid, concept=concept, code=code, geography=geog,
                         period=start, end=end, frequency=freq, unit=unit, scale=scale,
                         kind=kind, value=str(value), date=date, url=url,
                         note=note, publisher=publisher, status=status))
    # OEWS actually estimates occupational jobs (all industries), not a tech industry.
    note = ("May OEWS estimates cover wage and salary workers, exclude self-employed; "
            "2019 hybrid SOC and post-2021 estimation methodology limit trend interpretation. "
            "Overlapping survey panels; not an exact headcount census or monthly employment.")
    occupational = [
        ("computer_math", "Computer and mathematical occupations", "15-0000", 2019, 4552880, 93760,
         "2020-03-31", "https://www.bls.gov/oes/2019/may/oes150000.htm"),
        ("computer_math", "Computer and mathematical occupations", "15-0000", 2022, 5003910, 108130,
         "2023-04-25", "https://www.bls.gov/oes/2022/may/oes150000.htm"),
        ("computer_math", "Computer and mathematical occupations", "15-0000", 2025, 5260110, 120080,
         "2026-05-15", OEWS25),
        ("software_dev", "Software developers", "15-1252", 2022, 1534790, 132930,
         "2023-04-25", "https://www.bls.gov/oes/2022/may/oes151252.htm"),
        ("software_dev", "Software developers", "15-1252", 2025, 1687890, 148100,
         "2026-05-15", OEWS25),
        ("data_scientist", "Data scientists", "15-2051", 2022, 159630, 115240,
         "2023-04-25", "https://www.bls.gov/oes/2022/may/oes152051.htm"),
        ("data_scientist", "Data scientists", "15-2051", 2025, 262440, 126800,
         "2026-05-15", OEWS25),
    ]
    for sid, concept, code, year, jobs, wage, day, url in occupational:
        for suffix, label, unit, kind, value in [
            ("jobs", "employment", "jobs", "stock", jobs),
            ("wage", "annual mean wage", "USD/year", "rate", wage)]:
            add(f"oews_us_{sid}_{suffix}", f"OEWS US {concept}: {label}",
                f"OEWS SOC {code}, {label}", "US", f"{year}-05-01", f"{year}-05-31",
                "monthly", unit, 1, kind, value, day, url, note)
    for year, day, url, vals in [
        (2024,"2025-05-01",SJ24,[(156290,203240),(90280,226510),(6570,225590)]),
        (2025,"2026-07-09",SJ25,[(149970,202060),(87350,221710),(6060,212760)])]:
        for (sid,concept,code), (jobs,wage) in zip([
            ("computer_math","Computer and mathematical occupations","15-0000"),
            ("software_dev","Software developers","15-1252"),
            ("data_scientist","Data scientists","15-2051")],vals):
            for suffix,label,unit,kind,value in [
                ("jobs","employment","jobs","stock",jobs),
                ("wage","annual mean wage","USD/year","rate",wage)]:
                add(f"oews_sj_{sid}_{suffix}",f"OEWS San Jose MSA {concept}: {label}",
                    f"OEWS SOC {code}, {label}","MSA_41940",f"{year}-05-01",f"{year}-05-31",
                    "monthly",unit,1,kind,value,day,url,note)
    # Owing to differing windows, June employment and Q2 wage levels remain separate.
    for geo,label,jobs,chg,wage,wchg in [
        ("US","United States",157300,0.5,1500,4.5),
        ("06085","Santa Clara County, CA",1138.8,1.9,4516,19.8),
        ("53033","King County, WA",1450.2,0.1,2568,1.6),
        ("48453","Travis County, TX",947.9,1.6,1958,6.3)]:
        for suffix,concept,code,start,end,freq,unit,scale,kind,value in [
            ("jobs","June covered employment","QCEW Table 1, employment","2026-06-01","2026-06-30","monthly","thousand jobs",1000,"stock",jobs),
            ("jobs_yoy","June covered employment YoY","QCEW Table 1, employment percent change","2026-06-01","2026-06-30","monthly","percent",1,"rate",chg),
            ("wage","Q2 average weekly wage","QCEW Table 1, average weekly wage","2026-04-01","2026-06-30","quarterly","USD/week",1,"rate",wage),
            ("wage_yoy","Q2 average weekly wage YoY","QCEW Table 1, weekly wage percent change","2026-04-01","2026-06-30","quarterly","percent",1,"rate",wchg)]:
            add(f"qcew_{geo}_{suffix}",f"{label}: {concept}",code,geo,start,end,freq,unit,scale,kind,value,
                "2026-12-02",QCEW,"UI-covered jobs, preliminary Q2 release; wages include irregular compensation and composition effects. US employment rounded to 157.3m in press release.",status="preliminary")
    # Keep as-published matched Jan–Nov totals. 2022/2024 values reproduced
    # in next year's original report; availability is the cited report date.
    for year,tech,total,day,turl,aurl in [
        (2022,80978,320173,"2023-12-07",CG23,CG23),
        (2023,163562,686860,"2023-12-07",CG23,CG23),
        (2024,130701,722566,"2025-12-04",CG25,CG25),
        (2025,153536,1170821,"2026-12-03",CG26,CG26),
        (2026,178450,692510,"2026-12-03",CG26,CG26)]:
        for sid,concept,value,url in [("challenger_tech","Technology",tech,turl),
                                     ("challenger_total","All industries",total,aurl)]:
            add(sid,f"{concept}: US-based employers' announced job cuts, Jan–Nov",
                "Challenger November report: job cut announcements", "US_based_employers",
                f"{year}-01-01",f"{year}-11-30","irregular","announced cuts",1,"flow",value,
                day,url,"Matched Jan–Nov cumulative announcements; not realized US payroll losses, not BLS NAICS Information; some announcements may affect non-US jobs.",CGC)
    for sid,concept,value in [("recent_grad_unrate","Unemployment rate",5.2),
                              ("recent_grad_under","Underemployment rate",42.5)]:
        add(sid,f"Recent US college graduates: {concept}",f"NY Fed Q3 2026 highlights: {concept}",
            "US","2026-07-01","2026-09-30","quarterly","percent",1,"rate",value,
            "2026-12-26",NY,"Ages 22–27; unemployment is share of labor force; underemployment is share of employed graduates in jobs not typically requiring a college degree. Q3 value observed at retrieval, exact November publication day not established.",NYFED)
    return rows
