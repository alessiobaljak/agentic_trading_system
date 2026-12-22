"""Prova 136: per ogni finestra, universo ammissibile, serie corrette (errori di rettifica di Alpaca, scorpori), perdita dell'anno.
Nessun rendimento di finestra qui sotto `prepara(..., solo_selezione)` viene usato per scegliere: la scelta usa dati fino al sesto ultimo giorno.
Lancio della sola selezione (nomi e perdite, senza rendimenti di finestra):
    PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_136.universo"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.prova_136 import scarica as S

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"
BUCO_MAX = 60          # giorni di borsa senza scambi: un'altra società sullo stesso simbolo (regola della prova 131)
FONDI_CHIUSI = (r"Tortoise .*(Infrastructure|Midstream|Energy|Pipeline|Fund)|Kayne Anderson|ClearBridge|Cushing|Neuberger|Nuveen|"
                r"BlackRock .*Trust|Gabelli|Eaton Vance|PIMCO|MLP .*Fund")
SOGLIA_F = 0.02        # rettifica: differenza fra movimento rettificato e non rettificato oltre il 2%


class Operazioni:
    def __init__(self):
        o = json.loads((S.P131 / "operazioni.json").read_text())
        self.split, self.spin, self.div, self.cambi = {}, {}, {}, []
        for k in ("forward_splits", "reverse_splits"):
            for e in o.get(k, []):
                self.split.setdefault(e["symbol"], []).append((pd.Timestamp(e["ex_date"]), e["new_rate"] / e["old_rate"], k))
        for e in o.get("unit_splits", []):
            for s in {e.get("old_symbol"), e.get("new_symbol")} - {None}:
                self.split.setdefault(s, []).append((pd.Timestamp(e["effective_date"]), e["new_rate"] / e["old_rate"], "unit"))
        for e in o.get("stock_dividends", []):
            r = e.get("rate") or 0
            f = r if r >= 1 else 1 + r
            self.split.setdefault(e["symbol"], []).append((pd.Timestamp(e["ex_date"]), f, "stock_dividend"))
        for e in o.get("spin_offs", []):
            self.spin.setdefault(e["source_symbol"], []).append(
                (pd.Timestamp(e["ex_date"]), e["new_rate"] / e["source_rate"], e["new_symbol"]))
        for e in o.get("cash_dividends", []):
            self.div.setdefault(e["symbol"], []).append((pd.Timestamp(e["ex_date"]), e["rate"]))
        self.vicini: dict[str, list] = {}
        for e in o.get("name_changes", []):
            d = pd.Timestamp(e["process_date"])
            a, b = e["old_symbol"], e["new_symbol"]
            if a != b:
                self.vicini.setdefault(a, []).append((b, d))
                self.vicini.setdefault(b, []).append((a, d))

    def alias(self, s: str, da: pd.Timestamp) -> set:
        fatti, coda = {s}, [s]
        while coda:
            x = coda.pop()
            for y, d in self.vicini.get(x, []):
                if d >= da and y not in fatti:
                    fatti.add(y)
                    coda.append(y)
        return fatti


def scorpori_prezzi() -> dict:
    f = DATI / "scorpori.csv"
    if not f.exists():
        return {}
    d = pd.read_csv(f, dtype={"nuovo": str}, keep_default_na=False)
    return {(x.nuovo, x.ex_date): float(x.chiusura) for x in d.itertuples()}


def larga(f: pd.DataFrame, col: str, cal) -> pd.DataFrame:
    return f.pivot_table(index="data", columns="simbolo", values=col).reindex(cal)


def rettifiche_spostate(rr, sr, giorni, registro, sym, finestra):
    """Rettifiche grandi (oltre |log| 0,25) sbagliate di Alpaca: se il movimento non rettificato è più vicino a zero di quello rettificato,
    la rettifica non è un frazionamento di quel giorno. Se entro 5 sedute c'è il salto non rettificato che la compensa, la si sposta lì
    (data sbagliata); altrimenti si usa il movimento non rettificato."""
    sr = sr.copy()
    for k in range(1, len(rr)):
        f = sr[k] / rr[k]
        if abs(np.log(f)) <= 0.25 or abs(np.log(rr[k])) >= abs(np.log(sr[k])):
            continue
        vic = [j for j in range(max(1, k - 5), min(len(rr), k + 6))
               if j != k and abs(np.log(rr[j])) > 0.25 and abs(np.log(rr[j] * f)) < 0.35 and abs(sr[j] / rr[j] - 1) < 0.02]
        tipo = "rettifica di Alpaca senza salto nel prezzo: usato il movimento non rettificato"
        if vic:
            j = min(vic, key=lambda j: abs(np.log(rr[j] * f)))
            sr[j] = rr[j] * f
            tipo = f"rettifica di Alpaca con data sbagliata: spostata al {giorni[j].date()}"
        registro.append({"finestra": finestra, "simbolo": sym, "data": str(giorni[k].date()), "grezzo": round(float(rr[k]), 4),
                         "rettificato": round(float(sr[k]), 4), "usato": round(float(rr[k]), 4), "tipo": tipo})
        sr[k] = rr[k]
    return sr


def yahoo_correggi(r, giorni, sym, finestra, registro):
    """Controllo con Yahoo (chiusure corrette per frazionamenti e scorpori), solo se è lo stesso titolo (90% dei giorni entro il 2%):
    nei giorni che differiscono di oltre il 10% si usa il movimento di Yahoo."""
    f = DATI / "yahoo_sel" / f"yahoo_{sym.replace('.', '-')}.csv"
    if not f.exists():
        return r, "non chiesto"
    d = pd.read_csv(f, index_col=0, parse_dates=True)
    if not len(d) or "Close" not in d:
        return r, "Yahoo non ha la serie"
    c = d["Close"].astype(float).reindex(giorni)
    y = (c / c.shift(1)).to_numpy()
    y[0] = 1.0
    com = ~np.isnan(y[1:]) & ~np.isnan(r[1:])
    if com.sum() < 60 or (np.abs(y[1:][com] - r[1:][com]) < 0.02).mean() < 0.9:
        return r, "Yahoo: altro titolo o serie troppo corta"
    out = r.copy()
    for k in range(1, len(r)):
        if not np.isnan(y[k]) and (np.isnan(r[k]) or abs(y[k] - r[k]) > 0.10):
            registro.append({"finestra": finestra, "simbolo": sym, "data": str(giorni[k].date()), "grezzo": round(float(r[k]), 4),
                             "rettificato": round(float(y[k]), 4), "usato": round(float(y[k]), 4),
                             "tipo": "differenza con Yahoo oltre il 10%: usato Yahoo"})
            out[k] = y[k]
    return out, "controllato"


def correggi(rr, sr, giorni, alias, op: Operazioni, sp_px, raw, sym, finestra, registro):
    """rr, sr: rapporto fra chiusure successive (grezzo, rettificato per frazionamenti) sui giorni con scambi. Torna il rapporto corretto."""
    out = rr.copy()
    eventi = [e for a in alias for e in op.split.get(a, [])]
    spin = [e for a in alias for e in op.spin.get(a, [])]
    usati = set()
    for k in range(1, len(giorni)):
        prima, oggi = giorni[k - 1], giorni[k]
        a, b = rr[k], sr[k]
        f = b / a
        tol = pd.Timedelta(days=5)
        vic = [(i, e) for i, e in enumerate(eventi) if prima - tol < e[0] <= oggi + tol and i not in usati]
        sv = [e for e in spin if prima < e[0] <= oggi]
        tipo, val = None, a
        if abs(f - 1) > SOGLIA_F:
            m = [(i, e) for i, e in vic if abs(np.log(f / e[1])) < 0.04]
            if m:
                usati.add(m[0][0]); val = b
            elif sv:
                val, tipo = b, "scorporo già nella rettifica di Alpaca"
                sv = []
            elif abs(a - 1) < 0.25 and abs(np.log(b)) > abs(np.log(a)):
                val, tipo = a, "rettifica sbagliata di Alpaca: usato il movimento non rettificato"
            elif abs(b - 1) < 0.35:
                val, tipo = b, "frazionamento non in elenco: usata la rettifica di Alpaca"
            else:
                val, tipo = np.nan, "rettifica non risolvibile: titolo escluso"
        elif abs(np.log(a)) > 0.3:
            m = [(i, e) for i, e in vic if abs(np.log(e[1])) > 0.15 and abs(np.log(a * e[1])) < 0.3 and abs((e[0] - oggi).days) <= 4]
            if m:
                usati.add(m[0][0]); val, tipo = a * m[0][1][1], "frazionamento non rettificato da Alpaca: applicato quello in elenco"
            else:
                val = a
                if a < 0.55 or a > 1.8:
                    tipo = "movimento grande senza operazione in elenco: tenuto"
        for ex, q, nuovo in sv:           # scorporo: si aggiunge il valore delle azioni ricevute
            p = sp_px.get((nuovo, str(ex.date())))
            if p is None:
                tipo = f"scorporo di {nuovo} senza prezzo: non corretto"
            else:
                val = val + q * p / raw[k - 1]
                tipo = f"scorporo di {nuovo}: aggiunto {q * p / raw[k - 1]:.3f} del prezzo di prima"
        if tipo:
            registro.append({"finestra": finestra, "simbolo": sym, "data": str(oggi.date()), "grezzo": round(float(a), 4),
                             "rettificato": round(float(b), 4), "usato": None if np.isnan(val) else round(float(val), 4), "tipo": tipo})
        out[k] = val
    return out


def finestra(nome, mese, y, primo, sesto, quinto, u10, u20, cal, el, op, sp_px, registro, conteggi):
    """Torna dict con l'universo ammissibile: simbolo, perdita, serie corretta (rapporti giornalieri), dividendi."""
    a = S.leggi(DATI / f"a_{nome}_raw.csv.gz")
    b = S.leggi(DATI / f"a_{nome}_split.csv.gz")
    for d in (a, b):
        d["data"] = pd.to_datetime(d["data"])
    fine = a["data"].max()
    giorni = cal[(cal >= primo) & (cal <= fine)]
    R, V, C = larga(a, "chiusura", giorni), larga(a, "volume", giorni), larga(b, "chiusura", giorni)
    R = R.where(V > 0)
    C = C.reindex(columns=R.columns).where(V > 0)
    i6 = giorni.get_loc(sesto)
    g63 = R.iloc[max(0, i6 - 62):i6 + 1]
    med = (g63 * V.iloc[max(0, i6 - 62):i6 + 1]).fillna(0.0).median()
    ok = (R.loc[sesto] >= 5) & (med >= 1e6) & (med <= 2e7) & R.iloc[:5].notna().any()
    conteggi_f = {"finestra": nome, "con_filtri_al_sesto_ultimo": int(((R.loc[sesto] >= 5) & (med >= 1e6) & (med <= 2e7)).sum()),
                  "senza_chiusura_di_inizio_anno": int((((R.loc[sesto] >= 5) & (med >= 1e6) & (med <= 2e7)) & ~R.iloc[:5].notna().any()).sum())}
    fondi = set(el[el["nome"].str.contains(FONDI_CHIUSI, case=False, regex=True)]["simbolo"])
    nomi = [x for x in ok[ok].index if x not in fondi]
    conteggi_f["fondi_tolti_dopo"] = int(ok.sum()) - len(nomi)
    # doppioni (stesso titolo chiesto con due simboli, vecchio e nuovo): stesse chiusure e stessi volumi sui 63 giorni
    noti = set(el[el["nome"] != ""]["simbolo"])
    viste, tieni = {}, []
    for s in sorted(nomi, key=lambda x: (x not in noti, x)):
        k = tuple(np.nan_to_num(np.r_[g63[s].to_numpy(float), V[s].iloc[max(0, i6 - 62):i6 + 1].to_numpy(float)]).round(4))
        if k not in viste:
            viste[k] = s
            tieni.append(s)
    conteggi_f["doppioni"] = len(nomi) - len(tieni)
    out, buco, irris = {}, 0, 0
    for s in sorted(tieni):
        v = R[s].notna().to_numpy()
        pos = np.flatnonzero(v)
        pre = pos[pos <= i6]
        if np.diff(pre).max(initial=1) > BUCO_MAX:
            buco += 1
            registro.append({"finestra": nome, "simbolo": s, "data": "", "tipo": "oltre 60 giorni senza scambi nell'anno: escluso"})
            continue
        raw = R[s].to_numpy(float)[pos]
        spl = C[s].to_numpy(float)[pos]
        if np.isnan(spl).any():
            registro.append({"finestra": nome, "simbolo": s, "data": "", "tipo": "serie rettificata mancante: escluso"})
            irris += 1
            continue
        rr = np.r_[1.0, raw[1:] / raw[:-1]]
        sr = np.r_[1.0, spl[1:] / spl[:-1]]
        alias = op.alias(s, primo)
        if any(a == s + ".WI" for a in alias) and any(d <= sesto and d > primo for x, d in op.vicini.get(s, []) if x == s + ".WI"):
            registro.append({"finestra": nome, "simbolo": s, "data": "", "tipo": "titolo nuovo nell'anno sullo stesso simbolo (quando emesso): escluso"})
            irris += 1
            continue
        sr = rettifiche_spostate(rr, sr, giorni[pos], registro, s, nome)
        r = correggi(rr, sr, giorni[pos], alias, op, sp_px, raw, s, nome, registro)
        r, stato = yahoo_correggi(r, giorni[pos], s, nome, registro)
        n6 = len(pre)
        if np.isnan(r[:n6]).any():
            irris += 1
            continue
        divi = {}
        for al in alias:
            for ex, rate in op.div.get(al, []):
                if quinto < ex <= giorni[-1]:
                    j = giorni.searchsorted(ex)
                    prima = pos[pos < j]
                    if len(prima):
                        divi[(int(j), ex)] = rate / R[s].iloc[prima[-1]]
        out[s] = {"perdita": float(np.prod(r[:n6]) - 1), "pos": pos, "r": r, "prezzo": float(R[s].iloc[i6]), "med": float(med[s]),
                  "divi": {k[0]: v for k, v in divi.items()},
                  "yahoo": stato}
    conteggi_f.update({"buco_60": buco, "rettifica_irrisolvibile": irris, "ammissibili": len(out)})
    conteggi.append(conteggi_f)
    return {"nome": nome, "mese": mese, "anno": y, "giorni": giorni, "primo": primo, "sesto": sesto, "quinto": quinto, "u10": u10,
            "u20": u20, "titoli": out}


