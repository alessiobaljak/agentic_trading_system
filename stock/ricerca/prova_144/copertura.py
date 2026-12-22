"""Prova 144, primo passo: copertura dei simboli degli accordi (eventi della 70) con nomi OpenFIGI (CUSIP dei 13F, prova 48) e nomi
dell'archivio della 134, confermata sui prezzi dell'archivio della 134. NESSUN rendimento: solo date, presenza di barre e prezzo al giorno D.
Lancio: python3 -B stock/ricerca/prova_144/copertura.py   (dalla radice del repository)"""
from __future__ import annotations
import pickle, re, sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd

RADICE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RADICE))
from stock.ricerca.prova_070 import prova as P70                      # noqa: E402
from stock.ricerca.prova_077 import simboli as S77                    # noqa: E402
from stock.ricerca import dati_comuni as dc                             # noqa: E402

R = RADICE / "stock" / "ricerca"
QUI = Path(__file__).resolve().parent


def simbolo_ok(t: str) -> bool:
    return bool(re.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?", str(t)))


def elenco_nomi() -> pd.DataFrame:
    """(simbolo, nome, fonte): OpenFIGI (figi.csv, figi2.csv) e nomi dell'archivio della 134."""
    d48 = R / "prova_048" / "dati"
    a = pd.read_csv(d48 / "figi.csv", dtype=str, keep_default_na=False)
    righe = [(t, n, "figi") for t, n in zip(a["ticker"], a["nome"])]
    b = pd.read_csv(d48 / "figi2.csv", dtype=str, keep_default_na=False)
    for ts, n in zip(b["tickers"], b["nome"]):
        righe += [(t, n, "figi") for t in ts.split()]
    e = pd.read_csv(R / "prova_134" / "dati" / "entita.csv", dtype=str, keep_default_na=False)
    for s, nomi, fondo in zip(e["simbolo"], e["nome"], e["fondo_o_non_azione"]):
        if fondo != "True":
            righe += [(s, n.strip(), "a134") for n in nomi.split("|")]
    d = pd.DataFrame(righe, columns=["simbolo", "nome", "fonte"])
    # quotazioni estere di un titolo uscito: tolta la valuta in coda (CTXSEUR -> CTXS); il prezzo della 134 fa da conferma
    suff = d[(d["fonte"] == "figi") & d["simbolo"].str.fullmatch(r"[A-Z]{1,5}(EUR|USD|CHF|GBP|GBX)")].copy()
    suff["simbolo"] = suff["simbolo"].str[:-3]
    d = pd.concat([d, suff])
    d = d[d["simbolo"].map(simbolo_ok) & (d["nome"] != "")]
    bad = d["nome"].str.upper().map(lambda x: any(w in x for w in ("WARRANT", "-RIGHT", " RIGHTS", " UNIT", " NOTES", "PREFERRED", "%", "-PFD")))
    return d[~bad].drop_duplicates(["simbolo", "nome"]).reset_index(drop=True)


def serie_134(simboli: set[str]) -> dict:
    """Serie (posizioni nel calendario, chiusura non rettificata) di ogni entita' dell'archivio della 134, anche quelle che la 134 non ha
    «scelto» per liquidita': si leggono le barre grezze, non pulito.pkl. Barre a volume zero tolte; un buco di oltre 20 giorni spezza."""
    d134 = R / "prova_134" / "dati"
    cal = pickle.load(open(d134 / "pulito.pkl", "rb"))["cal"]
    e = pd.read_csv(d134 / "entita.csv", dtype=str, keep_default_na=False)
    e = e[e["simbolo"].isin(simboli) & (e["fondo_o_non_azione"] != "True")]
    sim = dict(zip(e["ent"].astype(int), e["simbolo"]))
    pezzi = []
    for ch in pd.read_csv(d134 / "giornalieri_raw.csv.gz", usecols=["ent", "data", "c", "v"], chunksize=2_000_000, parse_dates=["data"]):
        pezzi.append(ch[ch["ent"].isin(sim) & (ch["v"] > 0) & (ch["data"] <= "2024-12-31")])
    b = pd.concat(pezzi).drop_duplicates(["ent", "data"])
    b["p"] = cal.get_indexer(b["data"])
    b = b[b["p"] >= 0]
    out = defaultdict(list)
    viste = defaultdict(set)
    for ent, g in b.sort_values(["ent", "p"]).groupby("ent", sort=False):
        s = sim[ent]
        chiave = (int(g["p"].iloc[0]), int(g["p"].iloc[-1]), len(g))            # la stessa serie sotto due «asof» si tiene una volta
        if chiave not in viste[s]:
            viste[s].add(chiave)
            out[s].append((g["p"].to_numpy(), g["c"].to_numpy(float)))
    # chi la 134 non ha scelto: barre Alpaca per simbolo (quelle della 70/77, o scaricate ora; solo prezzi, fino al 2024)
    mancano = sorted(simboli - set(out))
    senza = QUI / "dati" / "senza_barre.txt"
    note = set(senza.read_text().split()) if senza.exists() else set()

    def scarica(s):
        try:
            dc.barre_alpaca(s, "1Day", "2015-01-01", "2024-12-31", "raw")
        except Exception as ex:                                                   # simbolo rifiutato o rete
            print("errore", s, type(ex).__name__, flush=True)
    da = [s for s in mancano if not P70.percorso(s, "raw").exists() and s not in note]
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(scarica, da))
    nuove_senza = set()
    for s in mancano:
        f = P70.percorso(s, "raw")
        if not f.exists():
            nuove_senza.add(s)
            continue
        r = pd.read_csv(f)
        if not len(r):
            continue
        r["p"] = cal.get_indexer(pd.to_datetime(r["ora"].str[:10]))
        r = r[(r["p"] >= 0) & (r["Volume"] > 0) & (r["Close"] > 0)].sort_values("p")
        if len(r):
            out[s].append((r["p"].to_numpy(), r["Close"].to_numpy(float)))
    senza.write_text("\n".join(sorted(note | nuove_senza)))
    return out, cal


