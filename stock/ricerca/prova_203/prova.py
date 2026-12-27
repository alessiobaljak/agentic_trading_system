"""Prova 203: ogni gennaio le strategie andate meglio fino a quel giorno (REGOLE.md, AMBIGUITA.md). Solo fino al 31/12/2024.
Lancio dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_203.prova controlli|corri
Legge solo file salvati; scrive solo in stock/ricerca/prova_203/."""
import csv, hashlib, json, math, re, sys, traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_001 import esame as ES
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_118 import prova as P118
from stock.ricerca.prova_119 import prova as P119
from stock.ricerca.prova_203 import universo as U

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_203")
R = QUI.parent
RIS = QUI / "risultati"
SEME, ESTRAZIONI = 203, 200
ANNI = range(2019, 2025)
FINESTRA, LEVA_MAX, CAMBIO, DOPPIONE = 252, 2.0, 0.0005, 0.95
DEBITO = P118.DEBITO                     # 6,75% / 360 al giorno di calendario
VERSIONI = {"V0": dict(N=10, beta=None, sopra_spy=False), "V1": dict(N=5, beta=None, sopra_spy=False),
            "V2": dict(N=20, beta=None, sopra_spy=False), "V3": dict(N=10, beta=0.3, sopra_spy=True)}


# ------------------------------------------------------------------ dati
def oltre(x: pd.Series, c: pd.Series, tipo: str) -> pd.Series:
    """Porta una serie a «oltre i contanti» (contanti tolti una volta sola); i giorni senza valore restano senza valore."""
    if tipo == "oltre":
        return x
    if tipo == "sul conto":
        return x - c.reindex(x.index)
    raise ValueError(tipo)


def carica():
    u = pd.read_csv(QUI / "universo.csv")
    d = u[u.dentro == "si"].reset_index(drop=True)
    r_spy = P119.spy_rend().loc["2016-01-01":"2024-12-31"]
    cal = r_spy.index
    c = contanti_giornalieri(cal)
    cols = {}
    doppie = d.duplicated(["prova", "colonna"], keep=False)
    d["nome"] = np.where(doppie, d.colonna + "@" + d.file.str.replace(r"^.*/|\.csv(\.gz)?$", "", regex=True), d.colonna)
    for r in d.itertuples():
        t = U.leggi(r.file)
        if r.colonna not in t.columns:          # file a una colonna per variante
            t = t.rename(columns={t.columns[0]: r.colonna})
        x = pd.to_numeric(t[r.colonna], errors="coerce")
        x = x[x.index.isin(cal)].dropna()
        assert x.index.is_unique, (r.prova, r.colonna)
        cols[f"{r.prova}|{r.nome}"] = oltre(x, c, r.tipo).reindex(cal)
    grezza = pd.DataFrame(cols)
    controlla_serie(grezza, prova=203)
    return d, cal, r_spy, c, grezza


# ------------------------------------------------------------------ scelta (usa SOLO i giorni prima del 1° gennaio)
def sharpe_col(A):
    with np.errstate(invalid="ignore", divide="ignore"):
        sd = A.std(axis=0, ddof=1)
        return np.where(sd > 1e-12, A.mean(axis=0) / np.where(sd > 1e-12, sd, 1) * math.sqrt(252), np.nan)


def passato(E, cal, spy, anno):
    """Tutto quello che si sa al 1° gennaio di `anno`."""
    n = int(cal.searchsorted(pd.Timestamp(anno, 1, 1)))
    T, s = E[:n], spy[:n]
    sh = sharpe_col(T)
    pesabile = T[-FINESTRA:].std(axis=0, ddof=1) > 1e-12
    beta = (T - T.mean(axis=0)).T @ (s - s.mean()) / (len(s) - 1) / s.var(ddof=1)
    return dict(T=T, spy=s, sh=sh, pesabile=pesabile, beta=beta)


