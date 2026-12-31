"""Prova 304: l'elenco scritto a mano delle controllate e delle società acquisite, scritto il 31/12/2026 prima di ogni rendimento e senza prezzi.
Ogni riga: capogruppo (nome SEC normalizzato), valida dal, al, evento, destinatari. Le società a capitale comune fra più soci (joint venture) sono escluse.
Uso: python3 -m stock.ricerca.prova_304.legami_elenco  ->  legami_a_mano.csv (la capogruppo diventa un numero SEC, si controlla l'allegato 21 del 10-K)"""
import re
import time

import pandas as pd
import requests

from stock.ricerca.prova_304 import legame as G

I, F = "2009-01-01", "2024-12-31"
# (capogruppo, da, a, evento, destinatari separati da «|»)
E = [
    ("NORTHROP GRUMMAN", I, F, "controllata di Northrop Grumman", "NORTHROP GRUMMAN SYSTEMS|NORTHROP GRUMMAN TECHNICAL SERVICES|NORTHROP GRUMMAN INFORMATION TECHNOLOGY|NORTHROP GRUMMAN SPACE AND MISSION SYSTEMS"),
    ("HUNTINGTON INGALLS INDUSTRIES", "2011-03-31", F, "scorporo da Northrop Grumman del 31/3/2011", "HUNTINGTON INGALLS|HII FLEET SUPPORT GROUP|HII NUCLEAR|HII SAN DIEGO SHIPYARD|HII UNMANNED SYSTEMS"),
    ("HUNTINGTON INGALLS INDUSTRIES", "2021-08-19", F, "acquisizione di Alion, 19/8/2021", "HII MISSION TECHNOLOGIES|ALION SCIENCE AND TECHNOLOGY"),
    ("GENERAL DYNAMICS", I, F, "controllata di General Dynamics", "ELECTRIC BOAT|BATH IRON WORKS|NATIONAL STEEL AND SHIPBUILDING|GENERAL DYNAMICS INFORMATION TECHNOLOGY|GENERAL DYNAMICS LAND SYSTEMS|GENERAL DYNAMICS MISSION SYSTEMS|GENERAL DYNAMICS C4 SYSTEMS|GENERAL DYNAMICS ORDNANCE AND TACTICAL SYSTEMS|GENERAL DYNAMICS OTS|GENERAL DYNAMICS ONE SOURCE|GULFSTREAM AEROSPACE"),
    ("GENERAL DYNAMICS", "2011-09-30", F, "acquisizione di Vangent, 2011", "VANGENT"),
    ("BOOZ ALLEN HAMILTON HOLDING", "2010-11-17", F, "quotazione della capogruppo, novembre 2010", "BOOZ ALLEN HAMILTON|BOOZ ALLEN HAMILTON ENGINEERING SERVICES"),
    ("LEIDOS HOLDINGS", "2013-09-27", F, "SAIC prende il nome Leidos Holdings, 27/9/2013", "LEIDOS|LEIDOS BIOMEDICAL RESEARCH|LEIDOS SMS|LEIDOS SECURITY DETECTION AND AUTOMATION|LEIDOS MANAGEMENT SYSTEMS DESIGNERS"),
    ("LEIDOS HOLDINGS", "2016-08-16", F, "QTC passa a Leidos con le attività informatiche di Lockheed, 16/8/2016", "QTC MEDICAL SERVICES"),
    ("LOCKHEED MARTIN", I, "2016-08-15", "controllata di Lockheed fino al passaggio a Leidos", "QTC MEDICAL SERVICES"),
    ("LOCKHEED MARTIN", I, F, "controllata di Lockheed Martin", "LOCKHEED MARTIN SERVICES|LOCKHEED MARTIN INTEGRATED SYSTEMS|LOCKHEED MARTIN GLOBAL|LOCKHEED MARTIN SIPPICAN|LOCKHEED MARTIN AERONAUTICAL SYSTEMS SUPPORT|LOCKHEED MARTIN OVERSEAS|LOCKHEED MARTIN ACULIGHT|LOCKHEED MARTIN GYROCAM SYSTEMS|LOCKHEED MISSILES AND SPACE COMP"),
    ("LOCKHEED MARTIN", I, "2017-04-30", "Sandia Corporation controllata di Lockheed fino al 30/4/2017", "SANDIA"),
    ("HONEYWELL INTERNATIONAL", "2017-05-01", F, "Honeywell prende la gestione di Sandia, 1/5/2017", "NATIONAL TECHNOLOGY AND ENGINEERING SOLUTIONS OF SANDIA"),
    ("HONEYWELL INTERNATIONAL", I, F, "controllata di Honeywell", "HONEYWELL FEDERAL MANUFACTURING AND TECHNOLOGIES|HONEYWELL BUILDING SOLUTIONS SES"),
    ("UNITED TECHNOLOGIES", I, "2015-11-05", "Sikorsky controllata di United Technologies fino al 5/11/2015", "SIKORSKY AIRCRAFT"),
    ("LOCKHEED MARTIN", "2015-11-06", F, "acquisizione di Sikorsky, 6/11/2015", "SIKORSKY AIRCRAFT"),
    ("UNITED TECHNOLOGIES", I, F, "controllata di United Technologies (poi RTX)", "HAMILTON SUNDSTRAND"),
    ("UNITED TECHNOLOGIES", "2012-07-26", F, "acquisizione di Goodrich, 26/7/2012", "GOODRICH"),
    ("RAYTHEON", I, "2020-04-02", "Raytheon Company e controllate prima della fusione", "RAYTHEON|RAYTHEON TECHNICAL SERVICES|RAYTHEON SYSTEMS|RAYTHEON COMMAND AND CONTROL SOLUTIONS"),
    ("UNITED TECHNOLOGIES", "2020-04-03", F, "fusione Raytheon-United Technologies (RTX), 3/4/2020", "RAYTHEON|RAYTHEON TECHNICAL SERVICES|RAYTHEON SYSTEMS|RAYTHEON COMMAND AND CONTROL SOLUTIONS"),
    ("L 3 COMMUNICATIONS HOLDINGS", I, "2019-06-28", "controllata di L-3 prima della fusione con Harris", "L3HARRIS TECHNOLOGIES INTEGRATED SYSTEMS|L3HARRIS INTERSTATE ELECTRONICS|L3HARRIS CINCINNATI ELECTRONICS|L3HARRIS FUZING AND ORDNANCE SYSTEMS|L3HARRIS MARITIME SERVICES"),
    ("L3HARRIS TECHNOLOGIES", "2019-06-29", F, "fusione Harris-L3, 29/6/2019", "L3HARRIS TECHNOLOGIES INTEGRATED SYSTEMS|L3HARRIS INTERSTATE ELECTRONICS|L3HARRIS CINCINNATI ELECTRONICS|L3HARRIS FUZING AND ORDNANCE SYSTEMS|L3HARRIS MARITIME SERVICES"),
    ("L3HARRIS TECHNOLOGIES", "2023-07-28", F, "acquisizione di Aerojet Rocketdyne, 28/7/2023", "AEROJET ROCKETDYNE|AEROJET ROCKETDYNE OF DE"),
    ("AEROJET ROCKETDYNE HOLDINGS", "2013-06-14", "2023-07-27", "GenCorp compra Rocketdyne, 14/6/2013", "AEROJET ROCKETDYNE|AEROJET ROCKETDYNE OF DE"),
    ("ORBITAL ATK", I, "2018-06-05", "controllata di Alliant Techsystems (poi Orbital ATK)", "ALLIANT TECHSYSTEMS OPERATIONS|ATK LAUNCH SYSTEMS"),
    ("NORTHROP GRUMMAN", "2018-06-06", F, "acquisizione di Orbital ATK, 6/6/2018", "ALLIANT TECHSYSTEMS OPERATIONS|ATK LAUNCH SYSTEMS"),
    ("HUMANA", I, F, "controllata di Humana", "HUMANA GOVERNMENT BUSINESS"),
    ("HEALTH NET", I, "2016-03-23", "controllata di Health Net", "HEALTH NET FEDERAL SERVICES|MHN GOVERNMENT SERVICES"),
    ("CENTENE", "2016-03-24", F, "acquisizione di Health Net, 24/3/2016", "HEALTH NET FEDERAL SERVICES|MHN GOVERNMENT SERVICES"),
    ("UNITEDHEALTH GROUP", I, F, "controllata di UnitedHealth", "UNITEDHEALTH MILITARY AND VETERANS SERVICES|OPTUMSERVE HEALTH SERVICES|OPTUMSERVE TECHNOLOGY SERVICES|OPTUMHEALTH CARE SOLUTIONS"),
    ("AMERISOURCEBERGEN", I, F, "controllata di AmerisourceBergen", "AMERISOURCEBERGEN DRUG"),
    ("MERCK", I, F, "controllata di Merck", "MERCK SHARP AND DOHME"),
    ("CARDINAL HEALTH", I, F, "controllata di Cardinal Health", "CARDINAL HEALTH 200|CARDINAL HEALTH 414"),
    ("MCKESSON", I, F, "controllata di McKesson", "MCKESSON SPECIALTY DISTRIBUTION"),
    ("OWENS AND MINOR", I, F, "controllata di Owens & Minor", "OWENS AND MINOR DISTRIBUTION"),
    ("SANOFI", I, F, "controllata di Sanofi", "SANOFI VACCINES US|SANOFI PASTEUR BIOLOGICS|SANOFI AVENTIS US"),
    ("KONINKLIJKE PHILIPS", I, F, "controllata di Philips", "PHILIPS MEDICAL SYSTEMS NORTH AMERICA|PHILIPS NORTH AMERICA|PHILIPS HEALTHCARE INFORMATICS"),
    ("JOHNSON AND JOHNSON", I, F, "controllata di Johnson & Johnson", "DEPUY ORTHOPAEDICS"),
    ("OSHKOSH", I, F, "controllata di Oshkosh", "OSHKOSH DEFENSE|OSHKOSH AIRPORT PRODUCTS"),
    ("TEXTRON", I, F, "controllata di Textron", "BELL TEXTRON|TEXTRON SYSTEMS"),
    ("TEXTRON", "2014-03-14", F, "acquisizione di Beechcraft, 14/3/2014", "TEXTRON AVIATION DEFENSE"),
    ("BOEING", I, F, "controllata di Boeing", "INSITU|BOEING AEROSPACE OPERATIONS|BOEING DISTRIBUTION|BOEING DISTRIBUTION SERVICES DEFENSE"),
    ("FLUOR", I, F, "controllata di Fluor", "FLUOR INTERCONTINENTAL|FLUOR MARINE PROPULSION|FLUOR ENTERPRISES|FLUOR IDAHO|FLUOR FEDERAL PETROLEUM OPERATIONS|FLUOR FEDERAL SOLUTIONS|FLUOR FEDERAL SERVICES"),
    ("KBR", I, F, "controllata di KBR", "KBR SERVICES|KBR DIEGO GARCIA"),
    ("KBR", "2016-07-01", F, "acquisizione di Wyle, 1/7/2016", "KBR WYLE SERVICES|KBRWYLE TECHNOLOGY SOLUTIONS"),
    ("CACI INTERNATIONAL", I, F, "controllata di CACI", "CACI TECHNOLOGIES|CACI INC FEDERAL|CACI NSS|CACI ISS|CACI IDT|CACI ENTERPRISE SOLUTIONS|CACI PREMIER TECHNOLOGY"),
    ("MANTECH INTERNATIONAL", I, F, "controllata di ManTech", "MANTECH ADVANCED SYSTEMS INTERNATIONAL|MANTECH SYSTEMS ENGINEERING|MANTECH SRS TECHNOLOGIES|MANTECH SENSOR TECHNOLOGIES|MANTECH TELECOMMUNICATIONS AND INFORMATION SYSTEMS"),
    ("ENGILITY HOLDINGS", "2012-07-17", "2019-01-13", "scorporo da L-3, luglio 2012", "ENGILITY|ENGILITY SERVICES"),
    ("SCIENCE APPLICATIONS INTERNATIONAL", "2019-01-14", F, "acquisizione di Engility, 14/1/2019", "ENGILITY|ENGILITY SERVICES"),
    ("PARSONS", "2019-05-08", F, "quotazione di Parsons, maggio 2019", "PARSONS GOVERNMENT SERVICES|PARSONS GOVERNMENT SUPPORT SERVICES"),
    ("PAE", "2020-02-10", "2022-02-15", "PAE quotata dal 10/2/2020 al 15/2/2022", "PAE GOVERNMENT SERVICES|PAE APPLIED TECHNOLOGIES|PAE AVIATION AND TECHNICAL SERVICES|PAE NATIONAL SECURITY SOLUTIONS|PAE PROFESSIONAL SERVICES"),
    ("VECTRUS", "2014-09-29", F, "scorporo da Exelis, settembre 2014 (poi V2X)", "VECTRUS SYSTEMS|V2X SYSTEMS|VECTRUS FEDERAL SERVICES GMBH"),
    ("V2X", "2022-07-05", F, "fusione Vectrus-Vertex, 5/7/2022", "V2X AEROSPACE|VERTEX AEROSPACE"),
    ("ACCENTURE", I, F, "controllata di Accenture", "ACCENTURE FEDERAL SERVICES"),
    ("CGI", I, F, "controllata di CGI", "CGI FEDERAL"),
    ("CGI", "2010-08-17", F, "acquisizione di Stanley, agosto 2010", "STANLEY ASSOCIATES"),
    ("CDW", "2013-06-27", F, "quotazione di CDW, giugno 2013", "CDW GOVERNMENT"),
    ("DELL TECHNOLOGIES", "2018-12-28", F, "quotazione delle azioni di classe C di Dell, 28/12/2018", "DELL FEDERAL SYSTEMS|DELL MARKETING"),
    ("HP", I, "2015-11-01", "HP Enterprise Services, controllata di Hewlett-Packard", "HP ENTERPRISE SERVICES|HEWLETT PACKARD FEDERAL"),
    ("HEWLETT PACKARD ENTERPRISE", "2015-11-02", "2017-03-31", "scorporo di HPE, 1/11/2015", "HP ENTERPRISE SERVICES|HEWLETT PACKARD FEDERAL"),
    ("DXC TECHNOLOGY", "2017-04-03", F, "nasce DXC, aprile 2017", "HP ENTERPRISE SERVICES"),
    ("ORACLE", I, F, "controllata di Oracle", "ORACLE AMERICA"),
    ("ORACLE", "2022-06-08", F, "acquisizione di Cerner, 8/6/2022", "ORACLE HEALTH GOVERNMENT SERVICES"),
    ("AT AND T", I, F, "controllata di AT&T", "AT AND T ENTERPRISES|AT AND T TECHNICAL SERVICES"),
    ("VERIZON COMMUNICATIONS", I, F, "controllata di Verizon", "VERIZON BUSINESS NETWORK SERVICES|VERIZON FEDERAL|CELLCO PARTNERSHIP"),
    ("LUMEN TECHNOLOGIES", "2020-09-14", F, "CenturyLink prende il nome Lumen, settembre 2020", "LUMEN TECHNOLOGIES GOVERNMENT SOLUTIONS"),
    ("FEDEX", I, F, "controllata di FedEx", "FEDERAL EXPRESS|FEDEX SUPPLY CHAIN DISTRIBUTION SYSTEM"),
    ("VALERO ENERGY", I, F, "controllata di Valero", "VALERO MARKETING AND SUPPLY"),
    ("CHEVRON", I, F, "controllata di Chevron", "CHEVRON USA"),
    ("ANDEAVOR", I, "2018-09-30", "controllata di Tesoro (poi Andeavor)", "TESORO REFINING AND MARKETING"),
    ("MARATHON PETROLEUM", "2018-10-01", F, "acquisizione di Andeavor, 1/10/2018", "TESORO REFINING AND MARKETING"),
    ("WORLD FUEL SERVICES", I, F, "controllata di World Fuel Services", "WORLD FUEL SERVICES EUROPE|WORLD FUEL SERVICES SINGAPORE PTE|WORLD FUEL SERVICES TRADING FZCO"),
    ("AECOM", I, F, "controllata di AECOM", "AECOM TECHNICAL SERVICES|AECOM GOVERNMENT SERVICES"),
    ("URS", I, "2014-10-16", "controllata di URS", "URS FEDERAL SERVICES|URS GROUP"),
    ("AECOM", "2014-10-17", F, "acquisizione di URS, 17/10/2014", "URS FEDERAL SERVICES|URS GROUP"),
    ("JACOBS ENGINEERING GROUP", I, F, "controllata di Jacobs", "JACOBS TECHNOLOGY|JACOBS GOVERNMENT SERVICES"),
    ("GENERAL ELECTRIC", I, F, "controllata di General Electric", "GE AVIATION SYSTEMS|GE ENGINE SERVICES"),
    ("MAXIMUS", I, F, "controllata di Maximus", "MAXIMUS FEDERAL SERVICES|MAXIMUS FEDERAL TECHNOLOGY SOLUTIONS"),
    ("TELEDYNE TECHNOLOGIES", I, F, "controllata di Teledyne", "TELEDYNE BROWN ENGINEERING|TELEDYNE SCIENTIFIC AND IMAGING|TELEDYNE DEFENSE ELECTRONICS"),
    ("TELEDYNE TECHNOLOGIES", "2021-05-14", F, "acquisizione di FLIR, 14/5/2021", "TELEDYNE FLIR DEFENSE|TELEDYNE FLIR DETECTION"),
    ("EMERGENT BIOSOLUTIONS", I, F, "controllata di Emergent", "EMERGENT BIODEFENSE OPERATIONS LANSING"),
    ("KRATOS DEFENSE AND SECURITY SOLUTIONS", I, F, "controllata di Kratos", "KRATOS TECHNOLOGY AND TRAINING SOLUTIONS|KRATOS UNMANNED AERIAL SYSTEMS"),
    ("CUBIC", I, F, "controllata di Cubic", "CUBIC DEFENSE APPLICATIONS|CUBIC SIMULATION SYSTEMS|CUBIC GLOBAL DEFENCE|CUBIC GLOBAL DEFENSE"),
    ("TETRA TECH", I, F, "controllata di Tetra Tech", "TETRA TECH ES|TETRA TECH EC"),
    ("US FOODS HOLDING", "2016-05-26", F, "quotazione di US Foods, maggio 2016", "US FOODS"),
    ("MERCURY SYSTEMS", I, F, "controllata di Mercury", "MERCURY DEFENSE SYSTEMS"),
    ("ELBIT SYSTEMS", I, F, "controllata di Elbit Systems", "ELBITAMERICA"),
    # aggiunte con i nomi senza legame del 2019-2024, dopo lo scarico completo e sempre prima di ogni prezzo e rendimento
    ("UNITEDHEALTH GROUP", I, F, "controllata di UnitedHealth", "OPTUM PUBLIC SECTOR SOLUTIONS"),
    ("MODERNA", I, F, "controllata di Moderna", "MODERNATX"),
    ("ABBOTT LABORATORIES", I, F, "controllata di Abbott", "ABBOTT RAPID DX NORTH AMERICA"),
    ("ASTRAZENECA", I, F, "controllata di AstraZeneca", "ASTRAZENECA PHARMACEUTICALS"),
    ("OLIN", I, F, "attività munizioni di Olin", "OLIN WINCHESTER"),
    ("LEIDOS HOLDINGS", "2020-01-31", F, "acquisizione di Dynetics, 31/1/2020", "DYNETICS"),
    ("L3HARRIS TECHNOLOGIES", I, F, "attività di Harris, poi L3Harris", "L3HARRIS GLOBAL COMMUNICATIONS"),
    ("TEXTRON", I, F, "controllata di Textron", "TEXTRON AVIATION"),
    ("MCKESSON", I, F, "controllata di McKesson", "MCKESSON MEDICAL SURGICAL GOVERNMENT SOLUTIONS"),
    ("ELBIT SYSTEMS", I, F, "controllata di Elbit Systems", "ELBIT SYSTEMS OF AMERICA NIGHT VISION"),
    ("UNITED TECHNOLOGIES", "2018-11-26", F, "acquisizione di Rockwell Collins, 26/11/2018", "ROCKWELL COLLINS SIMULATION AND TRAINING SOLUTIONS"),
    ("UNITED TECHNOLOGIES", "2020-04-03", F, "BBN, di Raytheon, poi RTX", "RTX BBN TECHNOLOGIES"),
    ("MAXIMUS", I, F, "controllata di Maximus", "MAXIMUS EDUCATION"),
    ("EMERGENT BIOSOLUTIONS", I, F, "controllata di Emergent", "EMERGENT PRODUCT DEVELOPMENT GAITHERSBURG|EMERGENT BIOSOLUTIONS CANADA"),
    ("GLOBALFOUNDRIES", "2021-10-28", F, "quotazione di GlobalFoundries, 28/10/2021", "GLOBALFOUNDRIES US 2"),
    ("ELEVANCE HEALTH", I, F, "controllata di Anthem, poi Elevance", "WELLPOINT FEDERAL SOLUTIONS|CARELON HEALTH FEDERAL SERVICES"),
    ("LABORATORY CORP OF AMERICA HOLDINGS", I, F, "stessa società (Labcorp)", "LABORATORY CORPORATION OF AMERICA"),
    ("WALGREENS BOOTS ALLIANCE", "2014-12-31", F, "nasce Walgreens Boots Alliance, 31/12/2014", "WALGREEN"),
    ("PPD", "2020-02-06", "2021-12-07", "PPD quotata dal 6/2/2020 al 7/12/2021", "PPD DEVELOPMENT"),
    ("PALANTIR TECHNOLOGIES", "2020-09-30", F, "quotazione di Palantir, 30/9/2020", "PALANTIR USG"),
    ("DLH HOLDINGS", I, F, "controllata di DLH", "DLH SOLUTIONS|DLH"),
    ("CVS HEALTH", I, F, "controllata di CVS", "MINUTECLINIC"),
    ("PAR PACIFIC HOLDINGS", I, F, "controllata di Par Pacific", "PAR HAWAII REFINING"),
    ("CALUMET SPECIALTY PRODUCTS PARTNERS", I, F, "raffineria di Calumet", "CALUMET SHREVEPORT FUELS"),
    ("CVR ENERGY", I, F, "raffineria di CVR Energy", "WYNNEWOOD ENERGY"),
    ("MATSON", I, F, "controllata di Matson", "MATSON NAVIGATION"),
    ("AAR", I, F, "controllata di AAR", "AAR GOVERNMENT SERVICES|AAR AIRLIFT GROUP"),
    ("TIMKEN", I, F, "controllata di Timken", "TIMKEN GEARS AND SERVICES"),
    ("JOHNSON CONTROLS INTERNATIONAL", I, F, "controllata di Johnson Controls", "JOHNSON CONTROLS BUILDING AUTOMATION SYSTEMS|JOHNSON CONTROLS GOVERNMENT SYSTEMS"),
    ("CIGNA", "2018-12-20", F, "acquisizione di Express Scripts, 20/12/2018", "EXPRESS SCRIPTS"),
]
H = {"User-Agent": "ricerca-azioni contatto@example.com"}


