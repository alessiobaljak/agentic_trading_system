"""Revisione della prova 210: documenti SEC riscaricati (SC TO-I, modifiche e prospetti). Al massimo 2 richieste al secondo.
Uso: python3 scarica_sec.py moduli | prospetti"""
import html, json, re, sys, time
from pathlib import Path
import requests
D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p210_revisione/sec")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
# nome: cik della madre, da, a, cik di chi registra le azioni (prospetto)
O = {"MCD06": (63908, "2006-09-01", "2006-11-10", 1058090), "HAL07": (45012, "2007-02-25", "2007-05-10", 1357615), "MET08": (1099219, "2008-08-01", "2008-10-10", 898174),
     "PG08": (80424, "2008-10-01", "2008-12-10", 91419), "PFE13": (78003, "2013-05-15", "2013-07-20", 1555280), "WY14": (106535, "2014-05-15", "2014-07-30", 1561680),
     "DHR15": (313616, "2015-05-10", "2015-08-10", 1078075), "GE15": (40545, "2015-10-10", "2015-12-10", 1601712), "BAX16": (10456, "2016-04-15", "2016-06-10", 1620546),
     "LMT16": (936468, "2016-07-05", "2016-09-10", 1336920), "PG16": (80424, "2016-08-25", "2016-10-30", 1024305), "CBS17": (813828, "2017-10-10", "2017-12-10", 1067837),
     "FTV18": (1659166, "2018-08-20", "2018-10-30", 1374535), "LLY19": (59478, "2019-02-01", "2019-04-10", 1739104), "DHR19": (313616, "2019-11-10", "2020-01-10", 1757073),
     "MCK20": (927653, "2020-02-01", "2020-04-10", 1756497), "ECL20": (31462, "2020-04-25", "2020-07-01", 1723089), "DD20": (1666700, "2020-12-20", "2021-03-01", 51253),
     "MMM22": (66740, "2022-08-01", "2022-10-01", 711377), "JNJ23": (200406, "2023-07-15", "2023-09-15", 1944048), "CMI24": (26172, "2024-02-10", "2024-04-15", 1921963)}


def get(u):
    for _ in range(4):
        time.sleep(0.55); r = requests.get(u, headers=UA, timeout=90)
        if r.status_code == 200: return r.text
        time.sleep(3)
    return ""


def testo(h):
    h = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", h); h = re.sub(r"(?i)</(p|div|tr|h\d)>|<br[^>]*>", "\n", h)
    return re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t\r\xa0]+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))))


def elenco(cik, tipo, da, a):
    t = get(f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}&type={tipo}&dateb={a.replace('-', '')}&owner=include&count=100&output=atom")
    g = lambda e, k: (re.search(rf"<{k}>(.*?)</{k}>", e) or ["", ""])[1]
    return sorted((g(e, "filing-date"), g(e, "filing-type"), g(e, "filing-href")) for e in re.findall(r"(?s)<entry>(.*?)</entry>", t) if g(e, "filing-date") >= da)


def scarica(n, righe, tipi=None):
    k = 0
    for d, forma, href in righe:
        pag = get(href)
        for tr in re.findall(r"(?s)<tr[^>]*>(.*?)</tr>", pag):
            c = [re.sub("<[^>]+>", "", x).strip() for x in re.findall(r"(?s)<td[^>]*>(.*?)</td>", tr)]; m = re.search(r'href="(?:/ix\?doc=)?(/Archives/[^"]+\.(?:html?|txt))"', tr)
            if len(c) < 5 or not m or "FILING FEE" in c[3].upper() or (not c[0].isdigit()): continue
            if tipi and not c[3].startswith(tipi): continue
            f = D / f"{n}_{d}_{forma.replace(' ', '').replace('/', '')}_{href.split('/')[-1][:20][-6:]}_{re.sub('[^A-Za-z0-9]', '', c[3])}_{c[0]}.txt"
            if not f.exists(): f.write_text(testo(get("https://www.sec.gov" + m[1])))
            k += 1
    return k


if __name__ == "__main__":
    for n, (cik, da, a, sub) in O.items():
        if sys.argv[1] == "moduli": print(n, scarica(n, elenco(cik, "SC+TO-I", da, a)), end="; ", flush=True)
        else:
            r = [x for c in {sub, cik} for x in elenco(c, "424B", da, a)]; r = [x for x in r if x[1] in ("424B3", "424B4", "424B1", "424B5")]
            r = [x for x in r if sub != 40545][:6]; print(n, [(x[0], x[1]) for x in r], scarica(n, r, ("424",)), flush=True)
