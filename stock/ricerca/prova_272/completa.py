"""Controllo di completezza del pannello giornaliero e scarico di ciò che manca (mai oltre il 31/12/2024). Al massimo 24 richieste al minuto.
Uso: python3 -m stock.ricerca.prova_272.completa mensili | cerca"""
import os, sys, time
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca.simboli import simboli_noti

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
C = D / "p272"
URL = "https://data.alpaca.markets/v2/stocks/"
ULTIMA = [0.0]


def chiedi(percorso, par):
    for k in range(60):
        attesa = 2.5 - (time.time() - ULTIMA[0])
        if attesa > 0:
            time.sleep(attesa)
        ULTIMA[0] = time.time()
        try:
            r = requests.get(URL + percorso, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(10); continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(5 + k); continue
        raise ValueError(f"{r.status_code} {r.text[:120]}")
    raise RuntimeError("troppi tentativi")


def barre(simboli, tf, adj, inizio="2016-01-01", fine="2024-12-31", **altro):
    righe, tok = [], None
    while True:
        p = dict(symbols=",".join(simboli), timeframe=tf, start=inizio, end=fine, limit=10000, adjustment=adj, feed="sip", **altro)
        if tok:
            p["page_token"] = tok
        try:
            j = chiedi("bars", p)
        except ValueError:
            if len(simboli) == 1:
                return []
            m = len(simboli) // 2
            return barre(simboli[:m], tf, adj, inizio, fine, **altro) + barre(simboli[m:], tf, adj, inizio, fine, **altro)
        for s, L in (j.get("bars") or {}).items():
            righe += [(s, b["t"][:10], b["o"], b["c"], b["v"], b.get("vw") or b["c"]) for b in L]
        tok = j.get("next_page_token")
        if not tok:
            return righe


COL = ["sim", "g", "o", "c", "v", "vw"]


def mensili():
    C.mkdir(exist_ok=True)
    f = C / "mensili_noti.parquet"
    if f.exists():
        return
    # si chiedono solo le società del legame con la SEC che non stanno già nei mensili in casa, nei file per simbolo o nel pannello
    leg = {str(x).split("#")[0] for x in pd.read_parquet(D / "legame.parquet", columns=["sim"]).sim}
    gia = set(pd.read_csv(D / "mensili_tutti.csv.gz", usecols=["simbolo"], keep_default_na=False).simbolo)
    gia |= {p.name.split("_")[1] for p in D.glob("alpaca_*_1Day_2015-01-01_2024-12-31_raw.csv.gz")}
    gia |= set(pd.read_parquet(D / "p176d_barre.parquet", columns=["col"]).col.str.split("~").str[0])
    S = sorted((set(simboli_noti()) & leg) - gia); R = []; t0 = time.time()
    for i in range(0, len(S), 200):
        R += barre(S[i:i + 200], "1Month", "raw")
        print("mensili", i, len(S), len(R), round(time.time() - t0), flush=True)
    d = pd.DataFrame(R, columns=COL); d = d[d.g <= "2024-12-31"]; d.to_parquet(f)
    print("fatto", len(S), "simboli,", d.sim.nunique(), "con barre,", len(d), "righe,", round(time.time() - t0), "secondi")


def cerca():
    """Simboli con un mese liquido il cui controvalore mensile non si ritrova (entro 3%) in nessuna serie del pannello."""
    m = pd.read_parquet(C / "mensili_noti.parquet")
    h = pd.read_csv(D / "mensili_tutti.csv.gz", keep_default_na=False, na_values={"PrezzoMedio": [""]})       # mensili già in casa («all»)
    h = pd.DataFrame(dict(sim=h.simbolo, g=h.ora.str[:10], v=h.Volume, vw=h.PrezzoMedio.fillna(h.Close)))
    m = pd.concat([m[["sim", "g", "v", "vw"]], h]).drop_duplicates(["sim", "g"]); m = m[m.v > 0]
    m["mese"] = m.g.str[:7]; m["dol"] = m.v * m.vw
    p = pd.read_parquet(D / "p176d_barre.parquet", columns=["col", "data", "dollari", "v_a"]); p = p[p.v_a > 0]
    p["mese"] = p.data.dt.strftime("%Y-%m")
    q = p.groupby(["mese", "col"]).dollari.sum()
    soglia = q.groupby(level=0).apply(lambda x: x.nlargest(700).min())
    big = m[m.dol >= m.mese.map(soglia)]
    q = q.reset_index(); q["sim"] = q.col.str.split("~").str[0]
    stesso = set(zip(q.mese, q.sim))                                   # stesso simbolo presente quel mese
    per_mese = {k: (x.dollari.values[np.argsort(x.dollari.values)], x.col.values[np.argsort(x.dollari.values)]) for k, x in q.groupby("mese")}

    def simili(mese, v):
        a, c = per_mese[mese]; i, j = np.searchsorted(a, [v * 0.99, v * 1.01])
        return set(c[i:j])

    righe = {}
    for s, x in big.groupby("sim"):
        resto = [(a, b) for a, b in zip(x.mese, x.dol) if (a, s) not in stesso]
        if len(resto) < 2:
            continue
        L = [simili(a, b) for a, b in resto]
        from collections import Counter
        conta = Counter(c for z in L for c in z)
        col, n = conta.most_common(1)[0] if conta else ("", 0)
        # coperto solo se UNA stessa colonna torna in quasi tutti i mesi (un controvalore simile per caso non basta)
        scoperti = sum(col not in z for z in L) if n >= 0.6 * len(L) else len(L)
        if scoperti >= 2:
            righe[s] = (len(x), len(x) - scoperti)
    manca = pd.DataFrame.from_dict(righe, orient="index", columns=["size", "sum"]); manca.index.name = "sim"
    elenco = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).set_index("simbolo").nome
    out = manca.assign(mesi_mancanti=manca["size"] - manca["sum"], nome=[elenco.get(s, "") for s in manca.index])
    out.sort_values("mesi_mancanti", ascending=False).to_csv(C / "mancanti_mensili.csv")
    print("simboli con mesi liquidi (primi 700) assenti dal pannello:", len(out), "| mesi:", int(out.mesi_mancanti.sum()))


# le società (non i fondi) dell'elenco dei mancanti, più quelle trovate confrontando i file per simbolo giorno per giorno (LLL, ESV, TOT)
SOCIETA = ("FISV MRSH BNY VMRK DOW ECA PPLI TTE TOT DWDP DJT FSR JOYY FIRY SKLZ HTZ CHRD WSC OPLN OWL AMR SXL ACHR STEM MULN "
           "AYRO CCIV GOEV STPK RRX SSS SI LLL ESV").split()


def giorni():
    R = {a: barre(SOCIETA, "1Day", a) for a in ("raw", "all")}
    r = pd.DataFrame(R["raw"], columns=COL); a = pd.DataFrame(R["all"], columns=COL)
    d = a[["sim", "g", "o", "c"]].rename(columns={"o": "o_a", "c": "c_a"}).merge(r[["sim", "g", "c", "v", "vw"]].rename(columns={"c": "c_r"}), on=["sim", "g"])
    d = d[d.g <= "2024-12-31"]; d.to_parquet(C / "giorni_mancanti.parquet")
    print("barre giornaliere scaricate", len(d), "per", d.sim.nunique(), "simboli di", len(SOCIETA))


if __name__ == "__main__":
    {"mensili": mensili, "cerca": cerca, "giorni": giorni}[sys.argv[1]]()
    sys.stdout.flush()
    os._exit(0)