def controlla(p, c, D, nse) -> str:
    """'' se la serie regge i controlli (vuoti, storia, prezzo, fine della serie), altrimenti il motivo. p, D, nse: posizioni nel calendario 134."""
    i = int(np.searchsorted(p, D))
    if i >= len(p) or p[i] != D:
        return "nessun prezzo in D"
    prima = p[max(0, i - 252):i + 1]
    if len(prima) > 1 and np.diff(prima).max() > 21:
        return "vuoto prima di D"
    if i < min(60, max(0, D - 1)):
        return "storia corta"
    if c[i] < 3:
        return "prezzo sotto 3 dollari"
    U = p[-1]
    if nse is not None:
        if U > nse + 21:
            return "scambi oltre 30 giorni dopo la cancellazione"
        if U < nse - 5:
            return "serie finisce prima della cancellazione"
    return ""


# ------------------------------------------------ terza fonte: i «fails to deliver» (simbolo di allora, con il prezzo del giorno prima)
ALTRE_TOLTE = {"CL", "CM", "STK", "SHS", "ORD", "HLDGS", "HLDG", "N", "V", "NEW", "COM"}
FINESTRA_FTD, SCARTO_PREZZO = 365, 0.05


ABBREVIAZIONI = {"PPTY": "PROPERTIES", "PPT": "PROPERTIES", "PROPERTY": "PROPERTIES", "SYS": "SYSTEMS", "PHARMA": "PHARMACEUTICALS",
                 "PHARMACEUTICAL": "PHARMACEUTICALS", "PHARMACEUTCLS": "PHARMACEUTICALS", "FINL": "FINANCIAL", "SVCS": "SERVICES", "MED": "MEDICAL",
                 "INDS": "INDUSTRIES", "BANC": "BANCORP", "TECH": "TECHNOLOGIES", "INTL": "INTERNATIONAL", "COMMUNICATION": "COMMUNICATIONS",
                 "RES": "RESOURCES", "MGMT": "MANAGEMENT", "ENTMT": "ENTERTAINMENT", "PETE": "PETROLEUM", "NATL": "NATIONAL", "ENTERPRISES": "ENTERPRISE"}
STATI = {"DE", "MD", "NV", "NY", "MN", "VA", "PA", "OH", "TX", "CA", "WA", "MA", "NJ", "FL", "GA", "IN", "MI", "WI", "NEW"}


