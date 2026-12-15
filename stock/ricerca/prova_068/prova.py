"""Prova 68: i fondi a leva comprano nell'ultima mezz'ora dopo i giorni grandi (regole: REGOLE.md; letture: VERIFICA.md).

    python3 -m stock.ricerca.prova_068.prova --controllo   # solo controllo dei dati (nessun rendimento 15:30-15:59), scrive risultati/controllo_dati.md
    python3 -m stock.ricerca.prova_068.prova               # 6 varianti + 6 controlli col segno opposto, registrati in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_068.prova --prova       # come sopra senza registrare
Nessun caso casuale: nessun seme. Dati fino al 31/12/2024 (vault).
"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_068 import scarica as SC

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
COMMIT_REGOLE = "960114b"
LATO = 0.0001                  # 0,01% per lato (costo di scambio principale)
LATO_ALTO = 0.0003             # 0,03% per lato (accanto, senza giudicare)
SEC = 0.0000206                # tassa SEC sulla vendita (lunga o corta)
CORTO_ANNUO = 0.01             # costo del corto 1% annuo su 252 giorni, un giorno (VERIFICA.md 4)
SPREAD_LEVA = 0.01             # DFF + 1% sull'eccesso, un giorno di calendario
N_SCONTO = 9                   # 6 varianti + famiglie vicine 8, 14, 19 (REGOLE.md)
N_ALTRI = {"N=6": 6, "N=71": 71}
MIN_GIORNI_ANNO = 8
FINESTRA_VOL, MOLT_VOL = 20, 1.5
MI = lambda h, m: h * 60 + m
SCALA = "giorni di borsa; ordine a mercato all'apertura della barra delle 15:30, uscita alla chiusura della barra delle 15:59 (30 minuti); conto su 252 giorni"
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni",
           "operazioni", "lunghi", "corti", "sharpe_netto", "sharpe_lordo", "sharpe_netto_costo_alto", "lordo_bp_op", "costo_bp_op", "annuo_somma", "annuo_composto",
           "discesa_max", "anno_2018", "anno_2020", "anno_2021", "anno_2022", "t_robusto", "giorni_efficaci_tetto", "prob_sconto9", "prob_N6", "prob_N71", "prob_senza_sconto",
           "prob_battere_base", "sharpe_base", "anni_non_positivi", "anni_pochi_giorni", "correlazione_spy", "esito", "note"]

# nome -> (simbolo, soglia, quota, filtro_volume)
VARIANTI = {
    "V1": ("SPY", 0.020, 1.0, False), "V2": ("SPY", 0.015, 1.0, False), "V3": ("SPY", 0.030, 1.0, False),
    "V4": ("QQQ", 0.020, 1.0, False), "V5": ("SPY", 0.020, 2.0, False), "V6": ("SPY", 0.020, 1.0, True),
}
for _k in list(VARIANTI):
    VARIANTI["C" + _k[1:]] = VARIANTI[_k] + ("contrario",)


# ------------------------------------------------------------------ dati e segnali
def leggi_minuti(simbolo: str) -> pd.DataFrame:
    m = pd.read_csv(SC.FILE[simbolo], index_col=0)
    m.index = pd.to_datetime(m.index, utc=True).tz_convert("America/New_York")
    vault.controlla_serie(m, prova=68)
    return m


def tabella(m: pd.DataFrame) -> pd.DataFrame:
    """Una riga per giorno di borsa con barre. Le colonne del segnale (c_ieri, c1529, vol_1500_1529) usano SOLO barre fino alle 15:29.
    o1530 e c1559 sono i prezzi di ordine e di uscita (la serie dei rendimenti li usa dopo)."""
    m = m.copy()
    m["data"] = m.index.tz_localize(None).normalize()
    m["mi"] = m.index.hour * 60 + m.index.minute
    tutte = pd.DatetimeIndex(sorted(m["data"].unique()))
    pre = m[m.mi <= MI(15, 29)]
    ultima = pre.groupby("data").tail(1)
    t = pd.DataFrame(index=tutte)
    t["c1529"] = ultima.set_index("data")["Close"].reindex(tutte)
    t["min_ultima_barra"] = ultima.set_index("data")["mi"].reindex(tutte)
    t["vol_1500_1529"] = m[(m.mi >= MI(15, 0)) & (m.mi <= MI(15, 29))].groupby("data")["Volume"].sum().reindex(tutte).fillna(0.0)
    t["o1530"] = m[m.mi == MI(15, 30)].set_index("data")["Open"].reindex(tutte)
    t["c1559"] = m[m.mi == MI(15, 59)].set_index("data")["Close"].reindex(tutte)
    t["c_ieri"] = t["c1559"].shift(1)                       # chiusura (barra 15:59) del giorno di borsa precedente
    t["gap"] = pd.Series(tutte, index=tutte).diff().dt.days
    ok = t[["o1530", "c1559", "c1529", "c_ieri"]].notna().all(axis=1) & (t["gap"] <= 4)
    mot = pd.Series("valido", index=tutte)
    mot[t.c1559.isna() | t.o1530.isna()] = "manca la barra delle 15:30 o delle 15:59 (mezza seduta o minuto senza scambi)"
    mot[t.c1559.notna() & t.o1530.notna() & (t.c_ieri.isna() | (t.gap > 4))] = "chiusura di ieri assente (giorno prima mezza seduta o senza barra 15:59) o buco oltre 4 giorni"
    t["valido"], t["motivo"] = ok, mot
    # mediana del volume 15:00-15:29 dei 20 giorni di seduta intera precedenti (oggi escluso)
    v = t["vol_1500_1529"].where(t.o1530.notna() & t.c1559.notna())
    t["mediana_vol_20"] = v.dropna().rolling(FINESTRA_VOL).median().shift(1).reindex(tutte).ffill()
    return t


def r15(t: pd.DataFrame) -> pd.Series:
    """Rendimento dalla chiusura di ieri all'ultimo prezzo fino alle 15:29:59 (chiusura dell'ultima barra a 15:29 o prima)."""
    return t["c1529"] / t["c_ieri"] - 1


def segnale(t: pd.DataFrame, soglia: float, filtro_volume: bool = False, contrario: bool = False) -> pd.Series:
    r = r15(t)
    lato = np.sign(r).where((r.abs() >= soglia) & t["valido"], 0.0).fillna(0.0)
    if filtro_volume:
        v = t["vol_1500_1529"] > MOLT_VOL * t["mediana_vol_20"]
        lato = lato.where(v.fillna(False), 0.0)
    return -lato if contrario else lato


def serie(t: pd.DataFrame, lato: pd.Series, quota: float, dff: pd.Series, lato_costo: float = LATO) -> pd.DataFrame:
    """lordo = quota * lato * (c1559 / o1530 - 1); costo = scambi + SEC + corto + prestito della leva. Solo i giorni validi."""
    v = t[t["valido"]]
    lato = lato.reindex(v.index).fillna(0.0)
    mezz = v["c1559"] / v["o1530"] - 1
    lordo = quota * lato * mezz
    pos = (lato != 0).astype(float)
    corto = (lato < 0).astype(float)
    tasso = dff.reindex(v.index, method="ffill").ffill().bfill() / 100.0
    costo = pos * quota * (2 * lato_costo + SEC) + corto * quota * CORTO_ANNUO / 252 + pos * max(quota - 1.0, 0.0) * (tasso + SPREAD_LEVA) / 365
    return pd.DataFrame({"lato": lato, "lordo": lordo, "costo": costo, "netto": lordo - costo, "r15": r15(t).reindex(v.index), "mezzora": mezz})


def carica_dff() -> pd.Series:
    d = pd.read_csv(SC.FILE_DFF, index_col=0, parse_dates=True)["DFF"]
    vault.controlla_serie(d)
    return d


def spy_cc() -> pd.Series:
    g = pd.read_csv(DATI / "spy_prova008_1day.csv", index_col=0, parse_dates=True)["Close"]
    return g.pct_change()


# ------------------------------------------------------------------ controllo dei dati (prima di ogni rendimento)
def controllo_dati(T: dict) -> str:
    L = ["# Prova 68: controllo dei dati (scritto prima di ogni rendimento 15:30-15:59)", "",
         "Minuti 09:30-15:59 di SPY (stesse barre della prova 8, controllate uguali) e di QQQ (Alpaca, blocchi di 3 mesi), 2016-2024. Nessun rendimento calcolato in questo file."]
    for s, t in T.items():
        L += ["", f"## {s}", f"* giorni con barre: {len(t)}, validi: {int(t.valido.sum())}; primo {t.index[0].date()}, ultimo {t.index[-1].date()}",
              "* giorni scartati per motivo: " + json.dumps(t.loc[~t.valido, "motivo"].value_counts().to_dict(), ensure_ascii=False),
              "* giorni validi per anno: " + json.dumps({int(a): int(n) for a, n in t.valido.groupby(t.index.year).sum().items()}),
              f"* ultima barra usata per r15: alle 15:29 in {int(((t.min_ultima_barra == MI(15, 29)) & t.valido).sum())} giorni; prima delle 15:25 in {int(((t.min_ultima_barra < MI(15, 25)) & t.valido).sum())}"]
        v = t[t.valido]
        r = r15(t)[t.valido]
        a = v["c1529"]; b = v["o1530"]
        L.append(f"* differenza fra la chiusura delle 15:29 e l'apertura delle 15:30 (valore assoluto): mediana {float(((b / a - 1).abs()).median() * 1e4):.2f} punti base, 99esimo percentile {float(((b / a - 1).abs()).quantile(0.99) * 1e4):.2f}")
        r_lett = (v["o1530"] / v["c_ieri"] - 1)
        for S in (0.015, 0.02, 0.03):
            n15 = int((r.abs() >= S).sum()); nl = int((r_lett.abs() >= S).sum())
            diff = int(((r.abs() >= S) != (r_lett.abs() >= S)).sum()) + int(((r.abs() >= S) & (r_lett.abs() >= S) & (np.sign(r) != np.sign(r_lett))).sum())
            L.append(f"* soglia {S*100:.1f}%: giorni con posizione (r15 con la chiusura delle 15:29) {n15} ({n15/len(v)*100:.1f}%), lunghi {int((r >= S).sum())}, corti {int((r <= -S).sum())}; "
                     f"con la lettura letterale (apertura delle 15:30) {nl}; giorni in cui le due letture decidono diversamente {diff}")
        L.append("* giorni con posizione per anno (soglia 2,0%): " + json.dumps({int(a): int(n) for a, n in (r.abs() >= 0.02).groupby(r.index.year).sum().items()}))
        L.append("* salti di r15 oltre il 10% (controllo dati): " + json.dumps([(str(i.date()), round(float(x), 4)) for i, x in r.items() if abs(x) > 0.10]))
        L.append("* variante volume: giorni validi con mediana a 20 giorni disponibile " + str(int(v["mediana_vol_20"].notna().sum())) + f" su {len(v)}; con volume oltre 1,5 volte {int((v.vol_1500_1529 > MOLT_VOL * v.mediana_vol_20).sum())}")
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------ valutazione
def anni_info(df: pd.DataFrame, col: str = "netto"):
    neg, pochi = [], {}
    for a, g in df.groupby(df.index.year):
        n = int((g["lato"] != 0).sum())
        if n < MIN_GIORNI_ANNO:
            pochi[int(a)] = n
        elif not g[col].mean() > 0:
            neg.append(int(a))
    return neg, pochi


def valuta(nome: str, df: pd.DataFrame, df_alto: pd.DataFrame, base: pd.Series, tutti: list, spy: pd.Series) -> dict:
    x = df["netto"]
    ex = E.esame(x, base)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])             # il tetto ai giorni veri (STATO.md, prova 36/64)
    t_rob = m["sharpe"] * np.sqrt(n_eff / E.GIORNI)
    v_lista = C.v_simmetrica(tutti)
    usate_tutte = len(v_lista) < 2
    sr_prove = [g["sharpe"] for g in tutti] if usate_tutte else v_lista
    p9 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, n) for k, n in N_ALTRI.items()}
    p0 = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"])
    mb = ex["confronto_spy"]["misure"]
    pb = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=mb["sharpe"])
    neg, pochi = anni_info(df)
    op = int((df["lato"] != 0).sum())
    lord_op = float(df.loc[df.lato != 0, "lordo"].mean() * 1e4) if op else float("nan")
    cost_op = float(df.loc[df.lato != 0, "costo"].mean() * 1e4) if op else float("nan")
    comp = ex["per_anno_composto"]
    c = spy.reindex(x.index)
    corr = float(x.corr(c)) if x.std() > 0 else float("nan")
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("netto non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if t_rob < E.SOGLIA_T:
        motivi.append(f"t robusto {t_rob:.2f} sotto 3")
    if p9 < E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N={N_SCONTO} {p9:.2f} sotto 0,80")
    if pb < E.SOGLIA_PROBABILITA:
        motivi.append(f"non batte la base lunga (probabilita' {pb:.2f})")
    return {"variante": nome, "giorni": m["giorni"], "operazioni": op, "lunghi": int((df.lato > 0).sum()), "corti": int((df.lato < 0).sum()),
            "sharpe": m["sharpe"], "sharpe_lordo": E.sharpe(df["lordo"]), "sharpe_costo_alto": E.sharpe(df_alto["netto"]), "lordo_bp_op": lord_op, "costo_bp_op": cost_op,
            "annuo_somma": m["annuo_somma"], "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"],
            "per_anno_composto": comp, "per_anno_somma": ex["per_anno"], "t_robusto": float(t_rob), "t_robusto_senza_tetto": iv["t_robusto"],
            "giorni_efficaci_tetto": n_eff, "giorni_efficaci_senza_tetto": iv["giorni_efficaci"], "prob_sconto9": p9, "prob_altri_N": altri,
            "prob_senza_sconto": p0, "prob_battere_base": pb, "sharpe_base": mb["sharpe"], "annuo_composto_base": mb["annuo_composto"],
            "v_con_tutte": usate_tutte, "soglia_sharpe_sconto9": C.soglia_sharpe(sr_prove, N_SCONTO),
            "anni_non_positivi": neg, "anni_pochi_giorni": pochi, "correlazione_spy": corr,
            "per_anno_operazioni": {int(a): [int((g.lato > 0).sum()), int((g.lato < 0).sum())] for a, g in df.groupby(df.index.year)},
            "bp_medio_per_op_lordo": lord_op, "bp_medio_per_op_netto": float(df.loc[df.lato != 0, "netto"].mean() * 1e4) if op else float("nan"),
            "motivi": motivi, "passa": not motivi}


def impronta(v) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True).encode()).hexdigest()[:10]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def _f(x):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)


def registra(riga: dict) -> None:
    RIS.mkdir(exist_ok=True)
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def riga_da(nome: str, r: dict | None, errore: str | None = None) -> dict:
    par = dict(zip(("simbolo", "soglia", "quota", "filtro_volume", "segno"), VARIANTI[nome] + (() if len(VARIANTI[nome]) == 5 else ("normale",))))
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 68, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, **{k: _f(r[k]) for k in ("giorni", "operazioni", "lunghi", "corti", "sharpe_lordo", "lordo_bp_op", "costo_bp_op", "annuo_somma", "annuo_composto", "discesa_max",
                                              "t_robusto", "giorni_efficaci_tetto", "prob_sconto9", "prob_senza_sconto", "prob_battere_base", "sharpe_base", "correlazione_spy")}}
    riga["sharpe_netto"] = _f(r["sharpe"]); riga["sharpe_netto_costo_alto"] = _f(r["sharpe_costo_alto"])
    for a in (2018, 2020, 2021, 2022):
        riga[f"anno_{a}"] = _f(r["per_anno_composto"].get(a))
    riga["prob_N6"] = _f(r["prob_altri_N"]["N=6"]); riga["prob_N71"] = _f(r["prob_altri_N"]["N=71"])
    riga["anni_non_positivi"] = ",".join(map(str, r["anni_non_positivi"]))
    riga["anni_pochi_giorni"] = json.dumps(r["anni_pochi_giorni"])
    riga["esito"] = ("controllo (segno opposto), non conta nelle varianti: " if nome.startswith("C") else "") + ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"])
    return riga


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    T = {s: tabella(leggi_minuti(s)) for s in ("SPY", "QQQ")}
    (RIS / "controllo_dati.md").write_text(controllo_dati(T), encoding="utf-8")
    dff, spy = carica_dff(), spy_cc()
    sim, alto, base, falliti = {}, {}, {}, {}
    for nome, par in VARIANTI.items():
        s, S, q, vol = par[:4]
        contr = len(par) == 5
        try:
            t = T[s]
            lato = segnale(t, S, vol, contr)
            sim[nome] = serie(t, lato, q, dff)
            alto[nome] = serie(t, lato, q, dff, LATO_ALTO)
            vault.controlla_serie(sim[nome])
            v = t[t.valido]
            seg = segnale(t, S, vol, False).reindex(v.index).fillna(0.0)
            base[nome] = ((v["c1559"] / v["o1530"] - 1) * (seg != 0)).rename("base")      # tenuto lungo nella stessa mezz'ora degli stessi giorni, senza costi
        except Exception as ex:
            falliti[nome] = f"{ex!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
    principali = [n for n in VARIANTI if not n.startswith("C") and n in sim]
    tutti = [{"sharpe": E.sharpe(sim[n]["netto"]), "giorni": len(sim[n])} for n in principali]
    out = []
    for nome in VARIANTI:
        if nome in falliti:
            out.append({"variante": nome, "errore": falliti[nome]})
            if registrare:
                registra(riga_da(nome, None, falliti[nome]))
            continue
        try:
            r = valuta(nome, sim[nome], alto[nome], base[nome], tutti, spy)
        except Exception as ex:
            out.append({"variante": nome, "errore": repr(ex)})
            if registrare:
                registra(riga_da(nome, None, f"{ex!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")))
            continue
        out.append(r)
        if registrare:
            registra(riga_da(nome, r))
    (RIS / "varianti.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    pd.DataFrame({n: sim[n]["netto"] for n in sim}).to_csv(RIS / "rendimenti_giornalieri_netti.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri_netti.csv", index_col=0, parse_dates=True))
    elenco = sim["V2"][sim["V2"].lato != 0].copy()
    t = T["SPY"]
    elenco["ora_ultima_barra_r15"] = [f"{int(t.loc[i, 'min_ultima_barra']) // 60:02d}:{int(t.loc[i, 'min_ultima_barra']) % 60:02d}" for i in elenco.index]
    elenco["V1_dentro"] = (elenco.r15.abs() >= 0.02); elenco["V3_dentro"] = (elenco.r15.abs() >= 0.03)
    with (RIS / "controllo_dati.md").open("a", encoding="utf-8") as f:
        f.write("\n## Elenco dei giorni con posizione dello SPY a soglia 1,5% (contiene quelli a 2,0% e 3,0%)\n\n| giorno | r15 | ultima barra per r15 | lato | rendimento 15:30-15:59 lordo del titolo | a 2% | a 3% |\n|---|---|---|---|---|---|---|\n")
        for i, rr in elenco.iterrows():
            f.write(f"| {i.date()} | {rr.r15*100:+.2f}% | {rr.ora_ultima_barra_r15} | {'lungo' if rr.lato > 0 else 'corto'} | {rr.mezzora*1e4:+.1f} pb | {'si' if rr.V1_dentro else ''} | {'si' if rr.V3_dentro else ''} |\n")
    print("giorni SPY", len(sim["V1"]), "QQQ", len(sim["V4"]), "falliti", list(falliti))
    for r in out:
        if "errore" in r:
            print(r["variante"], r["errore"][:100]); continue
        print(f"{r['variante']}: op {r['operazioni']} netto {r['sharpe']:.2f} lordo {r['sharpe_lordo']:.2f} lordo/op {r['lordo_bp_op']:.1f}pb costo/op {r['costo_bp_op']:.1f}pb "
              f"ann {r['annuo_composto']*100:.2f}% t {r['t_robusto']:.2f} p9 {r['prob_sconto9']:.2f} base {r['prob_battere_base']:.2f} anniNeg {r['anni_non_positivi']} {'passa' if r['passa'] else 'no'}")


if __name__ == "__main__":
    if "--controllo" in sys.argv:
        RIS.mkdir(exist_ok=True)
        T = {s: tabella(leggi_minuti(s)) for s in ("SPY", "QQQ")}
        (RIS / "controllo_dati.md").write_text(controllo_dati(T), encoding="utf-8")
        print((RIS / "controllo_dati.md").read_text(encoding="utf-8")[:3500])
    else:
        principale(registrare="--prova" not in sys.argv)