def senza_doppioni(T, ordine, N):
    """Scorre `ordine` e salta chi ha correlazione giornaliera almeno 0,95 con una già presa (strategia rifatta: conta una volta)."""
    prese, saltate = [], []
    for j in ordine:
        a = T[:, j]
        doppia = next((i for i in prese if np.corrcoef(a, T[:, i])[0, 1] >= DOPPIONE), None)
        if doppia is None:
            prese.append(int(j))
        else:
            saltate.append((int(j), int(doppia)))
        if len(prese) == N:
            break
    return prese, saltate


def classifica(P, prova):
    """Una colonna per prova (la migliore per Sharpe), poi le prove in ordine."""
    meglio = {}
    for j in np.flatnonzero(P["pesabile"] & np.isfinite(P["sh"])):
        p = prova[j]
        if p not in meglio or P["sh"][j] > P["sh"][meglio[p]]:
            meglio[p] = int(j)
    return sorted(meglio.values(), key=lambda j: (-P["sh"][j], prova[j]))


def scegli(P, prova, N, beta=None):
    ordine = [j for j in classifica(P, prova) if P["sh"][j] > 0 and (beta is None or abs(P["beta"][j]) <= beta)]
    return senza_doppioni(P["T"], ordine, N)


def pesi_e_leva(P, idx):
    """Pesi inversi all'oscillazione delle ultime 252 sedute; leva = oscillazione SPY / miscela, tetto 2."""
    F = P["T"][-FINESTRA:][:, idx]
    w = 1.0 / F.std(axis=0, ddof=1)
    w = w / w.sum()
    sd = (F @ w).std(ddof=1)
    return w, float(min(LEVA_MAX, P["spy"][-FINESTRA:].std(ddof=1) / sd))


# ------------------------------------------------------------------ conto
def conto_anno(Ea, w, L, cambio, c, r_spy, gc, sopra_spy):
    """Rendimenti del conto in un anno. Ea = giorni x serie scelte (oltre i contanti)."""
    mix = Ea @ w
    if sopra_spy:        # V3: SPY 100% + miscela 100%, debito sul secondo 100%
        x = r_spy + mix - DEBITO * gc
    else:
        x = c + L * mix - max(0.0, L - 1.0) * DEBITO * gc
    x = x.copy()
    x[0] -= CAMBIO * cambio
    return x


def corri_versione(D, scelta_di_anno, sopra_spy, passati):
    """scelta_di_anno(anno, P) -> indici. Ritorna serie 2019-2024 e scelte."""
    E, cal, c, r_spy, gc = D["E"], D["cal"], D["c"], D["r_spy"], D["gc"]
    vecchio = np.zeros(E.shape[1])
    pezzi, scelte = [], []
    for y in ANNI:
        P = passati[y]
        idx = scelta_di_anno(y, P)
        m = (cal.year == y)
        nuovo = np.zeros(E.shape[1])
        if idx:
            w, L = pesi_e_leva(P, idx)
            if sopra_spy:
                L = 1.0
            nuovo[idx] = L * w
        else:
            w, L = np.zeros(0), 1.0
        x = conto_anno(E[m][:, idx], w, L, float(np.abs(nuovo - vecchio).sum()), c[m], r_spy[m], gc[m], sopra_spy)
        vecchio = nuovo
        pezzi.append(pd.Series(x, index=cal[m]))
        scelte.append(dict(anno=y, idx=idx, w=w, L=L))
    return pd.concat(pezzi), scelte


def prepara(d, cal, r_spy, c, grezza):
    E = grezza.fillna(0.0).to_numpy(float)
    gc = np.r_[1, np.diff(cal.values).astype("timedelta64[D]").astype(int)].astype(float)
    D = dict(E=E, cal=cal, c=c.to_numpy(float), r_spy=r_spy.to_numpy(float), gc=gc, prova=d.prova.to_numpy(int), nomi=list(grezza.columns))
    D["e_spy"] = D["r_spy"] - D["c"]
    return D


# ------------------------------------------------------------------ misure
def comp(x): return float((1 + x).prod() - 1)


def annuo(x): return float((1 + comp(x)) ** (252 / len(x)) - 1)


def discesa(x):
    q = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x, float))])
    return float((q / np.maximum.accumulate(q) - 1).min())


def per_anno(x): return x.groupby(x.index.year).apply(comp)