def parole(n) -> frozenset:
    """Nome ridotto: via parentesi e «/DE/», via tutto da «COM», «CMN», «CL A»... in poi (tipo di titolo), abbreviazioni sciolte."""
    s = str(n).upper()
    s = re.sub(r"\(.*?(\)|$)|/[A-Z ]{1,5}/?", " ", s)
    s = re.sub(r"(?<=\s)(COM|CMN|COMMON|CAP STK|CL [A-Z]\b|CLASS [A-Z]\b|ORD|ORDINARY|SHS|SHARES|SPON|SPONSORED|ADR|ADS)\b.*", " ", s)
    s = re.sub(r"[^A-Z0-9]", " ", s)
    parti = [ABBREVIAZIONI.get(w, w) for w in s.split()]
    return frozenset(w for w in S77.pulisci(" ".join(parti)) if w not in ALTRE_TOLTE and w not in STATI)


def leggi_ftd() -> pd.DataFrame:
    import zipfile
    pezzi = []
    for f in sorted((QUI / "dati" / "ftd").glob("cnsfails*.zip")):
        z = zipfile.ZipFile(f)
        righe = [r.split("|") for r in z.read(z.namelist()[0]).decode("latin1").splitlines()[1:]]
        d = pd.DataFrame([(r[0], r[2], r[4], r[5]) for r in righe if len(r) == 6 and r[0].isdigit()], columns=["data", "simbolo", "nome", "prezzo"])
        d["prezzo"] = pd.to_numeric(d["prezzo"], errors="coerce")
        pezzi.append(d)
    d = pd.concat(pezzi, ignore_index=True)
    d = d[d["simbolo"].str.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?")]
    d["data"] = pd.to_datetime(d["data"], format="%Y%m%d")
    bad = d["nome"].str.contains(r"WARRANT|\bWT\b|RIGHT|\bUNIT|NOTE|PREFERRED|\bPFD\b|%", regex=True)
    return d[~bad].sort_values("data").reset_index(drop=True)


def candidati_ftd(eventi: pd.DataFrame, ftd: pd.DataFrame) -> list[dict]:
    """Per ogni evento: simboli il cui nome FTD nell'anno prima di D somiglia al nome della societa' (>=0,80 sulle parole)."""
    nomi = ftd[["nome"]].drop_duplicates()
    ins = {n: parole(n) for n in nomi["nome"]}
    ix = defaultdict(set)
    for n, p in ins.items():
        for w in p:
            ix[w].add(n)
    per_nome = {n: g for n, g in ftd.groupby("nome", sort=False)}
    out = []
    for societa, data_D in zip(eventi["societa"], eventi["data_D"]):
        x, D = parole(societa), pd.Timestamp(data_D)
        cand = {}
        for n in sorted(set().union(*[ix.get(w, set()) for w in x])) if x else []:
            sim = len(x & ins[n]) / len(x | ins[n])
            if sim >= 0.80:
                g = per_nome[n]
                g = g[(g["data"] <= D) & (g["data"] > D - pd.Timedelta(days=FINESTRA_FTD))]
                for s, h in g.groupby("simbolo"):
                    if s not in cand or sim > cand[s][0]:
                        cand[s] = (sim, h[["data", "prezzo"]])
        out.append(cand)
    return out


def prezzo_conferma(serie_s, righe: pd.DataFrame, cal) -> bool:
    """Il prezzo FTD e' la chiusura del giorno prima: mediana dello scarto dalla chiusura grezza della 134 entro il 5%."""
    righe = righe.dropna()
    for p, c in serie_s:
        scarti = []
        for g, q in zip(righe["data"], righe["prezzo"]):
            i = int(np.searchsorted(p, cal.searchsorted(g))) - 1
            if i >= 0 and q > 0:
                scarti.append(abs(c[i] / q - 1))
        if scarti and np.median(scarti) <= SCARTO_PREZZO:
            return True
    return False


def main() -> None:
    cal70 = P70.calendario()
    ev = pd.read_csv(R / "prova_077" / "risultati" / "simboli_eventi.csv", keep_default_na=False)
    soc = {s["cik"]: s for s in P70.leggi_societa()}
    el = elenco_nomi()
    ix, ins = S77.indice_parole(el)
    cand = []
    for n in ev["societa"]:
        c = S77.candidati_nome(n, el.assign(simbolo=el.index), ix, ins)          # indici di riga
        cand.append([(el.at[i, "simbolo"], sim, el.at[i, "fonte"]) for i, sim in c])
    cftd = candidati_ftd(ev, leggi_ftd())
    serie, cal = serie_134({s for c in cand for s, _, _ in c} | set(ev["simbolo_A"]) | {s for c in cftd for s in c})

    def pos(g):
        return int(cal.searchsorted(pd.Timestamp(g)))
    righe = []
    for k, e in ev.iterrows():
        D = pos(e["data_D"])
        acc = next(m[2] for m in soc[e["cik"]]["moduli"] if m[0] == e["modulo"] and m[1] == e["deposito"])
        nse = P70.primo_nse(soc[e["cik"]], acc)
        nse = pos(nse) if nse and pd.Timestamp(nse) <= pd.Timestamp("2024-11-29") else None

        def buoni(simboli):
            return {s for s in simboli if any(controlla(p, c, D, nse) == "" for p, c in serie.get(s, []))}
        per_fonte = {}
        for f in ("figi", "a134"):
            b = buoni({s for s, _, ff in cand[k] if ff == f})
            if len(b) > 1:                                              # pari merito: solo la somiglianza massima
                top = max(sim for s, sim, ff in cand[k] if ff == f and s in b)
                b = {s for s, sim, ff in cand[k] if ff == f and s in b and abs(sim - top) < 1e-12}
            per_fonte[f] = next(iter(b)) if len(b) == 1 else ""
        nomi = {x for x in per_fonte.values() if x}
        N = next(iter(nomi)) if len(nomi) == 1 else ""
        A = next(iter(buoni({e["simbolo_A"]})), "") if e["simbolo_A"] else ""
        finale = N if N else (A if not nomi else "")
        if N and A and N != A:
            finale = ""
        b = {s for s, (sim, h) in cftd[k].items() if s in buoni([s]) and prezzo_conferma(serie[s], h, cal)}
        if len(b) > 1:
            top = max(cftd[k][s][0] for s in b)
            b = {s for s in b if cftd[k][s][0] == top}
        F = next(iter(b)) if len(b) == 1 else ""
        unito = F if F else finale                                 # prima il simbolo di allora (FTD), poi le altre due fonti
        if F and finale and F != finale:
            unito = ""
        righe.append((e["cik"], e["societa"], e["data_D"], e["simbolo_A"], per_fonte["figi"], per_fonte["a134"], A, N, finale, bool(nse), F, unito))
    t = pd.DataFrame(righe, columns=["cik", "societa", "data_D", "A_documento", "figi", "nome_134", "A_valido", "per_nome", "finale", "ha_25NSE", "ftd", "unito"])
    t.to_csv(QUI / "copertura_eventi.csv", index=False)
    t["anno"] = t["data_D"].str[:4]
    tot = len(t)
    for col in ("A_valido", "figi", "nome_134", "per_nome", "finale"):
        print(f"{col:10s} {int((t[col] != '').sum()):5d} su {tot} = {(t[col] != '').mean():.1%}")
    due = t[(t["A_valido"] != "") & (t["per_nome"] != "")]
    print("accordo documento/nome:", f"{(due['A_valido'] == due['per_nome']).mean():.1%} su {len(due)}")
    print(f"ftd        {int((t['ftd'] != '').sum()):5d} su {tot} = {(t['ftd'] != '').mean():.1%}")
    print(f"unito      {int((t['unito'] != '').sum()):5d} su {tot} = {(t['unito'] != '').mean():.1%}")
    due = t[(t["ftd"] != "") & (t["A_valido"] != "")]
    print("accordo ftd/documento:", f"{(due['ftd'] == due['A_valido']).mean():.1%} su {len(due)}")
    due = t[(t["ftd"] != "") & (t["per_nome"] != "")]
    print("accordo ftd/nome:", f"{(due['ftd'] == due['per_nome']).mean():.1%} su {len(due)}")
    print({a: round(float((g != '').mean()), 3) for a, g in t.groupby("anno")["unito"]})
    q = t.groupby("anno")["finale"].apply(lambda x: f"{int((x != '').sum())}/{len(x)}={(x != '').mean():.0%}")
    print(q.to_dict())
    u = t[t["ha_25NSE"]]
    print("solo eventi con 25-NSE (usciti davvero):", f"{(u['finale'] != '').mean():.1%} su {len(u)}")


if __name__ == "__main__":
    main()