def sec(url):
    time.sleep(2.1)
    r = requests.get(url, headers=H, timeout=60)
    return r if r.ok else None


def allegato21(cik, fino):
    """Il testo (normalizzato) dell'allegato 21 dell'ultimo 10-K o 20-F depositato entro `fino`, e il suo indirizzo."""
    r = sec(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
    if r is None:
        return "", ""
    j = r.json()
    blocchi = [j["filings"]["recent"]]
    def annuali(b):
        return [(d, a) for f, d, a in zip(b["form"], b["filingDate"], b["accessionNumber"]) if f in ("10-K", "20-F", "40-F") and d <= fino]
    v = annuali(blocchi[0])
    if not v:
        for x in j["filings"].get("files", []):
            if x["filingFrom"] <= fino and (r := sec("https://data.sec.gov/submissions/" + x["name"])) is not None:
                v += annuali(r.json())
    if not v:
        return "", ""
    acc = max(v)[1].replace("-", "")
    base = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/"
    if (r := sec(base + "index.json")) is None:
        return "", ""
    nomi = [x["name"] for x in r.json()["directory"]["item"] if re.search(r"(ex|exhibit|exx?v?)[-_.]?21|(?<![0-9])21[-_.]?1?\.htm", x["name"], re.I) and x["name"].lower().endswith((".htm", ".txt"))]
    if not nomi or (r := sec(base + nomi[0])) is None:
        return "", ""
    testo = re.sub(r"<[^>]+>", "\n", r.text).replace("&amp;", "&").replace("&nbsp;", " ").replace("&#160;", " ")
    return " " + " ".join(G.norma(l) for l in testo.split("\n") if l.strip()) + " ", base + nomi[0]


def main():
    S, L = G.nomi_sec(), G.quotate()
    S = S[S.cik.isin(L.cik)]
    righe, senza, testi = [], [], {}
    for capo, da, a, evento, nomi in E:
        c = S[S.nome == G.norma(capo)]
        vive = L[(L.a >= max(da, "2016-01-01")) & (L.da <= a)].cik
        c = c[c.cik.isin(vive)].sort_values("ultimo")
        if not len(c):
            senza.append((capo, da, a))
            continue
        cik = int(c.cik.iloc[-1])
        if (cik, a) not in testi:
            testi[cik, a] = allegato21(cik, min(a, F))
        testo, url = testi[cik, a]
        for n in nomi.split("|"):
            trovata = f" {G.norma(n)} " in testo
            fonte = f"{evento}; " + (f"nome nell'allegato 21: {url}" if trovata else "nome NON trovato nell'allegato 21 controllato: da conoscenza generale, non verificata su documento")
            righe.append((n, cik, da, a, fonte))
    pd.DataFrame(righe, columns=["destinatario", "cik", "da", "a", "fonte"]).to_csv(G.QUI / "legami_a_mano.csv", index=False)
    print(len(righe), "righe scritte; con allegato 21", sum("nell'allegato 21: http" in r[4] for r in righe), "; capogruppo senza serie:", sorted({s[0] for s in senza}))


if __name__ == "__main__":
    main()
