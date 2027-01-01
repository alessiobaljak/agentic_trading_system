"""Prova 347 (TRECENTOQUARANTASETTESIMA.md): chi compra a pronti contro chi compra a leva, fra le monete.

Le letture delle regole scritte qui sono PROPOSTE della verifica: `calcolo` rifiuta di partire finché il file di regole non ha la
sezione «Chiuso prima del calcolo».

Uso: python3 -m research.programma7.trecentoquarantasettesima prove|scarico|cancelli|calcolo
  prove     controlli su dati inventati
  scarico   candele giornaliere a pronti, dicembre 2020 - dicembre 2024, con le impronte
  cancelli  i tre cancelli (nessun rendimento della strategia)
  calcolo   le tre versioni, l'esame e il registro
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import ottava as ot
from research.programma6 import seconda as sc
from research.programma6 import sesta as se
from research.programma6 import terza as te
from research.programma6 import ventiquattresima as vq
from research.programma6.esclusi import ESCLUSI
from research.programma6.trentesima import STABILI as STABILI_30
from research.programma7 import pannello_pieno
from research.programma7 import trecentoventesima_scarico as sca
from research.src import prove as registro
from research.src import vault

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
REGOLE = QUI / "TRECENTOQUARANTASETTESIMA.md"
RIS = QUI / "risultati_trecentoquarantasettesima"
DATI = RADICE / "research" / "data" / "p347"
ELENCO = RIS / "scarico.json"
ID = "trecentoquarantasettesima"
STABILI = {b + "USDT" for b in ("USDC", "BUSD", "TUSD", "USDP", "FDUSD", "DAI", "EUR", "GBP", "UST") + STABILI_30}
PRE = "data/spot/monthly/klines/"
PRIMO, ULTIMO = sc.giorno(2021, 1, 4), sc.giorno(2024, 12, 23)          # primo e ultimo lunedì
VERSIONI = {"A": (7, False), "B": (28, False), "C": (7, True)}          # (N, deciso ogni giorno)


def nome_pronti(base: str) -> str:
    return re.sub(r"^(1000000|1000|1M)(?=[A-Z])", "", base)


def colonne_valide(simboli, rilanci=None) -> np.ndarray:
    fuori = set(ESCLUSI) | STABILI
    basi = [sc.simbolo_base(s, rilanci)[0] for s in simboli]
    return np.array([b.endswith("USDT") and b not in fuori and nome_pronti(b) not in fuori for b in basi])


# ---------------------------------------------------------------- universo, segnale, posti
def primi_100(V, O, m, valide) -> np.ndarray:
    """Indici dei 100 con il volume medio più alto nei 30 giorni prima della riga m (tutti i 30 con volume), con l'apertura di m."""
    if m < 30:
        return np.zeros(0, int)
    f = V[m - 30:m]
    ok = valide & (np.nan_to_num(f) > 0).all(0) & np.isfinite(O[m])
    i = np.flatnonzero(ok)
    return i[np.argsort(-f[:, i].mean(0), kind="stable")][:100]


def quota(V, B, m, n, idx) -> np.ndarray:
    """2 x acquisti a mercato / volume - 1 sulle n righe prima di m; NaN se manca un giorno."""
    v, b = V[m - n:m, idx], B[m - n:m, idx]
    ok = (np.nan_to_num(v) > 0).all(0) & np.isfinite(b).all(0)
    with np.errstate(all="ignore"):
        return np.where(ok, 2 * b.sum(0) / v.sum(0) - 1, np.nan)


def segnale(d, m, n) -> tuple:
    """(indici dell'universo in ordine di volume, S, P, D) alla riga m (00:00 del giorno m)."""
    idx = primi_100(d["V"], d["O"], m, d["valide"])
    if not len(idx) or m < n:
        return idx[:0], *(np.zeros(0),) * 3
    s, p = quota(d["Vs"], d["Bs"], m, n, idx), quota(d["V"], d["B"], m, n, idx)
    ok = np.isfinite(s) & np.isfinite(p)
    idx, s, p = idx[ok], s[ok], p[ok]
    D = (pd.Series(s).rank(pct=True) - pd.Series(p).rank(pct=True)).round(12).to_numpy()
    return idx, s, p, D