def valuta(x, spy_r, cont):
    anni = per_anno(x) - per_anno(spy_r)
    no20 = x.index.year != 2020
    tutto, senza = annuo(x) - annuo(spy_r), annuo(x[no20]) - annuo(spy_r[no20])
    r = dict(annuo=annuo(x), annuo_spy=annuo(spy_r), discesa=discesa(x), discesa_spy=discesa(spy_r), anni_sopra=int((anni > 0).sum()),
             in_piu=tutto, in_piu_senza_2020=senza, sharpe=ES.sharpe(x - cont), sharpe_spy=ES.sharpe(spy_r - cont), giorni=len(x))
    r["c1"] = bool(r["annuo"] > r["annuo_spy"] and abs(r["discesa"]) <= abs(r["discesa_spy"]) + 1e-9)
    r["c2"] = bool(r["anni_sopra"] >= 4)
    r["c4"] = bool(tutto > 0 and senza >= tutto / 2)
    return r


def condizione3(sims, spy_r, cont):
    """Come prova_190: probabilità di battere lo SPY con lo sconto per 4 versioni, due numeri."""
    sh = [ES.sharpe(x - cont) for x in sims.values()]
    diff = {v: x - spy_r for v, x in sims.items()}
    sh_d = [ES.sharpe(z) for z in diff.values()]
    out = {}
    for v, x in sims.items():
        ex = ES.esame(x, spy_r, contanti=cont, sharpe_versioni=sh, n_versioni=4)
        ed = ES.esame(diff[v], sharpe_versioni=sh_d, n_versioni=4)
        m, iv = ex["misure"], ex["in_vigore"]
        dentro = [z for z in sh if abs(z * np.sqrt(len(x) / 252)) <= 3]
        dentro = dentro if len(dentro) >= 2 else sh
        sh_spy = ex["confronto_spy"]["misure"]["sharpe"]
        a = ES.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=sh_spy + C.soglia_sharpe(dentro, 4))
        b = ed["esame"]["sconto"]["probabilita"]
        out[v] = dict(prob_sharpe_con_sconto=float(a), prob_differenza_con_sconto=float(b),
                      prob_sharpe_senza_sconto=float(ex["confronto_spy"]["probabilita_di_battere_lo_spy"]), t_robusto=float(iv["t_robusto"]),
                      t_differenza=float(ed["in_vigore"]["t_robusto"]), c3=bool(min(a, b) >= 0.80))
    return out


def registra(v, par, mis, esito, note):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    codice = hashlib.sha1(b"".join((QUI / n).read_bytes() for n in ("universo.py", "prova.py", "universo.csv"))).hexdigest()[:10]
    regole = hashlib.sha1((QUI / "REGOLE.md").read_bytes()).hexdigest()[:10]
    with f.open("a", newline="", encoding="utf-8") as g:
        w = csv.writer(g)
        if nuovo:
            w.writerow(["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "impronta_regole", "impronta_codice", "seme", "giorni", "misure", "esito", "note"])
        w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), 203, v, json.dumps(par), hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10],
                    "scelta ogni 1° gennaio, giorni di borsa", regole, codice, SEME, mis.get("giorni", ""),
                    json.dumps({k: (round(float(x), 5) if isinstance(x, (float, np.floating)) else x) for k, x in mis.items()}), esito, note])


# ------------------------------------------------------------------ controllo 1
def _numero(v):
    try:
        return float(str(v).replace(",", "."))
    except ValueError:
        return None


