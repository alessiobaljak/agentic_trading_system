"""Prova 057: conto del gruppo, esame, coppie da sole, controlli. Scrive i file nella cartella della prova. Regole in REGOLE.md."""
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
from forex.ricerca.prova_057 import motore

QUI = Path(__file__).parent
GIORNI = motore.GIORNI
CAL = dati.calendario()
IN_CAL = np.minimum(CAL.searchsorted(GIORNI), len(CAL) - 1)       # 25 dicembre e 1 gennaio vanno al giorno dopo
GRUPPI = {"28": PRINCIPALI + INCROCI, "20": [c for c in TUTTE if c not in PRINCIPALI + INCROCI], "48": list(TUTTE)}
CONFIG = [(v, False, 1.0) for v in "ABC"] + [(v, True, 1.0) for v in "ABC"] + [(v, False, 2.0) for v in "ABC"]
QUOTA, APERTE, PER_VALUTA = 0.5, 10, 4
GIORNI_DA_GUARDARE = ["2016-10-07", "2019-01-03", "2024-08-05"]


def nome_config(v, spostati, doppia):
    return v + ("_mezzo_passo" if spostati else "") + ("_differenza_doppia" if doppia > 1 else "")


def scegli(ops: list) -> tuple:
    """I limiti del gruppo: 10 aperte, 4 per valuta nella stessa direzione; in ordine di minuto, poi alfabetico."""
    aperte, prese, rifiutate, massimo = [], [], 0, 0
    for op in sorted(ops, key=lambda x: (x["e"], x["coppia"], -x["lato"])):
        aperte = [a for a in aperte if a["u"] >= op["e"]]
        conta = {}
        for a in aperte + [op]:
            for valuta, verso in ((a["coppia"][:3], a["lato"]), (a["coppia"][3:], -a["lato"])):
                conta[valuta, verso] = conta.get((valuta, verso), 0) + 1
        mie = [(op["coppia"][:3], op["lato"]), (op["coppia"][3:], -op["lato"])]
        if len(aperte) >= APERTE or any(conta[m] > PER_VALUTA for m in mie):
            rifiutate += 1
            continue
        aperte.append(op)
        prese.append(op)
        massimo = max(massimo, len(aperte))
    return prese, rifiutate, massimo


def serie(ops: list, quota: float) -> pd.Series:
    """Netto del conto, giorno per giorno; la grandezza è la quota del conto di inizio del giorno d'entrata."""
    pezzi = [[] for _ in range(len(CAL))]
    for op in ops:
        for k, frazione in op["pezzi"]:
            pezzi[IN_CAL[k]].append((IN_CAL[op["k"]], frazione))
    conto, inizio, x = 1.0, np.empty(len(CAL)), np.zeros(len(CAL))
    for d in range(len(CAL)):
        inizio[d] = conto
        if pezzi[d]:
            x[d] = sum(quota * inizio[i] * f for i, f in pezzi[d]) / conto
            conto *= 1 + x[d]
    return pd.Series(x, index=CAL)


def dentro_il_giorno(ops: list, percorsi: dict, x: pd.Series) -> tuple:
    """La perdita peggiore rispetto al conto d'inizio giorno, minuto per minuto."""
    per_giorno = {}
    for op in ops:
        per_giorno.setdefault(IN_CAL[op["k"]], []).append(op)
    peggio, quando = 0.0, None
    for d, lista in per_giorno.items():
        linee = [percorsi[id(op)] for op in lista]
        tempi = np.unique(np.concatenate([t for t, _ in linee]))
        somma = np.zeros(len(tempi))
        for t, v in linee:
            i = np.searchsorted(t, tempi, side="right") - 1
            somma += np.where(i >= 0, v[np.maximum(i, 0)], 0.0)
        m = float(somma.min()) * QUOTA
        if m < peggio:
            peggio, quando = m, str(CAL[d].date())
    return peggio, quando