def posti(idx, D, tenute_l, tenute_c) -> tuple:
    """k = n // 5 posti per lato. Resta chi è fra le prime int(0,4 n) dalla sua parte (al massimo k, le migliori); i posti liberi alle
    migliori fuori. A parità di D prima chi ha più volume (l'ordine di idx)."""
    n = len(idx)
    k, fascia = n // 5, (2 * n) // 5
    if k == 0:
        return [], [], 0
    alto = [int(idx[i]) for i in np.argsort(-D, kind="stable")]
    basso = [int(idx[i]) for i in np.argsort(D, kind="stable")]

    def lato(ordine, tenute, altro):
        resta = [j for j in ordine[:fascia] if j in tenute][:k]
        nuove = [j for j in ordine if j not in resta and j not in altro][:k - len(resta)]
        return resta + nuove

    L = lato(alto, set(tenute_l), set())
    return L, lato(basso, set(tenute_c), set(L)), k


def decisioni(d, n, ogni_giorno, righe) -> dict:
    """riga -> (long, short, k, universo, S, P, D)."""
    L, C, out = [], [], {}
    for m in righe:
        idx, s, p, D = segnale(d, m, n)
        L, C, k = posti(idx, D, L, C)
        out[m] = (L, C, k, idx, s, p, D)
    return out


# ---------------------------------------------------------------- conto (non usato dai cancelli)
def conto(dec, d, primo_m, ultimo_m, ogni_giorno) -> tuple:
    """Settimane (riga del lunedì): netto, lordo, spese, funding e i due lati; più le posizioni chiuse.
    Pesi in unità del capitale del lunedì, quantità fisse fra un ordine e l'altro, apertura su apertura; se la moneta non ha
    l'apertura dopo, o ha volume zero, si chiude all'ultima chiusura."""
    O, C, F, costo = d["O"], d["C"], d["F"], d["costo"]
    pos, righe, chiuse = {}, [], []                      # pos: j -> [valore con segno, aperto il, pnl, prezzo di entrata]
    for lun in range(primo_m, ultimo_m + 1, 7):
        r = {"lunedi": lun, "lordo": 0.0, "spese": 0.0, "funding": 0.0, "lungo": 0.0, "corto": 0.0, "giro": 0.0}
        capitale = 1.0

        def muovi(j, nuovo, m, tipo="fascia"):
            vecchio = pos[j][0] if j in pos else 0.0
            c = abs(nuovo - vecchio) * costo[j]
            if c == 0:
                return
            r["spese"] += c
            r["giro"] += abs(nuovo - vecchio)
            r["lungo" if (vecchio + nuovo) > 0 else "corto"] -= c
            if vecchio and (nuovo == 0 or np.sign(nuovo) != np.sign(vecchio)):
                p = pos.pop(j)
                chiuse.append({"moneta": j, "lato": int(np.sign(p[0])), "dal": p[1], "al": m, "pnl": p[2] - abs(p[0]) * costo[j], "tipo": tipo})
            if nuovo:
                if j not in pos:
                    pos[j] = [0.0, m, -abs(nuovo) * costo[j], O[m, j]]
                else:
                    pos[j][2] -= c
                pos[j][0] = nuovo

        for m in range(lun, lun + 7):
            if m == lun or ogni_giorno:
                L, S_, k = dec[m][:3]
                voluti = {j: 0.5 / k for j in L} | {j: -0.5 / k for j in S_} if k else {}
                for j in list(pos):
                    if j not in voluti or np.sign(voluti[j]) != np.sign(pos[j][0]):
                        muovi(j, 0.0, m)
                for j, w in voluti.items():
                    if m == lun or j not in pos:
                        muovi(j, w * capitale, m)
            for j in list(pos):
                v = pos[j][0]
                viva = m + 1 < len(O) and np.isfinite(O[m + 1, j]) and np.nan_to_num(d["V"][m + 1, j]) > 0
                p1 = O[m + 1, j] if viva else C[m, j]
                guad, fond = v * (p1 / O[m, j] - 1), -v * F[m, j]
                lato = "lungo" if v > 0 else "corto"
                r["lordo"] += guad
                r["funding"] += fond
                r[lato] += guad + fond
                capitale += guad + fond
                pos[j][0] += guad
                pos[j][2] += guad + fond
                if not viva:
                    muovi(j, 0.0, m + 1, "sparita")
        if lun == ultimo_m:
            for j in list(pos):
                muovi(j, 0.0, lun + 7, "fine")
        capitale_fine = 1.0 + r["lordo"] + r["funding"] - r["spese"]
        for j in pos:
            pos[j][0] /= capitale_fine                    # in unità del capitale del lunedì dopo
        r["netto"] = capitale_fine - 1.0
        righe.append(r)
    return pd.DataFrame(righe).set_index("lunedi"), pd.DataFrame(chiuse)


