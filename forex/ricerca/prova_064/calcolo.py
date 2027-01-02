"""Prova 64: versioni A, B, C, le letture accanto e l'esame. Una coppia alla volta in memoria.

  python3 /home/user/agentic_trading_system/forex/ricerca/prova_064/calcolo.py
Scrive solo in forex/ricerca/prova_064/ (varianti.csv in sola aggiunta)."""
from __future__ import annotations
import csv
import gc
import json
import subprocess
import sys
import traceback
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, "/home/user/agentic_trading_system")
sys.path.insert(0, "/home/user/agentic_trading_system/forex/ricerca/prova_064")
from forex.ricerca import dati, esame   # noqa: E402
from forex.ricerca.coppie import PRINCIPALI, TUTTE   # noqa: E402
from calendario import giorni   # noqa: E402
from motore import QUI, Coppia, serie   # noqa: E402

SEME = 64
np.random.seed(SEME)
SETTE = list(PRINCIPALI)
NOVE = SETTE + ["USDNOK", "USDSEK"]
DOLLARO = [c for c in TUTTE if "USD" in (c[:3], c[3:])]
REGOLE_COMMIT = subprocess.run(["git", "-C", "/home/user/agentic_trading_system", "log", "-1", "--format=%h"], capture_output=True, text=True).stdout.strip()


def registra(versione, tipo, descrizione, stato, **k):
    f = QUI / "varianti.csv"
    campi = ["ora_utc", "versione", "tipo", "descrizione", "stato", "operazioni", "rendimento_annuo", "sharpe", "t_robusto", "probabilita",
             "esame", "commit", "seme"]
    nuovo = not f.exists()
    with f.open("a", newline="") as h:
        w = csv.DictWriter(h, campi)
        if nuovo:
            w.writeheader()
        w.writerow({"ora_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S"), "versione": versione, "tipo": tipo,
                    "descrizione": descrizione, "stato": stato, "commit": REGOLE_COMMIT, "seme": SEME, **k})


def misure(x: pd.Series) -> dict:
    e = esame.esame(x, [esame.sharpe(x)])
    return {k: e[k] for k in ("sharpe", "t_robusto", "rendimento_annuo", "discesa_max", "per_anno", "anni_in_perdita", "mesi_in_guadagno")}


def per_operazione(op: pd.DataFrame) -> dict:
    v = op.dropna(subset=["netto"])
    return {"operazioni": int(len(v)), "saltate": int(len(op) - len(v)), "prima_pb": float(v["lordo"].mean() * 1e4),
            "dopo_pb": float(v["netto"].mean() * 1e4), "differenza_pb": float(v["spesa_differenza"].mean() * 1e4),
            "scarto_pb": float(v["spesa_scarto"].mean() * 1e4), "notte_pagata": float(v["notte_pagata"].sum()),
            "notte_incassata": float(v["notte_incassata"].sum()), "notti_passate": int((v["giorno_uscita"] > v["giorno"]).sum()),
            "forti_entrata": int(v["forte_entrata"].astype(bool).sum()), "forti_uscita": int(v["forte_uscita"].astype(bool).sum()),
            "vincenti_su_100": float((v["netto"] > 0).mean() * 100)}