def misure(ops: list, x: pd.Series, e: dict) -> dict:
    lordo = np.array([o["lordo"] for o in ops])
    netto = np.array([o["netto"] for o in ops])
    anni = len(CAL) / 260
    campo = lambda k: float(sum(o[k] for o in ops)) * QUOTA / anni
    valute = {}
    for o in ops:
        for v in (o["coppia"][:3], o["coppia"][3:]):
            valute[v] = valute.get(v, 0.0) + o["netto"] * QUOTA
    anno = pd.Series([GIORNI[o["k"]].year for o in ops])
    per_anno = pd.DataFrame({"anno": anno, "lordo": lordo, "netto": netto, "spesa": [o["spesa"] for o in ops]}).groupby("anno").mean()
    n_anno = anno.value_counts()
    return {"scritta": e["scritta"], "operazioni": len(ops), "operazioni_anno": len(ops) / anni, "acquisti": int(sum(o["lato"] == 1 for o in ops)),
            "protette": int(sum(o["protetta"] for o in ops)), "con_notte": int(sum(o["k_u"] > o["k"] for o in ops)),
            "in_guadagno_su_100": float((netto > 0).mean() * 100),
            "medio_lordo": float(lordo.mean()), "medio_spesa": float(np.mean([o["spesa"] for o in ops])), "medio_netto": float(netto.mean()),
            "rendimento_annuo": e["rendimento_annuo"], "discesa": e["discesa_max"], "sharpe": e["sharpe"], "t": e["t_robusto"],
            "probabilita": e["probabilita"], "netto_positivo": bool(x.sum() > 0 and (1 + x).prod() > 1), "somma": float(x.sum()),
            "conto_finale": float(10000 * (1 + x).prod()), "anni_in_perdita": e["anni_in_perdita"], "per_anno": e["per_anno"],
            "mesi_in_guadagno": e["mesi_in_guadagno"], "differenza_anno": campo("differenza"), "scarti_anno": campo("scarti"),
            "spesa_anno": campo("spesa"), "interessi_incassati_anno": campo("interessi_incassati"), "interessi_pagati_anno": campo("interessi_pagati"),
            "lira_anno": campo("lira"), "valute": valute, "giorni_scelti": {g: float(x.get(pd.Timestamp(g), 0.0)) for g in GIORNI_DA_GUARDARE},
            "giorno_peggiore": [str(x.idxmin().date()), float(x.min())],
            "medie_per_anno": {int(a): {"operazioni": int(n_anno[a]), **{k: float(r[k]) for k in ("lordo", "spesa", "netto")}} for a, r in per_anno.iterrows()}}


def registra(righe: list) -> None:
    f = QUI / "varianti.csv"
    ora = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    commit = subprocess.run(["git", "log", "-1", "--format=%h"], cwd=QUI, capture_output=True, text=True).stdout.strip()
    d = pd.DataFrame([{"quando": ora, "impronta": commit, "seme": "nessun caso", **r} for r in righe])
    d.to_csv(f, mode="a", header=not f.exists(), index=False)