def prepara(cal=None):
    cal = S.calendario() if cal is None else cal
    el = pd.read_csv(DATI / "elenco.csv", dtype=str, keep_default_na=False)
    op = Operazioni()
    sp_px = scorpori_prezzi()
    registro, conteggi = [], []
    fin = [finestra(*w, cal, el, op, sp_px, registro, conteggi) for w in S.finestre(cal)]
    return fin, registro, conteggi, el


def peggiori(f, n=30):
    return [s for s, _ in sorted(f["titoli"].items(), key=lambda kv: (kv[1]["perdita"], kv[0]))[:n]]


def scorpori_scarica():
    """Prezzo (non rettificato) del titolo scorporato il giorno dello scorporo, 2016-2024."""
    f = DATI / "scorpori.csv"
    if f.exists():
        return
    op = json.loads((S.P131 / "operazioni.json").read_text())
    righe = []
    for e in op.get("spin_offs", []):
        ex = pd.Timestamp(e["ex_date"])
        if ex > pd.Timestamp("2024-12-20"):
            continue
        x = S.barre([e["new_symbol"]], "raw", e["ex_date"], str((ex + pd.Timedelta(days=10)).date()), e["ex_date"])
        if x:
            righe.append((e["new_symbol"], e["ex_date"], x[0][2], x[0][1]))
    pd.DataFrame(righe, columns=["nuovo", "ex_date", "chiusura", "data_barra"]).to_csv(f, index=False)