def calcola():
    cal = dati.calendario()
    g = giorni()
    tutti_annunci = sorted(g["tipi"])
    ops, sedici, otto, strade = {}, {}, {}, {}
    for c in DOLLARO:
        cp = Coppia(c)
        sedici[c], s = cp.operazioni(tutti_annunci, "16h", percorso=False)
        if c in SETTE:
            _, strade[("A", c)] = cp.operazioni(g["A"], "16h", percorso=True)
            _, strade[("B", c)] = cp.operazioni(g["B"], "16h", percorso=True)
            otto[c], strade[("C", c)] = cp.operazioni(g["A"], "8h20min", percorso=True)
        del cp
        gc.collect()

    def prendi(tab, coppie, gg):
        return pd.concat([tab[c][tab[c]["giorno"].isin(gg)] for c in coppie], ignore_index=True)

    versioni = {"A": (sedici, g["A"]), "B": (sedici, g["B"]), "C": (otto, g["A"])}
    xs, uscita = {}, {}
    for nome, (tab, gg) in versioni.items():
        op = prendi(tab, SETTE, gg)
        ops[nome] = op
        xs[nome] = serie(op, 4 / 7, cal)
        xs[nome].rename_axis("giorno").to_csv(QUI / f"serie_{nome}.csv")
        op[["giorno", "coppia", "lato", "entrata_utc", "uscita_utc", "lordo", "spesa_differenza", "spesa_scarto", "notte_pagata",
            "notte_incassata", "netto"]].to_csv(QUI / f"operazioni_{nome}.csv.gz", index=False, float_format="%.8f")
    sh = [esame.sharpe(xs[n]) for n in "ABC"]
    for nome, (tab, gg) in versioni.items():
        op, x = ops[nome], xs[nome]
        e = esame.esame(x, sh)
        doppia = serie(op, 4 / 7, cal, "netto_doppia")
        # dentro il giorno: somma delle sette posizioni minuto per minuto
        somma = sum(np.stack(strade[(nome, c)]) for c in SETTE) * (4 / 7)
        peggiore = somma.min(axis=1)
        k = int(peggiore.argmin())
        per_coppia = op.groupby("coppia")["netto"].sum() * 4 / 7
        giorni_op = op.dropna(subset=["netto"]).groupby("giorno").size()
        speciali = {d: float(x.get(pd.Timestamp(d), np.nan)) for d in ("2016-10-07", "2019-01-03", "2024-08-05")}
        uscita[nome] = {**{k_: e[k_] for k_ in ("scritta", "sharpe", "t_robusto", "probabilita", "versioni", "giorni", "giorni_efficaci",
                                                    "rendimento_annuo", "discesa_max", "per_anno", "anni_in_perdita", "mesi_in_guadagno")},
                        "somma_netta": float(x.sum()), **per_operazione(op), "giorni_validi": len(gg), "giorni_con_operazioni": int(len(giorni_op)),
                        "giorni_con_meno_di_7": int((giorni_op < 7).sum()), "giorni_in_guadagno_su_100": float((x[x != 0] > 0).mean() * 100),
                        "dentro_il_giorno": float(peggiore[k]), "dentro_il_giorno_data": str(gg[k].date()),
                        "differenza_doppia": misure(doppia), "per_coppia_somma": per_coppia.to_dict(),
                        "spese_anno_conto": float((op["spesa_differenza"] + op["spesa_scarto"]).sum() * 4 / 7 / 9),
                        "giorni_speciali": speciali, "giorni_speciali_validi": {d: pd.Timestamp(d) in gg for d in speciali},
                        "somma_per_anno": {int(a): float(v) for a, v in x.groupby(x.index.year).sum().items()},
                        "media_giorno_valido_pb": float(x.sum() / len(gg) * 1e4),
                        "lordo_per_anno_pb": {int(a): float(v * 1e4) for a, v in op.dropna(subset=["netto"]).groupby(op["giorno"].dt.year)["lordo"].mean().items()},
                        "netto_per_anno_pb": {int(a): float(v * 1e4) for a, v in op.dropna(subset=["netto"]).groupby(op["giorno"].dt.year)["netto"].mean().items()}}
        registra(nome, "versione", {"A": "tutti i giorni validi 19-16", "B": "solo dopo asta andata male 19-16", "C": "uscita 8:20"}[nome], "calcolata",
                 operazioni=uscita[nome]["operazioni"], rendimento_annuo=e["rendimento_annuo"], sharpe=e["sharpe"], t_robusto=e["t_robusto"],
                 probabilita=e["probabilita"], esame=e["scritta"])
    # serie per coppia della versione fissata
    pd.DataFrame({c: serie(ops["A"][ops["A"]["coppia"] == c], 4 / 7, cal) for c in SETTE}).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz")

    # accanto: le nove e i giorni senza asta
    for nome, coppie, gg, quota in (("A_nove", NOVE, g["A"], 4 / 9), ("A_senza_asta", SETTE, g["senza"], 4 / 7)):
        op = prendi(sedici, coppie, gg)
        x = serie(op, quota, cal)
        x.rename_axis("giorno").to_csv(QUI / f"serie_{nome}.csv")
        uscita[nome] = {**misure(x), **per_operazione(op), "giorni_validi": len(gg), "media_giorno_valido_pb": float(x.sum() / len(gg) * 1e4),
                        "netto_per_anno_pb": {int(a): float(v * 1e4) for a, v in op.dropna(subset=["netto"]).groupby(op["giorno"].dt.year)["netto"].mean().items()}}
        registra(nome, "accanto", "A sulle nove" if nome == "A_nove" else "A nei giorni di annuncio senza asta", "calcolata",
                 operazioni=uscita[nome]["operazioni"], rendimento_annuo=uscita[nome]["rendimento_annuo"], sharpe=uscita[nome]["sharpe"],
                 t_robusto=uscita[nome]["t_robusto"])
    # differenza fra giorni con e senza asta: media per giorno di annuncio delle sette (posizione)
    con_e_senza = {}
    for nome, gg in (("con", g["A"]), ("senza", g["senza"])):
        v = prendi(sedici, SETTE, gg).dropna(subset=["netto"]).groupby("giorno")[["lordo", "netto"]].mean()
        con_e_senza[nome] = v
    uscita["con_meno_senza"] = {}
    for col in ("lordo", "netto"):
        a, b = con_e_senza["con"][col], con_e_senza["senza"][col]
        uscita["con_meno_senza"][col] = {"con_pb": float(a.mean() * 1e4), "senza_pb": float(b.mean() * 1e4), "differenza_pb": float((a.mean() - b.mean()) * 1e4),
                                           "t": float(stats.ttest_ind(a, b, equal_var=False).statistic), "giorni": [len(a), len(b)]}

    # coppie da sole, versione A, posizione 1 volta il conto
    soli = {c: serie(prendi(sedici, [c], g["A"]), 1.0, cal) for c in DOLLARO}
    sh_soli = [esame.sharpe(soli[c]) for c in DOLLARO]
    righe = []
    for c in DOLLARO:
        op = prendi(sedici, [c], g["A"])
        e = esame.esame(soli[c], sh_soli)
        p = per_operazione(op)
        righe.append({"coppia": c, "lato": int(op["lato"].iloc[0]), **{k: p[k] for k in ("operazioni", "saltate", "prima_pb", "dopo_pb", "differenza_pb", "scarto_pb")},
                      "rendimento_annuo": e["rendimento_annuo"], "discesa_max": e["discesa_max"], "sharpe": e["sharpe"], "t_robusto": e["t_robusto"],
                      "probabilita": e["probabilita"], "anni_in_perdita": " ".join(map(str, e["anni_in_perdita"])), "passa": e["passa"]})
        registra(f"A_{c}", "coppia da sola", "A, 1 volta il conto", "calcolata", operazioni=p["operazioni"], rendimento_annuo=e["rendimento_annuo"],
                 sharpe=e["sharpe"], t_robusto=e["t_robusto"], probabilita=e["probabilita"], esame=e["scritta"])
    pd.DataFrame(righe).sort_values("rendimento_annuo", ascending=False).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6f")

    # controllo a mano contro il motore
    import contextlib, io, runpy
    muto = io.StringIO()
    with contextlib.redirect_stdout(muto):
        mano = runpy.run_path(str(QUI / "controllo_mano.py"))
    uscita["controllo_mano_motore"] = [
        {"coppia": c, "giorno": str(D.date()), "netto_motore_pb": float(sedici[c].set_index("giorno").loc[D, "netto"] * 1e4)} for D, c in mano["tre"]]
    (QUI / "misure.json").write_text(json.dumps(uscita, indent=1, ensure_ascii=False, default=str) + "\n")


