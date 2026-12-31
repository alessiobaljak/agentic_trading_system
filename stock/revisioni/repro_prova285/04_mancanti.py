"""2 bis. Perché alcune fusioni famose non sono fra gli eventi: moduli 8-K di quelle società attorno alla fusione (SEC, sola lettura, una richiesta ogni 2,2 secondi, solo depositi fino al 2024)."""
import time, requests
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
CASI = {"SOFI": (1818874, "2021-05-20", "2021-06-20"), "DNA": (1830214, "2021-09-10", "2021-09-30"), "UWMC": (1783398, "2021-01-15", "2021-02-05"), "UTZ": (1739566, "2020-08-25", "2020-09-15"),
        "RMO": (1757932, "2020-12-20", "2021-01-15"), "XL": (1772720, "2020-12-15", "2021-01-10"), "SPIR": (1816017, "2021-08-10", "2021-08-31"), "LCID": (1811210, "2021-07-20", "2021-08-05"), "MP": (1801368, "2020-11-10", "2020-11-30")}
for k, (cik, da, a) in CASI.items():
    time.sleep(2.2)
    r = requests.get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json", headers=UA, timeout=60)
    if r.status_code != 200:
        print(k, "risposta", r.status_code); continue
    j = r.json(); blocchi = [j["filings"]["recent"]]
    for x in j["filings"]["files"]:
        if x["filingTo"] >= da and x["filingFrom"] <= a:
            time.sleep(2.2); blocchi.append(requests.get("https://data.sec.gov/submissions/" + x["name"], headers=UA, timeout=60).json())
    out = [(b["form"][i], b["filingDate"][i], b["acceptanceDateTime"][i][11:16], b["items"][i], b["accessionNumber"][i]) for b in blocchi for i in range(len(b["form"])) if b["form"][i].startswith("8-K") and da <= b["filingDate"][i] <= a]
    print(k, j["name"]); [print("   ", z) for z in out]