def registrato(prova, colonna, cache={}):
    """Sharpe scritto nei risultati della prova per quella colonna (None se non si trova in modo univoco)."""
    if prova not in cache:
        f = R / f"prova_{prova:03d}/varianti.csv"
        cache[prova] = pd.read_csv(f, dtype=str, on_bad_lines="skip", keep_default_na=False) if f.exists() else None
    t = cache[prova]
    if t is None:
        return None
    idc = next((c for c in t.columns if c.lower() in ("variante", "id_variante", "nome")), None)
    if idc is None:
        return None
    chiavi = [colonna]
    m = re.match(r"^(?:oltre_contanti_)?V(\d+)(?:_netto_oltre_contanti|_sul_conto)?(?: 2016-2024)?(?:_.*)?$", colonna)
    if m:
        chiavi += [f"V{m.group(1)}", m.group(1)]
    elif re.match(r"^(\d+)(_.*)?$", colonna):
        n = colonna.split("_")[0]
        chiavi += [n, f"V{n}"]
    for k in chiavi:
        righe = t[t[idc].str.strip() == k]
        if len(righe):
            break
    else:
        return None
    # più righe per la stessa variante (altri periodi, sensibilità): periodo 2016-2024, giorni più vicini a 2.264, poi la PRIMA scritta
    if "periodo" in righe.columns and (righe.periodo == "2016-2024").any():
        righe = righe[righe.periodo == "2016-2024"]
    if "giorni" in righe.columns:
        g = pd.to_numeric(righe.giorni, errors="coerce")
        if g.notna().any():
            righe = righe[(g - 2264).abs() == (g - 2264).abs().min()]
    r = righe.iloc[0]
    for c in ("sharpe_oltre_contanti", "sharpe_oltre", "sharpe"):
        if c in t.columns and _numero(r[c]) is not None:
            return _numero(r[c])
    for c in ("misure", "misure_principali"):
        if c in t.columns:
            try:
                j = json.loads(r[c])
            except (ValueError, TypeError):
                continue
            for k in ("sharpe_oltre_contanti", "sharpe_oltre", "sharpe"):
                if isinstance(j, dict) and _numero(j.get(k)) is not None:
                    return _numero(j[k])
    return None


def serie_intera(r):
    """La colonna su tutta la sua storia salvata (solo per il controllo 1: molte prove scrivono lo Sharpe dal 1996-2013)."""
    t = pd.read_csv(R / r.file, index_col=0, parse_dates=True)
    if r.colonna not in t.columns:
        t = t.rename(columns={t.columns[0]: r.colonna})
    x = pd.to_numeric(t[r.colonna], errors="coerce").dropna()
    return x[x.index <= "2024-12-31"]


def controlli():
    d, cal, r_spy, c, grezza = carica()
    righe, intere = [], {}
    for j, r in enumerate(d.itertuples()):
        chiave = r.colonna if r.nome == r.colonna else re.search(r"_(\d+)(?:_|$)", r.nome.split("@")[1]).group(1)
        s = registrato(int(r.prova), chiave)
        if s is None:
            continue
        e = grezza.iloc[:, j].dropna()                                  # 2016-2024, dopo il tipo
        x = e + c.reindex(e.index) if r.tipo == "sul conto" else e      # com'e' nel file
        altro = x if r.tipo == "sul conto" else x - c.reindex(x.index)
        riga = dict(prova=int(r.prova), colonna=r.nome, tipo=r.tipo, scritto=s, dopo_il_tipo=round(ES.sharpe(e), 3), altro_tipo=round(ES.sharpe(altro), 3))
        if abs(riga["dopo_il_tipo"] - s) <= 0.03:
            riga["esito"] = "torna"
        elif abs(riga["altro_tipo"] - s) <= 0.03:
            riga["esito"] = "torna solo con l'altro tipo"
        else:
            if (r.file, r.colonna) not in intere:
                intere[(r.file, r.colonna)] = serie_intera(r)
            z = intere[(r.file, r.colonna)]
            cz = contanti_giornalieri(z.index)
            con = ES.sharpe(z - cz) if r.tipo == "sul conto" else ES.sharpe(z)
            senza = ES.sharpe(z) if r.tipo == "sul conto" else ES.sharpe(z - cz)
            riga.update(intera_dopo_il_tipo=round(con, 3), intera_altro_tipo=round(senza, 3))
            riga["esito"] = ("torna sul periodo intero" if abs(con - s) <= 0.03 else
                             "torna sul periodo intero con l'altro tipo" if abs(senza - s) <= 0.03 else "NON torna")
        righe.append(riga)
    t = pd.DataFrame(righe)
    RIS.mkdir(exist_ok=True)
    t.to_csv(RIS / "controllo_sharpe_tutte.csv", index=False)
    venti = t.iloc[np.sort(np.random.default_rng(SEME).choice(len(t), 20, replace=False))]
    venti.to_csv(RIS / "controllo_sharpe_20.csv", index=False)
    print("colonne con Sharpe scritto", len(t), "su", len(d), "| prove", t.prova.nunique())
    print("20 a caso:", venti.esito.value_counts().to_dict())
    print("tutte:", t.esito.value_counts().to_dict())
    print("per prova e tipo:", t[t.esito != "torna"].groupby(["esito", "tipo"]).prova.apply(lambda z: z.value_counts().to_dict()).to_dict() if False else "")
    for es, g in t[t.esito != "torna"].groupby("esito"):
        print(es, {f"{p}/{ti}": len(z) for (p, ti), z in g.groupby(["prova", "tipo"])})


