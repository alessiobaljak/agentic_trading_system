"""Prova 254: quante entranti previste compaiono nell'elenco vero di MTUM (moduli N-PORT, serie S000040316). Solo depositi fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_254.nport  ->  nport.csv; dati/p254/nport.parquet"""
import re, time
import numpy as np, pandas as pd, requests
from stock.ricerca.prova_254 import liste as l

UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
ELENCO = "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=S000040316&type=NPORT-P&count=100&output=atom"


def chiedi(u):
    time.sleep(2); r = requests.get(u, headers=UA, timeout=120); r.raise_for_status(); return r.text


def scarica():
    f = l.P / "nport.parquet"
    if f.exists(): return pd.read_parquet(f)
    a = chiedi(ELENCO); R = []
    for e in re.findall(r"(?s)<entry>(.*?)</entry>", a):
        data = re.search(r"<filing-date>([^<]+)", e).group(1); href = re.search(r"<filing-href>([^<]+)", e).group(1)
        if data > "2024-12-31": continue
        x = chiedi(href.rsplit("/", 1)[0] + "/primary_doc.xml"); periodo = re.search(r"<repPdDate>([^<]+)", x).group(1)
        for s in re.findall(r"(?s)<invstOrSec>(.*?)</invstOrSec>", x):
            g = lambda t: (re.search(rf"<{t}>([^<]*)</{t}>", s) or [None, ""])[1]
            if g("assetCat") != "EC": continue
            R.append(dict(periodo=periodo, deposito=data, nome=g("name"), cusip=g("cusip"), quote=float(g("balance") or 0), valore=float(g("valUSD") or 0)))
    d = pd.DataFrame(R); d = d[d.periodo <= "2024-12-31"].sort_values(["periodo", "deposito"]); d = d[d.deposito == d.groupby("periodo").deposito.transform("max")]
    d.to_parquet(f); return d


def parole(s):
    return set(re.sub(r"[^A-Z0-9 ]", "", str(s).upper()).split()) - {"INC", "CORP", "CO", "PLC", "LTD", "THE", "CLASS", "A", "B", "C", "GROUP", "HOLDINGS", "HOLDING", "COMPANY", "COM", "NEW", "DE"}


def main():
    d = scarica(); o = pd.read_pickle(l.P / "pannello.pkl"); C = o["T"]["c_r"]; cik = o["cik"]; soc = o["soc"]
    nomi = {k: parole(soc["name"].get(c, "")) for k, c in cik.items() if not pd.isna(c)}
    veri = {}; persi = {}
    for p, x in d.groupby("periodo"):
        g = C.index[C.index <= p][-1]; c = C.loc[g].to_numpy("float64"); presi = set(); n = 0
        for r in x.itertuples():
            if r.quote <= 0: continue
            prezzo = r.valore / r.quote; v = np.flatnonzero(np.abs(c / prezzo - 1) < 0.0006); cand = [C.columns[j] for j in v]; par = parole(r.nome)
            voto = sorted(((len(par & nomi.get(k, set())) / max(1, len(par)), k) for k in cand), reverse=True)
            if voto and (voto[0][0] > 0 or len(cand) == 1): k = voto[0][1]
            else:                                                                  # prezzo non trovato: solo il nome
                v2 = sorted(((len(par & q) / max(1, len(par | q)), k) for k, q in nomi.items() if par & q and C[k].loc[g] > 0), reverse=True)
                if not v2 or v2[0][0] < 0.6: n += 1; continue
                k = v2[0][1]
            presi.add(cik.get(k) if not pd.isna(cik.get(k, pd.NA)) else k)
        veri[p] = presi; persi[p] = (n, len(x))
    ev = pd.read_csv(l.Q / "eventi.csv"); ev = ev[ev.tipo == "msci"]; P = sorted(veri); R = []
    for e in ev.itertuples():
        dopo = [p for p in P if p > e.ribilanciamento and (pd.Timestamp(p) - pd.Timestamp(e.ribilanciamento)).days < 100]
        prima = [p for p in P if p < e.ribilanciamento and (pd.Timestamp(e.ribilanciamento) - pd.Timestamp(p)).days < 100]
        if not dopo or not prima: continue
        ent = [cik[k] for k in e.entranti.split()]; lista = [cik[k] for k in e.lista.split()]; a, b = veri[dopo[0]], veri[prima[-1]]
        R.append(dict(ribilanciamento=e.ribilanciamento, elenco_prima=prima[-1], elenco_dopo=dopo[0], entranti=len(ent), presenti_dopo=sum(c in a for c in ent), assenti_prima_e_presenti_dopo=sum(c in a and c not in b for c in ent),
                      gia_presenti_prima=sum(c in b for c in ent), lista=len(lista), lista_nel_fondo=sum(c in a for c in lista), titoli_fondo=len(a), entrati_davvero=len(a - b), entrati_davvero_previsti=len((a - b) & set(ent)),
                      posizioni_non_riconosciute=persi[dopo[0]][0]))
    r = pd.DataFrame(R); r.to_csv(l.Q / "nport.csv", index=False)
    print(r.drop(columns=["elenco_prima", "lista"]).to_string(index=False))
    t = r.sum(numeric_only=True)
    print(f"TOTALE presenti dopo {t.presenti_dopo}/{t.entranti} = {t.presenti_dopo / t.entranti:.1%}; nuove vere {t.assenti_prima_e_presenti_dopo}/{t.entranti} = {t.assenti_prima_e_presenti_dopo / t.entranti:.1%}; "
          f"lista nel fondo {t.lista_nel_fondo / t.lista:.1%}; entrati veri previsti {t.entrati_davvero_previsti / t.entrati_davvero:.1%}")


if __name__ == "__main__": main()