def controllo_yahoo():
    """Scarica Yahoo per i 60 peggiori di ogni finestra, finché i 30 peggiori sono tutti controllati (o senza serie)."""
    c = DATI / "yahoo_sel"
    c.mkdir(exist_ok=True)
    for giro in range(4):
        fin, registro, conteggi, el = prepara()
        manca = sorted({s for f in fin for s in peggiori(f, 60) if not (c / f"yahoo_{s.replace('.', '-')}.csv").exists()})
        print("giro", giro, "da chiedere a Yahoo", len(manca), flush=True)
        if not manca:
            break
        S.yahoo([s.replace(".", "-") for s in manca], c)
    return fin, registro, conteggi, el


if __name__ == "__main__":
    scorpori_scarica()
    RIS.mkdir(exist_ok=True)
    fin, registro, conteggi, el = controllo_yahoo()
    nomi = dict(zip(el["simbolo"], el["nome"]))
    righe = [{"finestra": f["nome"], "posto": i + 1, "simbolo": s, "nome": nomi.get(s, ""), "perdita": round(f["titoli"][s]["perdita"], 4),
              "prezzo": f["titoli"][s]["prezzo"], "mediana_dollari": round(f["titoli"][s]["med"]),
              "yahoo": f["titoli"][s]["yahoo"]}
             for f in fin for i, s in enumerate(peggiori(f))]
    pd.DataFrame(righe).to_csv(RIS / "selezione.csv", index=False)
    pd.DataFrame(registro).to_csv(RIS / "errori_dati.csv", index=False)
    pd.DataFrame(conteggi).to_csv(RIS / "conteggi_universo.csv", index=False)
    print(pd.DataFrame(conteggi).to_string(index=False))
    print(pd.DataFrame(registro)["tipo"].str.replace(r" di .*aggiunto.*| di \S+ senza", " ", regex=True).value_counts().head(12).to_string())