# ------------------------------------------------------------------ corsa principale
def corri():
    RIS.mkdir(exist_ok=True)
    try:
        d, cal, r_spy, c, grezza = carica()
        D = prepara(d, cal, r_spy, c, grezza)
        assert d.prova.nunique() >= 40
        prova, E, nomi = D["prova"], D["E"], D["nomi"]
        passati = {y: passato(E, cal, D["e_spy"], y) for y in ANNI}
        sims, scelte = {}, {}
        saltate = {}
        for v, p in VERSIONI.items():
            def f(y, P, p=p, v=v):
                idx, salt = scegli(P, prova, p["N"], p["beta"])
                saltate[(v, y)] = salt
                return idx
            sims[v], scelte[v] = corri_versione(D, f, p["sopra_spy"], passati)
        # controllo 2: cambiare i dati dal 1° gennaio non cambia la scelta
        rng = np.random.default_rng(SEME)
        for y in ANNI:
            E2 = E.copy()
            m = cal >= pd.Timestamp(y, 1, 1)
            E2[m] = rng.normal(0, 0.01, E2[m].shape)
            s2 = D["e_spy"].copy(); s2[m] = rng.normal(0, 0.01, int(m.sum()))
            P2 = passato(E2, cal, s2, y)
            for v, p in VERSIONI.items():
                i2, _ = scegli(P2, prova, p["N"], p["beta"])
                s = scelte[v][y - 2019]
                assert i2 == s["idx"] and np.allclose(pesi_e_leva(P2, i2)[0], s["w"]), (v, y)
        o = cal.year >= 2019
        spy_r, cont = r_spy[o], c[o]
        for x in sims.values():
            assert x.index.equals(spy_r.index)
            controlla_serie(x)
        M = {v: valuta(x, spy_r, cont) for v, x in sims.items()}
        c3 = condizione3(sims, spy_r, cont)
        for v in M:
            M[v].update(c3[v])
            M[v]["leva_media"] = float(np.mean([s["L"] for s in scelte[v]]))
        # 200 miscele a caso
        rng = np.random.default_rng(SEME)
        prove = np.unique(prova)
        caso, serie_caso = [], []
        for k in range(1, ESTRAZIONI + 1):
            def f(y, P):
                buone = P["pesabile"]
                ordine = []
                for p in rng.permutation(prove):
                    j = np.flatnonzero((prova == p) & buone)
                    if len(j):
                        ordine.append(int(rng.choice(j)))
                return senza_doppioni(P["T"], ordine, 10)[0]
            x, sc = corri_versione(D, f, False, passati)
            r = valuta(x, spy_r, cont)
            caso.append(dict(estrazione=k, **r, leva_media=float(np.mean([s["L"] for s in sc]))))
            serie_caso.append(x.rename(str(k)))
        caso = pd.DataFrame(caso)
        v0 = M["V0"]
        passano = int((caso.c1 & caso.c2).sum())
        p95a, p95s = float(caso.annuo.quantile(0.95)), float(caso.sharpe.quantile(0.95))
        M["V0"]["c5"] = bool(passano <= 10 and v0["annuo"] > p95a and v0["sharpe"] > p95s)
        riass = dict(passano_c1_e_c2=passano, passano_c1=int(caso.c1.sum()), passano_c2=int(caso.c2.sum()), annuo_mediano=float(caso.annuo.median()), annuo_95=p95a,
                     sharpe_mediano=float(caso.sharpe.median()), sharpe_95=p95s, discesa_mediana=float(caso.discesa.median()),
                     leva_media=float(caso.leva_media.mean()), v0_percentile_annuo=float((caso.annuo < v0["annuo"]).mean()),
                     v0_percentile_sharpe=float((caso.sharpe < v0["sharpe"]).mean()), anni_sopra_medi=float(caso.anni_sopra.mean()))
        M["V0"]["passa"] = all(M["V0"][f"c{i}"] for i in range(1, 6))
        # legame passato / anno dopo, tutte le colonne
        leg = []
        for y in ANNI:
            a, b = passati[y]["sh"], sharpe_col(E[cal.year == y])
            ok = np.isfinite(a) & np.isfinite(b)
            A, B = pd.Series(a[ok]), pd.Series(b[ok])
            leg.append(dict(anno=y, colonne=int(ok.sum()), correlazione=float(A.corr(B)), correlazione_ranghi=float(A.rank().corr(B.rank()))))
        leg = pd.DataFrame(leg)
        # scelte
        righe = []
        for v in VERSIONI:
            for s in scelte[v]:
                y = s["anno"]
                b = sharpe_col(E[cal.year == y])
                for pos, (j, w) in enumerate(zip(s["idx"], s["w"]), 1):
                    righe.append(dict(versione=v, anno=y, posto=pos, prova=int(prova[j]), colonna=nomi[j].split("|", 1)[1], sharpe_passato=round(float(passati[y]["sh"][j]), 3),
                                      sharpe_anno=round(float(b[j]), 3), beta_passato=round(float(passati[y]["beta"][j]), 3), peso=round(float(w), 4), leva=round(s["L"], 3)))
        sc = pd.DataFrame(righe)
        dop = pd.DataFrame([dict(versione=v, anno=y, saltata=nomi[j], uguale_a=nomi[i]) for (v, y), l in saltate.items() for j, i in l])
    except Exception:
        for v, p in VERSIONI.items():
            registra(v, p, {}, "FALLITA", traceback.format_exc(limit=4).replace("\n", " | ")[:600])
        raise
    for v, r in M.items():
        esito = ("passa 1-5" if r["passa"] else "non passa") if v == "V0" else "solo riportata"
        registra(v, VERSIONI[v], r, esito, "condizioni " + "".join(str(int(r[f"c{i}"])) for i in (1, 2, 3, 4)) + (str(int(r["c5"])) if v == "V0" else "-"))
    registra("miscele_a_caso_200", dict(N=10, estrazioni=ESTRAZIONI), dict(giorni=len(spy_r), **riass), "controllo", "controllo a caso, non è una versione")
    pd.DataFrame({**sims, "SPY": spy_r, "contanti": cont}).to_csv(RIS / "serie.csv.gz", index_label="Date")
    anni = pd.DataFrame({**{v: per_anno(x) for v, x in sims.items()}, "SPY": per_anno(spy_r)})
    anni.to_csv(RIS / "anni.csv")
    caso.to_csv(RIS / "miscele_a_caso.csv", index=False)
    leg.to_csv(RIS / "legame_passato_futuro.csv", index=False)
    sc.to_csv(RIS / "scelte.csv", index=False)
    dop.to_csv(RIS / "doppioni_saltati.csv", index=False)
    json.dump(dict(versioni=M, a_caso=riass), open(RIS / "misure.json", "w"), indent=1, default=float)
    pd.set_option("display.width", 200)
    print(pd.DataFrame(M).T[["annuo", "annuo_spy", "discesa", "discesa_spy", "anni_sopra", "sharpe", "prob_sharpe_con_sconto", "prob_differenza_con_sconto", "leva_media", "c1", "c2", "c3", "c4"]].to_string())
    print("c5 V0:", M["V0"]["c5"], {k: round(v, 3) if isinstance(v, float) else v for k, v in riass.items()})
    print(anni.round(3).to_string())
    print(leg.round(3).to_string(index=False))


if __name__ == "__main__":
    {"controlli": controlli, "corri": corri}[sys.argv[1]]()