def franco():
    """15 gennaio 2015, fuori dalla serie dell'esame."""
    D = pd.Timestamp("2015-01-15")
    assert D in giorni(range(2015, 2016))["A"]
    righe = {}
    for nome, ora in (("A", "16h"), ("C", "8h20min")):
        tot, n, per = 0.0, 0, {}
        for c in SETTE:
            op, strada = Coppia(c, [2015]).operazioni([D], ora, percorso=True)
            v = op["netto"].iloc[0]
            if pd.notna(v):
                tot += 4 / 7 * v
                n += 1
                per[c] = float(4 / 7 * v)
            if c == SETTE[0]:
                somma = np.zeros_like(strada[0])
            somma += 4 / 7 * strada[0]
            gc.collect()
        righe[nome] = {"conto": float(tot), "coppie": n, "per_coppia": per, "dentro_il_giorno": float(somma.min())}
        registra(f"{nome}_2015-01-15", "accanto", "giorno del franco", "calcolata", operazioni=n)
    (QUI / "franco_2015.json").write_text(json.dumps(righe, indent=1) + "\n")


if __name__ == "__main__":
    try:
        calcola()
        franco()
    except Exception as errore:
        registra("-", "errore", repr(errore)[:200], "interrotta")
        traceback.print_exc()
        sys.exit(1)
    print("fatto")