# ---------------------------------------------------------------- dati
def scarico() -> None:
    pan = vault.pannello_sviluppo()
    t0 = int(pan["t0"])
    V, O = pan["quote_volume"], pan["open"]
    valide = colonne_valide(pan["simboli"], pan.get("rilanci"))
    righe = range(sc.giorno(2020, 12, 28) - t0, ULTIMO + 7 - t0)
    usate = sorted({int(j) for m in righe for j in primi_100(V, O, m, valide)})
    nomi = sorted({nome_pronti(sc.simbolo_base(pan["simboli"][j], pan.get("rilanci"))[0]) for j in usate})
    voluti = {str(m) for m in pd.period_range("2020-12", "2024-12", freq="M")}
    DATI.mkdir(parents=True, exist_ok=True)
    fatti = json.loads(ELENCO.read_text()) if ELENCO.exists() else {}

    def uno(s):
        chiavi = [k for k in sca.elenco(f"{PRE}{s}/1d/", "Key") if k.endswith(".zip") and k[-11:-4] in voluti]
        pezzi, impronte, senza = [], {}, 0
        for k in chiavi:
            r = sca.chiedi(f"{sca.FILE}/{k}")
            assert r.status_code == 200, k
            h = hashlib.sha256(r.content).hexdigest()
            c = sca.chiedi(f"{sca.FILE}/{k}.CHECKSUM")
            if c.status_code == 200:
                assert c.text.split()[0] == h, f"impronta diversa: {k}"
            else:
                senza += 1
            z = zipfile.ZipFile(io.BytesIO(r.content))
            x = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 4, 7, 10], low_memory=False)
            x = x[pd.to_numeric(x[0], errors="coerce").notna()].astype(float)
            x.columns = ["open_time", "close", "quote_volume", "taker_buy_quote_volume"]
            pezzi.append(x)
            impronte[k.rsplit("/", 1)[1]] = h
        if not pezzi:
            return s, {"file": 0}
        x = pd.concat(pezzi).drop_duplicates("open_time").sort_values("open_time")
        x = x[x["open_time"] < sca.FINE_MS]
        f = DATI / f"{s}.csv"
        x.to_csv(f, index=False)
        return s, {"file": len(impronte), "senza_checksum": senza, "righe": len(x), "impronte": impronte,
                   "sha256": hashlib.sha256(f.read_bytes()).hexdigest()}

    resta = [s for s in nomi if s not in fatti]
    print("coppie da chiedere", len(resta), "di", len(nomi), flush=True)
    with ThreadPoolExecutor(4) as ex:
        for n, (s, info) in enumerate(ex.map(uno, resta), 1):
            fatti[s] = info
            if n % 20 == 0 or n == len(resta):
                ELENCO.write_text(json.dumps(fatti, sort_keys=True))
                print(n, "/", len(resta), flush=True)
    print("fatto: con dati", sum(v["file"] > 0 for v in fatti.values()), "senza", sum(v["file"] == 0 for v in fatti.values()),
          "file", sum(v["file"] for v in fatti.values()), "senza checksum", sum(v.get("senza_checksum", 0) for v in fatti.values()))