def main() -> None:
    inizi = motore.finestre_forti()
    tutte = {c: [] for c in CONFIG}
    percorsi = {}
    saltati = {}
    for nome in TUTTE:
        c = motore.Coppia(nome, inizi)
        cal = GIORNI.isin(CAL)
        saltati[nome] = int((~c.valido & cal).sum())
        for cfg in CONFIG:
            ops = c.operazioni(*cfg)
            if not cfg[1] and cfg[2] == 1.0:
                for op in ops:
                    percorsi[id(op)] = c.percorso(op)
            tutte[cfg] += ops
        print(nome, end=" ", flush=True)
    print()
    risultati, righe, sharpe = {}, [], {}
    for gruppo, coppie in GRUPPI.items():
        for spostati, doppia in ((False, 1.0), (True, 1.0), (False, 2.0)):
            prese = {}
            for v in "ABC":
                ops, rifiutate, massimo = scegli([o for o in tutte[v, spostati, doppia] if o["coppia"] in coppie])
                x = serie(ops, QUOTA)
                prese[v] = (ops, x, rifiutate, massimo)
            tre = [esame.sharpe(prese[v][1]) for v in "ABC"]
            for v in "ABC":
                ops, x, rifiutate, massimo = prese[v]
                m = misure(ops, x, esame.esame(x, tre))
                m["rifiutate"], m["massimo_aperte"], m["possibili"] = rifiutate, massimo, sum(o["coppia"] in coppie for o in tutte[v, spostati, doppia])
                nome = nome_config(v, spostati, doppia)
                if not spostati and doppia == 1.0:
                    m["dentro_il_giorno"] = dentro_il_giorno(ops, percorsi, x)
                if gruppo == "28" and not spostati and doppia == 1.0:
                    x.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.10f")
                    ora = lambda k: pd.to_datetime([o[k] for o in ops]).strftime("%Y-%m-%d %H:%M")
                    t = pd.DataFrame({"entrata_greenwich": ora("e"), "uscita_greenwich": ora("u"), **{k: [o[k] for o in ops] for k in
                                      ("coppia", "lato", "protetta", "lordo", "spesa", "interessi_incassati", "interessi_pagati", "netto")}})
                    t.to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8f")
                risultati[f"{gruppo}/{nome}"] = m
                righe.append({"versione": v, "gruppo": gruppo, "tipo": nome, "operazioni": m["operazioni"], "rendimento_annuo": m["rendimento_annuo"],
                              "sharpe": m["sharpe"], "t": m["t"], "probabilita": m["probabilita"], "discesa": m["discesa"], "esame": m["scritta"]})
    # ogni coppia da sola, a 1 volta il conto, versione fissata
    serie_sole = {n: serie([o for o in tutte["A", False, 1.0] if o["coppia"] == n], 1.0) for n in TUTTE}
    sharpe = [esame.sharpe(serie_sole[n]) for n in TUTTE]
    sole = []
    for n in TUTTE:
        ops = [o for o in tutte["A", False, 1.0] if o["coppia"] == n]
        e = esame.esame(serie_sole[n], sharpe)
        sole.append({"coppia": n, "gruppo": "28" if n in GRUPPI["28"] else "20", "operazioni": len(ops), "giorni_saltati": saltati[n],
                     "medio_lordo": float(np.mean([o["lordo"] for o in ops])), "medio_spesa": float(np.mean([o["spesa"] for o in ops])),
                     "medio_netto": float(np.mean([o["netto"] for o in ops])), "rendimento_annuo": e["rendimento_annuo"], "sharpe": e["sharpe"],
                     "t": e["t_robusto"], "probabilita": e["probabilita"], "discesa": e["discesa_max"], "anni_in_perdita": len(e["anni_in_perdita"]),
                     "esame": e["scritta"]})
        righe.append({"versione": "A", "gruppo": n, "tipo": "coppia da sola", "operazioni": len(ops), "rendimento_annuo": e["rendimento_annuo"],
                      "sharpe": e["sharpe"], "t": e["t_robusto"], "probabilita": e["probabilita"], "discesa": e["discesa_max"], "esame": e["scritta"]})
    registra(righe)
    pd.DataFrame(sole).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.8f")
    pd.DataFrame(serie_sole).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8f")
    (QUI / "riassunto.json").write_text(json.dumps(risultati, indent=1, ensure_ascii=False), encoding="utf-8")
    for v in "ABC":
        m = risultati[f"28/{v}"]
        print(v, m["operazioni"], f"{m['rendimento_annuo']:+.4f}", m["scritta"])
    print("possibili l'anno A:", round(risultati["28/A"]["possibili"] / 9), round(risultati["48/A"]["possibili"] / 9), "saltati (media per coppia):", np.mean(list(saltati.values())))


if __name__ == "__main__":
    try:
        main()
    except BaseException as errore:
        registra([{"versione": "ABC", "gruppo": "tutti", "tipo": "interrotta", "esame": type(errore).__name__}])
        raise
