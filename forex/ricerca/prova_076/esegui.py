"""Prova 076: le tre versioni, le letture per coppia e i file dei risultati."""
import gc
import json
import subprocess
import sys
sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np
import pandas as pd
from forex.ricerca import esame as E
from forex.ricerca.prova_076 import calcolo as k
from forex.ricerca.prova_076.comune import QUI, segnali, istante

VERSIONI = {"A": (2, "2024-12-31"), "B": (1, "2024-12-31"), "C": (2, "2022-09-16")}
COMMIT = subprocess.run(["git", "-C", "/home/user/agentic_trading_system", "log", "-1", "--format=%h"], capture_output=True, text=True).stdout.strip()
GIORNI_SPECIALI = ("2016-10-07", "2019-01-03", "2024-08-05")


def registra(riga: dict) -> None:
    f = QUI / "varianti.csv"
    r = {"data_ora_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S"), "commit": COMMIT, "seme": 76, **riga}
    colonne = ["data_ora_utc", "commit", "seme", "tipo", "versione", "coppie", "soglia", "segnale_fino_a", "stato", "sharpe", "t_robusto", "probabilita",
               "rendimento_annuo", "discesa_max", "nota"]
    pd.DataFrame([{c: r.get(c, "") for c in colonne}]).to_csv(f, mode="a", header=not f.exists(), index=False)


def numeri_operazioni(ops: list, coto: dict, quota: float) -> dict:
    q = np.array([o["N"] / coto["valore"][max(np.searchsorted(k.TAGLI.as_unit("ns").asi8, o["entrata"].as_unit("ns").value, side="right") - 1, 0)] for o in ops])
    somme = {v: float(sum(quota * o[v] for o in ops)) for v in ("lordo", "differenza", "scarto", "tassi", "margine", "netto")}
    notti = np.concatenate([o["notti"] for o in ops]) if ops else np.zeros(0)
    sett = [m for m in k.MARTEDI if any(o["entrata"] <= istante(m) + pd.Timedelta(hours=1) and o["uscita"] > istante(m) + pd.Timedelta(hours=1) for o in ops)]
    uscite_tardi = sum(1 for o in ops if abs((o["uscita"] - istante(o["uscita"].normalize())).total_seconds()) > 300)
    return {"operazioni": len(ops), "settimane_in_posizione": len(sett), "somme_sul_conto": somme,
            "a_settimana_lordo": somme["lordo"] / max(len(sett), 1), "a_settimana_netto": somme["netto"] / max(len(sett), 1),
            "a_operazione_lordo": float(np.mean([o["lordo"] for o in ops])), "a_operazione_netto": float(np.mean([o["netto"] for o in ops])),
            "notti_pagate": float(quota * notti[notti < 0].sum()), "notti_incassate": float(quota * notti[notti > 0].sum()),
            "quota_media_effettiva": float(q.mean()), "uscite_non_alle_13": int(uscite_tardi), "ordini_in_ora_forte": int(sum(o["forte_entrata"] + o["forte_uscita"] for o in ops))}


def salva_operazioni(ops: list, quota: float, nome: str) -> None:
    pd.DataFrame([{"ora_entrata_utc": o["entrata"], "ora_uscita_utc": o["uscita"], "coppia": o["coppia"], "lato": o["lato"], "quota": quota,
                   **{c: round(float(o[v]), 8) for c, v in (("lordo", "lordo"), ("differenza", "differenza"), ("scarto", "scarto"),
                                                            ("interesse_tassi", "tassi"), ("margine", "margine"), ("netto", "netto"))}} for o in ops]
                 ).to_csv(QUI / f"operazioni_{nome}.csv.gz", index=False)