def carica(pan) -> dict:
    t0, (T, N) = int(pan["t0"]), pan["close"].shape
    elenco = json.loads(ELENCO.read_text())
    Vs, Bs, Cs = (np.full((T, N), np.nan) for _ in range(3))
    for j, col in enumerate(pan["simboli"]):
        base, dal, al = sc.simbolo_base(col, pan.get("rilanci"))
        s = nome_pronti(base)
        if not elenco.get(s, {}).get("file"):
            continue
        f = DATI / f"{s}.csv"
        assert hashlib.sha256(f.read_bytes()).hexdigest() == elenco[s]["sha256"], f"impronta diversa: {s}"
        x = pd.read_csv(f)
        g = (x["open_time"] // 86_400_000).to_numpy(int)
        ok = (g >= t0) & (g <= vault.GIORNO_FINE) & (g >= (dal or 0)) & (g < (al or 10**9))
        for A, c in ((Vs, "quote_volume"), (Bs, "taker_buy_quote_volume"), (Cs, "close")):
            A[g[ok] - t0, j] = x[c].to_numpy(float)[ok]
    V = pan["quote_volume"].copy()
    return {"t0": t0, "O": pan["open"], "C": pan["close"], "F": pan["funding"], "V": V, "B": pan["taker_buy_quote_volume"],
            "Vs": Vs, "Bs": Bs, "Cs": Cs, "valide": colonne_valide(pan["simboli"], pan.get("rilanci")),
            "costo": sc.costi_moneta(pan["simboli"]), "simboli": pan["simboli"]}


# ---------------------------------------------------------------- cancelli
def f5_lati(pan, righe) -> tuple:
    """Segnale (-funding dei 7 giorni) e lati di F5 sui lunedì, dal suo codice (ventiquattresima), senza rendimenti."""
    m = np.array(righe)
    U = np.array([te.universo_lunedi(pan, int(x))[0] for x in m])
    sig = ot.sigma_30(pan, m)
    ct = np.where(np.isfinite(sig), -se.funding_7(pan, m), np.nan)
    return np.where(U & np.isfinite(sig) & (sig > 0), ct, np.nan), vq.pesi_banda(ct, U, sig)


def misure_cancelli(pan) -> dict:
    d = carica(pan)
    t0 = d["t0"]
    righe = list(range(PRIMO - t0, ULTIMO - t0 + 1, 7))
    assert len(righe) == 208 and t0 + len(pan["close"]) - 1 <= vault.GIORNO_FINE
    sig5, W5 = f5_lati(pan, righe)
    dec = decisioni(d, 7, False, righe)
    r1, r2, com, n, per_anno, scarti = [], [], [], [], {}, []
    for k, m in enumerate(righe):
        L, C, _, idx, s, p, D = dec[m]
        n.append(len(idx))
        per_anno.setdefault(sc.data(t0 + m)[:4], []).append(len(idx))
        r1.append(pd.Series(D).corr(pd.Series(s), method="spearman"))
        x = sig5[k, idx]
        ok = np.isfinite(x)
        r2.append(pd.Series(D[ok]).corr(pd.Series(x[ok]), method="spearman"))
        com.append((sum(W5[k, j] > 0 for j in L) + sum(W5[k, j] < 0 for j in C)) / max(len(L) + len(C), 1))
        with np.errstate(all="ignore"):
            q = np.nanmedian(d["Cs"][m - 7:m, idx] / d["C"][m - 7:m, idx], axis=0)
        molt = np.array([float({"1000000": 1e6, "1M": 1e6, "1000": 1e3}.get((re.match(r"^(1000000|1000|1M)", d["simboli"][j]) or [""])[0], 1))
                         for j in idx])
        scarti += [(d["simboli"][j], sc.data(t0 + m), float(a)) for j, a in zip(idx, q * molt) if abs(a - 1) > 0.05]
    return {"monete_media": float(np.mean(n)), "monete_minimo": int(min(n)), "lunedi_sotto_60": int(sum(x < 60 for x in n)),
            "per_anno": {a: [round(float(np.mean(v)), 1), int(min(v))] for a, v in per_anno.items()},
            "c1_D_S": float(np.mean(r1)), "c2_D_F5": float(np.mean(r2)), "c2_comuni": float(np.mean(com)),
            "prezzo_pronti_lontano_oltre_5": {"casi": len(scarti), "monete": sorted({s for s, _, _ in scarti}), "primi": scarti[:40]},
            "ultimo_giorno_dati": sc.data(t0 + len(pan["close"]) - 1)}


def cancelli() -> None:
    out = {"regole (pannello_sviluppo)": misure_cancelli(vault.pannello_sviluppo()),
           "pannello_pieno (proposta)": misure_cancelli(pannello_pieno.sviluppo())}
    (RIS / "cancelli.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for k, v in out.items():
        pz = v.pop("prezzo_pronti_lontano_oltre_5")
        print(k, json.dumps(v), "prezzi lontani", pz["casi"], pz["monete"][:12])


# ---------------------------------------------------------------- calcolo
def calcolo() -> None:
    assert "Chiuso prima del calcolo" in REGOLE.read_text(), "le ambiguità non sono chiuse nel file di regole"
    assert not (RIS / "esame.json").exists(), "il calcolo si fa una volta sola"
    from research.programma6 import asticella
    pan = pannello_pieno.sviluppo()
    d = carica(pan)
    t0 = d["t0"]
    primo, ultimo = PRIMO - t0, ULTIMO - t0
    serie, out = {}, {}
    for v, (n, giornaliera) in VERSIONI.items():
        dec = decisioni(d, n, giornaliera, range(primo, ultimo + 7, 1 if giornaliera else 7))
        df, ch = conto(dec, d, primo, ultimo, giornaliera)
        df.index = df.index + t0
        vault.controlla_serie(df, "settimane")
        serie[f"347 {v}"] = df["netto"]
        df.rename_axis("lunedi").to_csv(RIS / f"settimane_{v}.csv.gz")
        al = [sc.data(t0 + int(m)) for m in ch["al"]]
        ops = pd.DataFrame({"uscita": al, "entrata": [sc.data(t0 + int(m)) for m in ch["dal"]],
                            "moneta": [d["simboli"][j] for j in ch["moneta"]], "lato": ch["lato"], "pnl": ch["pnl"], "tipo": ch["tipo"]})
        ops.insert(0, "giorno_uscita", (ch["al"] + t0).astype(int).to_numpy())          # giorni dall'epoca (tests/test_vault.py)
        ops.to_csv(RIS / f"operazioni_{v}.csv.gz", index=False)
        anni = pd.to_datetime(df.index * 86400, unit="s").year
        anni_op = pd.to_datetime((ch["dal"] + t0) * 86400, unit="s").dt.year
        cum = np.cumprod(1 + df["netto"])
        pnl = ch["pnl"]
        per_anno = df.groupby(anni).sum()
        per_anno["composto"] = (1 + df["netto"]).groupby(anni).prod() - 1
        per_anno["entrate"] = ch.groupby(anni_op.to_numpy()).size().to_numpy()
        per_anno["quota_vinte"] = (pnl > 0).groupby(anni_op.to_numpy()).mean().to_numpy()
        monete = [(len(dec[m][3]), dec[m][2]) for m in dec]
        out[v] = {"per_anno": per_anno.to_dict("index"), "netto_annuo": float(df["netto"].mean() * 52),
                  "lordo_annuo": float(df["lordo"].mean() * 52), "spese_annue": float(df["spese"].mean() * 52),
                  "funding_annuo": float(df["funding"].mean() * 52), "lungo_annuo": float(df["lungo"].mean() * 52),
                  "corto_annuo": float(df["corto"].mean() * 52), "giro_settimanale": float(df["giro"].mean()),
                  "composto": float(cum.iloc[-1] - 1), "discesa": float((cum / np.maximum.accumulate(np.maximum(cum, 1)) - 1).min()),
                  "peggiore_settimana": float(df["netto"].min()), "settimane_positive": float((df["netto"] > 0).mean()),
                  "sharpe": float(df["netto"].mean() / df["netto"].std() * 52**0.5), "entrate": len(ch),
                  "durata_media_giorni": float((ch["al"] - ch["dal"]).mean()), "quota_vinte": float((pnl > 0).mean()),
                  "vincita_media": float(pnl[pnl > 0].mean()), "perdita_media": float(pnl[pnl <= 0].mean()),
                  "uscite": ch["tipo"].value_counts().to_dict(),
                  "peggiori": ops.nsmallest(5, "pnl").to_dict("records"),
                  "monete_minimo": min(a for a, _ in monete), "posti_media": float(np.mean([k for _, k in monete]))}
    esami = asticella.esame(serie, list(serie))["candidate"]
    for v, (n, giornaliera) in VERSIONI.items():
        esame = esami[f"347 {v}"]["in_vigore"]
        out[v]["esame"] = esame
        registro.registra(ID, v, {"N": n, "ogni_giorno": giornaliera, "entra": 0.2, "resta": 0.4}, "settimane", len(serie[f"347 {v}"]),
                          {k: out[v][k] for k in ("netto_annuo", "composto", "discesa", "sharpe", "entrate")}
                          | {"t": esame["t"], "probabilita": esame["probabilita"]},
                          str(esame["esito"]), seme=0, note="sviluppo 2021-2024; programma non ancora in git")
    (RIS / "esame.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float))
    for v, o in out.items():
        print(v, {k: round(o[k], 4) for k in ("netto_annuo", "lordo_annuo", "spese_annue", "funding_annuo", "lungo_annuo", "corto_annuo",
                                              "giro_settimanale", "composto", "discesa", "sharpe")})
        e = o["esame"]
        print(v, {a: round(float(x), 4) for a, x in e["per_anno"].items()}, round(e["t"], 2), round(e["probabilita"], 3), e["esito"])


# ---------------------------------------------------------------- dati inventati
def finti(T=80, N=120, seme=0) -> dict:
    g = np.random.default_rng(seme)
    O = 100 * np.cumprod(1 + g.normal(0, 0.03, (T, N)), axis=0)
    V = g.uniform(1e6, 1e8, (T, N))
    return {"t0": 0, "O": O, "C": O * 1.001, "F": g.normal(0, 1e-4, (T, N)), "V": V, "B": V * g.uniform(0.4, 0.6, (T, N)),
            "Vs": V * 0.3, "Bs": V * 0.3 * g.uniform(0.4, 0.6, (T, N)), "valide": np.ones(N, bool), "costo": np.full(N, 0.0007)}


def prove() -> None:
    assert nome_pronti("1000SHIBUSDT") == "SHIBUSDT" and nome_pronti("1000000MOGUSDT") == "MOGUSDT" and nome_pronti("1INCHUSDT") == "1INCHUSDT"
    d = finti()
    idx, s, p, D = segnale(d, 40, 7)
    assert len(idx) == 100 and (np.diff(d["V"][10:40, idx].mean(0)) <= 0).all()
    assert abs(s[0] - (2 * d["Bs"][33:40, idx[0]].sum() / d["Vs"][33:40, idx[0]].sum() - 1)) < 1e-12
    alt = {k: (np.array(v, copy=True) if isinstance(v, np.ndarray) else v) for k, v in d.items()}
    for k in ("V", "B", "Vs", "Bs", "C", "F"):
        alt[k][40:] *= 3                                   # il futuro non cambia il segnale
    assert np.array_equal(segnale(alt, 40, 7)[3], D)
    alt["Vs"][39, idx[0]] = np.nan
    assert idx[0] not in segnale(alt, 40, 7)[0]
    L, C, k = posti(np.arange(100), np.linspace(1, -1, 100), [], [])
    assert k == 20 and L == list(range(20)) and C == list(range(99, 79, -1))
    L2 = posti(np.arange(100), np.linspace(1, -1, 100), [39, 40], [])[0]
    assert 39 in L2 and 40 not in L2 and len(L2) == 20
    # conto: due monete, un lunedì, prezzi noti
    O = np.ones((16, 2)) * 10.0
    O[8:, 0], O[8:, 1] = 11.0, 9.0
    d2 = {"O": O, "C": O.copy(), "F": np.zeros((16, 2)), "V": np.ones((16, 2)), "costo": np.array([0.001, 0.001])}
    d2["F"][3, 0] = 0.01
    dec = {m: ([0], [1], 1) for m in range(15)}
    for og in (False, True):
        df, ch = conto(dec, d2, 0, 7, og)
        assert abs(df["spese"].iloc[0] - 0.001) < 1e-12 and abs(df["funding"].iloc[0] + 0.005) < 1e-12
        assert abs(df["lordo"].iloc[1] - (0.05 + 0.05)) < 2e-3 and len(ch) == 2
        assert np.allclose(df["netto"], df["lordo"] + df["funding"] - df["spese"])
        assert np.allclose(df["netto"], df["lungo"] + df["corto"])
    d3 = d2 | {"O": O.copy(), "V": np.ones((16, 2))}
    d3["O"][2:, 0] = np.nan                                # sparisce: si chiude alla chiusura dell'ultimo giorno
    df, ch = conto(dec | {7: ([], [], 0)}, d3, 0, 7, False)
    assert len(ch) == 2 and int(ch[ch["moneta"] == 0]["al"].iloc[0]) == 2 and np.isfinite(df["netto"]).all()
    for og in (False, True):
        df, ch = conto(decisioni(finti(), 7, og, range(35, 70, 1 if og else 7)), finti(), 35, 63, og)
        assert len(df) == 5 and np.isfinite(df.to_numpy()).all() and len(ch) > 40
    print("prove su dati inventati: tutte passate")


if __name__ == "__main__":
    {"prove": prove, "scarico": scarico, "cancelli": cancelli, "calcolo": calcolo}[sys.argv[1]]()
