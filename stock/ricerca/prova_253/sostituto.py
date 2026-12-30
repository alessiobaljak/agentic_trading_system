"""Controllo delle entranti con un sostituto dell'elenco ufficiale: i portafogli depositati alla SEC dal fondo iShares Russell 2000 (IWM), moduli NPORT-P.
Entrato nel fondo = nel portafoglio del 30 giugno e non in quello del 31 marzo dello stesso anno. Confronto per nome della società. Una richiesta al secondo.
Uso: python3 -m stock.ricerca.prova_253.sostituto"""
import re
import xml.etree.ElementTree as ET

import pandas as pd

from stock.ricerca.dati_comuni import DATI as COMUNI
from stock.ricerca.prova_253.cerca_sec import prendi
from stock.ricerca.prova_253.scarica import DATI, QUI

TOGLI = r"\b(inc|incorporated|corp|corporation|co|company|ltd|limited|plc|holdings?|hldgs?|group|the|class [a-c]|cl [a-c]|common stock|new|de|md|nv|sa|trust|reit|lp|llc)\b"


def nome(s):
    s = re.sub(r"/[A-Z]{2,3}/?\s*$", " ", str(s))
    s = re.sub(r"[^a-z0-9 ]", " ", s.lower().replace("&", " and ").replace("'", ""))
    s = re.sub(TOGLI, " ", s)
    return "".join(s.split())


def serie_iwm():
    j = prendi("https://www.sec.gov/files/company_tickers_mf.json").json()
    for r in j["data"]:
        if r[3] == "IWM":
            return r[0], r[1]
    raise RuntimeError("IWM non trovato")


def depositi(serie):
    t = prendi("https://www.sec.gov/cgi-bin/browse-edgar", params={"action": "getcompany", "CIK": serie, "type": "NPORT-P", "count": 100, "output": "atom"}).text
    return re.findall(r"<filing-href>(.*?)</filing-href>", t)


def portafoglio(indice):
    u = indice.rsplit("/", 1)[0] + "/primary_doc.xml"
    x = prendi(u).content
    radice = ET.fromstring(x)
    senza = lambda t: t.rsplit("}", 1)[-1]
    periodo = next(e.text for e in radice.iter() if senza(e.tag) == "repPdDate")
    nomi = []
    for e in radice.iter():
        if senza(e.tag) == "invstOrSec":
            f = {senza(c.tag): c.text for c in e}
            if f.get("assetCat") == "EC":
                nomi.append(f.get("name") if f.get("name") not in (None, "N/A") else f.get("title"))
    return periodo, nomi


def main():
    f = DATI / "iwm_portafogli.parquet"
    if f.exists():
        P = pd.read_parquet(f)
    else:
        cik, serie = serie_iwm()
        R = []
        L = depositi(serie)
        print("serie", serie, "depositi", len(L))
        for u in L:
            data = re.search(r"-(\d{2})-\d{6}", u)
            if data and int(data.group(1)) > 24:
                continue
            periodo, nomi = portafoglio(u)
            if periodo <= "2024-12-31" and periodo[5:7] in ("03", "06"):
                R += [(periodo, n) for n in nomi]
                print(periodo, len(nomi), flush=True)
        P = pd.DataFrame(R, columns=["periodo", "nome"]).drop_duplicates()
        P.to_parquet(f)
    P["k"] = P.nome.map(nome)
    d = pd.concat([pd.read_parquet(g, columns=["cik", "name", "filed"]) for g in sorted((COMUNI / "conti").glob("*.parquet"))]).drop_duplicates(["cik", "name"])
    nomi_cik = d.groupby("cik").name.apply(lambda z: {nome(a) for a in z})
    E = pd.read_csv(QUI / "entranti.csv")
    trova = lambda ks, ins: any(k in ins or (len(k) >= 8 and any(j.startswith(k) or k.startswith(j) for j in ins if len(j) >= 8)) for k in ks)
    R = []
    for anno, z in E.groupby("anno"):
        giu, mar = set(P.k[P.periodo == f"{anno}-06-30"]), set(P.k[P.periodo == f"{anno}-03-31"])
        if not giu or not mar:
            continue
        ks = [nomi_cik.get(c, set()) - {""} for c in z.cik]
        in_giu = [trova(k, giu) for k in ks]
        nuovi = [a and not trova(k, mar) for a, k in zip(in_giu, ks)]
        R.append(dict(anno=anno, entranti_ricostruite=len(z), nel_fondo_al_30_giugno=sum(in_giu), nuove_nel_fondo=sum(nuovi), quota_nuove=round(sum(nuovi) / len(z), 3),
                      nomi_nel_fondo_giugno=len(giu), nuovi_nomi_del_fondo=len({k for k in giu if not trova({k}, mar)})))
    r = pd.DataFrame(R)
    r.to_csv(QUI / "sostituto_elenco.csv", index=False)
    print(r.to_string(index=False))


if __name__ == "__main__":
    main()