def main() -> None:
    ris = {"gruppo": {}, "singole": {}}; fatti = {}
    for nome, (soglia, fino) in VERSIONI.items():
        acc = set(segnali(soglia, fino).index)
        try:
            ops = k.operazioni(k.GRUPPO, acc); c = k.conto(ops, 1.5)
            doppie = k.operazioni(k.GRUPPO, acc, doppia=2.0); cd = k.conto(doppie, 1.5)
            peggio, quando = k.dentro_il_giorno(ops, c["valore"])
        except Exception as err:
            registra({"tipo": "versione", "versione": nome, "coppie": "EURCHF+USDCHF", "soglia": soglia, "segnale_fino_a": fino, "stato": "errore", "nota": repr(err)[:200]}); raise
        fatti[nome] = (ops, c, cd, peggio, quando, soglia, fino, len(acc))
    sh = [E.sharpe(fatti[v][1]["serie"]) for v in VERSIONI]
    for nome, (ops, c, cd, peggio, quando, soglia, fino, n_seg) in fatti.items():
        x = c["serie"]; e = E.esame(x, sh); ed = E.esame(cd["serie"], [E.sharpe(fatti[v][2]["serie"]) for v in VERSIONI])
        x.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{nome}.csv")
        salva_operazioni(ops, 1.5, nome)
        if nome == "A": c["per_coppia"].rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz")
        anni_ops = sorted({o["entrata"].year for o in ops} | {o["uscita"].year for o in ops})
        attivi = x[x != 0]; mesi = x.groupby([x.index.year, x.index.month]).agg(lambda s: float((1 + s).prod() - 1))
        speciali = {g: float(x.loc[g]) for g in GIORNI_SPECIALI}
        ris["gruppo"][nome] = {**{k2: e[k2] for k2 in ("scritta", "sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "per_anno", "anni_in_perdita", "mesi_in_guadagno", "giorni_efficaci")},
            "guadagno_totale": float((1 + x).prod() - 1), "anni_fermi": [a for a in range(2016, 2025) if a not in anni_ops],
            "venerdi_con_segnale": n_seg, **numeri_operazioni(ops, c, 1.5), "leva_massima": float(c["leva_max"]),
            "perdita_dentro_il_giorno": peggio, "giorno_di_quella_perdita": quando, "giorno_peggiore_serale": float(x.min()), "quando": str(x.idxmin().date()),
            "giorni_speciali": speciali, "mesi_con_movimento": int((mesi != 0).sum()), "mesi_in_guadagno_numero": int((mesi > 0).sum()),
            "per_coppia_somma": {p: float(c["per_coppia"][p].sum()) for p in k.GRUPPO},
            "per_coppia_anno": {p: {int(a): float(v) for a, v in c["per_coppia"][p].groupby(c["per_coppia"].index.year).sum().items()} for p in k.GRUPPO},
            "somma_serie": float(x.sum()), "cinque_mesi_migliori_somma": float(mesi.sort_values(ascending=False).head(5).sum()), "somma_mesi": float(mesi.sum()),
            "differenza_doppia": {k2: ed[k2] for k2 in ("scritta", "sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "anni_in_perdita")}}
        registra({"tipo": "versione", "versione": nome, "coppie": "EURCHF+USDCHF", "soglia": soglia, "segnale_fino_a": fino, "stato": "eseguita", "sharpe": e["sharpe"],
                  "t_robusto": e["t_robusto"], "probabilita": e["probabilita"], "rendimento_annuo": e["rendimento_annuo"], "discesa_max": e["discesa_max"], "nota": e["scritta"]})
    # ogni coppia col franco da sola, regola A, quota 1
    acc = set(segnali(2).index); sole = {}
    for p in k.SINGOLE:
        for q in list(k._memoria):
            if q not in (p, "USDCHF"): del k._memoria[q]
        gc.collect()
        ops = k.operazioni((p,), acc); c = k.conto(ops, 1.0); sole[p] = (ops, c)
    shs = [E.sharpe(sole[p][1]["serie"]) for p in k.SINGOLE]; righe = []
    for p, (ops, c) in sole.items():
        x = c["serie"]; e = E.esame(x, shs); n = numeri_operazioni(ops, c, 1.0)
        ris["singole"][p] = {**{k2: e[k2] for k2 in ("scritta", "sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "anni_in_perdita", "mesi_in_guadagno")},
                             "guadagno_totale": float((1 + x).prod() - 1), **n}
        registra({"tipo": "lettura", "versione": "A", "coppie": p, "soglia": 2, "segnale_fino_a": "2024-12-31", "stato": "eseguita", "sharpe": e["sharpe"],
                  "t_robusto": e["t_robusto"], "probabilita": e["probabilita"], "rendimento_annuo": e["rendimento_annuo"], "discesa_max": e["discesa_max"], "nota": e["scritta"]})
        righe.append({"lettura": "da sola, quota 1", "versione": "A", "coppia": p, "operazioni": len(ops), "rendimento_annuo": e["rendimento_annuo"],
                      "sharpe": e["sharpe"], "somma_netta": float(x.sum()), **{v: n["somme_sul_conto"][v] for v in ("lordo", "differenza", "scarto", "tassi", "margine")}})
    for nome, (ops, c, *_) in fatti.items():
        for p in k.GRUPPO:
            o = [y for y in ops if y["coppia"] == p]
            righe.append({"lettura": "dentro il gruppo, quota 1,5", "versione": nome, "coppia": p, "operazioni": len(o), "somma_netta": float(c["per_coppia"][p].sum()),
                          **{v: float(sum(1.5 * y[v] for y in o)) for v in ("lordo", "differenza", "scarto", "tassi", "margine")}})
    pd.DataFrame(righe).to_csv(QUI / "per_coppia.csv", index=False)
    # movimento lordo nella settimana dopo un segnale, senza leva
    mov = []
    for p in k.SINGOLE:
        for q in list(k._memoria):
            if q != p: del k._memoria[q]
        z = k.prezzi(p); t = z["t"]
        for v in sorted(acc):
            m = v + pd.Timedelta(days=4); a = istante(m).as_unit("ns").value; i = np.searchsorted(t, a)
            if i >= len(t) or t[i] > a + 300 * 10**9: continue
            j = np.searchsorted(t, istante(m + pd.Timedelta(days=7)).as_unit("ns").value) if m + pd.Timedelta(days=7) <= pd.Timestamp("2024-12-31") else len(t)
            bu = z["o"][j] if j < len(t) else z["c"][-1]
            mov.append({"venerdi": v, "coppia": p, "movimento": float(k.LATO[p] * (bu / z["o"][i] - 1))})
    mov = pd.DataFrame(mov); mov.to_csv(QUI / "movimento_lordo.csv", index=False)
    g = mov[mov["coppia"].isin(k.GRUPPO)]
    ris["movimento"] = {"gruppo_media": float(g["movimento"].mean()), "gruppo_mediana": float(g["movimento"].median()), "gruppo_favorevoli": float((g["movimento"] > 0).mean()),
                        "gruppo_n": len(g), "per_coppia": mov.groupby("coppia")["movimento"].mean().to_dict(),
                        "gruppo_per_anno": g.groupby(g["venerdi"].dt.year)["movimento"].mean().to_dict()}
    (QUI / "risultati.json").write_text(json.dumps(ris, indent=1, default=float))
    print("fatto")


main()
