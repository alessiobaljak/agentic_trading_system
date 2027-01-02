"""Prova 065, secondo passo: il conto (quote, leva, interessi, dollari), le serie, l'esame e i file dei risultati.
Legge quello che scrive segnali.py. Uso: python3 -m forex.ricerca.prova_065.conto"""
import json
import subprocess
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.esame import esame
from forex.ricerca.vault import controlla_serie
from forex.ricerca.prova_065.segnali import COPPIE, DATI, NY

QUI = Path(__file__).parent
CONTO = 10000.0
RISCHIO, TETTO, LEVA = 0.0075, 1.0, 5.0
DOLLARO = ["EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "NZDUSD", "USDCAD", "USDMXN"]
INCR = [c for c in COPPIE if c not in DOLLARO]
SPECIALI = ["2016-10-07", "2019-01-03", "2024-08-05"]
REGISTRO = QUI / "varianti.csv"


def registra(versione, stato, dettaglio=""):
    nuovo = not REGISTRO.exists()
    commit = subprocess.run(["git", "log", "-1", "--format=%h"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    with open(REGISTRO, "a", encoding="utf-8") as f:
        if nuovo:
            f.write("ora_utc,versione,stato,commit,seme,dettaglio\n")
        f.write(f"{pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%M:%S},{versione},{stato},{commit},65,\"ore del Giappone corrette; {dettaglio}\"\n")


def cambi(c):
    """Dollari per un'unità della seconda valuta, al minuto d'entrata e di uscita."""
    c["fx_e"], c["fx_x"] = 1.0, 1.0
    for coppia in DOLLARO:
        valuta = coppia[:3] if coppia.endswith("USD") else coppia[3:]
        quali = c["coppia"].str[3:] == valuta
        if not quali.any():
            continue
        m = dati.minuti(coppia)["c"]
        t, v = m.index.as_unit("ns"), m.to_numpy()
        for col, quando in (("fx_e", "t_entrata"), ("fx_x", "t_uscita")):
            i = np.clip(t.searchsorted(pd.DatetimeIndex(c.loc[quali, quando]), side="right") - 1, 0, None)
            p = v[i]
            c.loc[quali, col] = p if coppia.endswith("USD") else 1 / p
    return c


def giornalieri(ch, cal):
    chiusi = ch.pivot(index="giorno", columns="coppia", values="c").sort_index().ffill().reindex(cal, method="ffill")
    d = ch.pivot(index="giorno", columns="coppia", values="d_sera").sort_index().ffill().reindex(cal, method="ffill")
    fx = {"USD": np.ones(len(cal))}
    for coppia in DOLLARO:
        if coppia.endswith("USD"):
            fx[coppia[:3]] = chiusi[coppia].to_numpy()
        else:
            fx[coppia[3:]] = 1 / chiusi[coppia].to_numpy()
    return chiusi, d, fx


def simula(c, coppie, cal, chiusi, d_sera, fx, notti, raddoppia=False):
    c = c[c["coppia"].isin(coppie)].sort_values(["giorno", "coppia"])
    per_giorno = {g: x.to_dict("records") for g, x in c.groupby("giorno")}
    conto, aperte, fatte, saltate = CONTO, [], [], {"aperta": 0, "leva": 0}
    serie, leva_max, netto_valuta_max = np.zeros(len(cal)), 0.0, {}
    ch = {k: chiusi[k].to_numpy() for k in coppie}
    ds = {k: d_sera[k].to_numpy() for k in coppie}
    for i, D in enumerate(cal):
        sera = conto
        alle16 = D + pd.Timedelta(hours=16)
        nuove = per_giorno.get(D, [])
        if nuove:
            vive = [p for p in aperte if p["giorno_uscita"] > D or (p["giorno_uscita"] == D and p["motivo"] != "posizioni" and p["ny_uscita"] > alle16)]
            somma = sum(p["valore_sera"] for p in vive)
            occupate = {p["coppia"] for p in vive}
            for r in nuove:
                if r["coppia"] in occupate:
                    saltate["aperta"] += 1
                    continue
                f = min(TETTO, RISCHIO / r["distanza"])
                valore = f * sera
                if somma + valore > LEVA * sera + 1e-9:
                    saltate["leva"] += 1
                    continue
                p = dict(r, f=f, valore=valore, conto_entrata=sera, valore_sera=valore, pnl=0.0, interessi=0.0, int_pagati=0.0, int_incassati=0.0, giorni=[])
                if raddoppia:
                    p["netto_prezzi"] = p["netto_prezzi"] - p["differenza"]
                aperte.append(p)
                occupate.add(r["coppia"])
                somma += valore
                leva_max = max(leva_max, somma / sera)
            netto = {}
            for p in [x for x in aperte if x["giorno_uscita"] > D]:
                a, b = p["coppia"][:3], p["coppia"][3:]
                netto[a] = netto.get(a, 0) + p["lato"] * p["valore_sera"] / sera
                netto[b] = netto.get(b, 0) - p["lato"] * p["valore_sera"] / sera
            for v, x in netto.items():
                netto_valuta_max[v] = max(netto_valuta_max.get(v, 0), abs(x))
        resta, delta_tot = [], 0.0
        for p in aperte:
            q = p["coppia"][3:]
            prima = p["pnl"]
            if p["giorno_uscita"] <= D:
                p["pnl"] = p["valore"] * p["netto_prezzi"] * p["fx_x"] / p["fx_e"]
                delta_tot += p["pnl"] - prima
                p["giorni"].append((i, prima, fx[q][i], p["pnl"]))
                fatte.append(p)
                continue
            chiusura = ch[p["coppia"]][i]
            marca = chiusura * (1 + (p["differenza"] if p["lato"] == -1 else 0.0))
            cambio = fx[q][i] / p["fx_e"]
            p["pnl"] = p["valore"] * p["lato"] * (marca / p["entrata"] - 1) * cambio
            p["valore_sera"] = p["valore"] * chiusura / p["entrata"] * cambio
            interesse = notti[(p["coppia"], p["lato"])][i] * p["valore_sera"]
            p["interessi"] += interesse
            p["int_pagati" if interesse < 0 else "int_incassati"] += interesse
            delta_tot += p["pnl"] - prima + interesse
            p["giorni"].append((i, prima, fx[q][i], None))
            resta.append(p)
        aperte = resta
        conto = sera + delta_tot
        serie[i] = conto / sera - 1
    assert not aperte
    return pd.Series(serie, index=cal), fatte, saltate, leva_max, netto_valuta_max


def dentro_il_giorno(versioni, cal):
    """Perdita peggiore dentro il giorno, minuto per minuto sui prezzi di chiusura del minuto, contro il conto della sera prima."""
    somma = {v: np.zeros((len(cal), 1440)) for v in versioni}
    for coppia in COPPIE:
        if not any(p["coppia"] == coppia for _, fatte in versioni.values() for p in fatte):
            continue
        m = dati.minuti(coppia)["c"]
        ny = m.index.tz_localize("UTC").tz_convert(NY).tz_localize(None)
        spostato = (ny + pd.Timedelta(hours=7)).as_unit("ns")
        gm = spostato.normalize()
        pos = np.asarray((spostato - gm) // pd.Timedelta(minutes=1))
        v = m.to_numpy()
        memo = {}

        def giorno(i):
            if i not in memo:
                a, b = gm.searchsorted(cal[i]), gm.searchsorted(cal[i], side="right")
                x = np.full(1440, np.nan)
                x[pos[a:b]] = v[a:b]
                memo[i] = pd.Series(x).ffill().to_numpy()
            return memo[i]

        for nome, (_, fatte) in versioni.items():
            for p in [q for q in fatte if q["coppia"] == coppia]:
                ent = p["t_entrata"].tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)
                usc = p["ny_uscita"] + pd.Timedelta(hours=7)
                for i, prima, cambio, realizzato in p["giorni"]:
                    marca = giorno(i) * (1 + (p["differenza"] if p["lato"] == -1 else 0.0))
                    x = p["valore"] * p["lato"] * (marca / p["entrata"] - 1) * cambio / p["fx_e"] - prima
                    x = np.nan_to_num(x)
                    if ent.normalize() == cal[i]:
                        x[:ent.hour * 60 + ent.minute] = 0
                    if realizzato is not None:
                        da = usc.hour * 60 + usc.minute if usc.normalize() == cal[i] else 0
                        x[da:] = realizzato - prima
                    somma[nome][i] += x
    out = {}
    for nome, (serie, _) in versioni.items():
        prima = CONTO * np.concatenate([[1], np.cumprod(1 + serie.to_numpy())[:-1]])
        out[nome] = pd.Series(np.minimum(somma[nome].min(axis=1), 0) / prima, index=cal)
    return out


def misure(serie, fatte, saltate, leva_max, netto_valuta, sharpe_versioni):
    e = esame(serie, sharpe_versioni)
    n = len(fatte)
    anni = len(serie) / 260
    r = lambda p: p["valore"] / p["conto_entrata"] * p["fx_x"] / p["fx_e"]
    lordo = np.array([r(p) * p["lordo"] for p in fatte])
    prezzi = np.array([r(p) * p["netto_prezzi"] for p in fatte])
    inter = np.array([p["interessi"] / p["conto_entrata"] for p in fatte])
    netto = prezzi + inter
    soldi = np.array([p["pnl"] + p["interessi"] for p in fatte])
    valute = {}
    for p, x in zip(fatte, soldi):
        for v in (p["coppia"][:3], p["coppia"][3:]):
            valute[v] = valute.get(v, 0.0) + x
    coppie = {}
    for p, x in zip(fatte, soldi):
        coppie[p["coppia"]] = coppie.get(p["coppia"], 0.0) + x
    motivi = pd.Series([p["motivo"] for p in fatte], dtype=object).value_counts().to_dict()
    e.update(operazioni=n, operazioni_anno=pd.Series([p["giorno"].year for p in fatte], dtype=int).value_counts().sort_index().to_dict(),
             motivi_uscita=motivi, vinte=float((netto > 0).mean()) if n else 0.0,
             media_lorda_conto=float(lordo.mean()) if n else 0.0, media_netta_conto=float(netto.mean()) if n else 0.0,
             media_vinta=float(netto[netto > 0].mean()) if (netto > 0).any() else 0.0, media_persa=float(netto[netto <= 0].mean()) if (netto <= 0).any() else 0.0,
             media_lorda_posizione=float(np.mean([p["lordo"] for p in fatte])) if n else 0.0, media_netta_posizione=float(np.mean([p["netto_prezzi"] for p in fatte])) if n else 0.0,
             quantita_media=float(np.mean([p["f"] for p in fatte])) if n else 0.0,
             spese_prezzi_anno=float((lordo - prezzi).sum() / anni), differenza_anno=float(sum(r(p) * p["differenza"] for p in fatte) / anni),
             interessi_pagati_anno=float(sum(p["int_pagati"] / p["conto_entrata"] for p in fatte) / anni),
             interessi_incassati_anno=float(sum(p["int_incassati"] / p["conto_entrata"] for p in fatte) / anni),
             notti_medie=float(np.mean([sum(1 for g in p["giorni"] if g[3] is None) for p in fatte])) if n else 0.0,
             slittate=int(sum(p["slittata"] for p in fatte)), stop_in_notizia=int(sum(p["pesante"] for p in fatte)),
             da_banca=int(sum(p["da_banca"] for p in fatte)), saltate=saltate, leva_max=leva_max, netto_valuta_max=netto_valuta,
             netto_dollari=float(soldi.sum()), per_valuta_dollari=valute, per_coppia_dollari=coppie,
             lati={"comprate": int(sum(p["lato"] == 1 for p in fatte)), "vendute": int(sum(p["lato"] == -1 for p in fatte))})
    return e


def salva_operazioni(nome, fatte):
    righe = []
    for p in sorted(fatte, key=lambda p: (p["giorno"], p["coppia"])):
        k = p["valore"] / p["conto_entrata"] * p["fx_x"] / p["fx_e"]
        righe.append((p["coppia"], p["lato"], p["t_entrata"].floor("min"), p["t_uscita"].floor("min"), p["motivo"], round(p["f"], 4), k * p["lordo"], k * p["netto_prezzi"],
                      p["interessi"] / p["conto_entrata"], k * p["netto_prezzi"] + p["interessi"] / p["conto_entrata"]))
    pd.DataFrame(righe, columns="coppia lato entrata_utc uscita_utc motivo quantita lordo netto_prezzi interessi netto".split()).to_csv(
        QUI / f"operazioni_{nome}.csv.gz", index=False, float_format="%.6g")


def main():
    for v in "ABC":
        registra(v, "avviata")
    try:
        calcola()
    except Exception as errore:
        registra("ABC", "errore", type(errore).__name__)
        raise


def calcola():
    c = pd.read_parquet(DATI / "candidati.parquet")
    ch = pd.read_parquet(DATI / "chiusure.parquet")
    c["ny_uscita"] = pd.DatetimeIndex(c["t_uscita"]).tz_localize("UTC").tz_convert(NY).tz_localize(None)
    c = cambi(c)
    cal = dati.calendario()
    chiusi, d_sera, fx = giornalieri(ch, cal)
    notti = {(k, l): spese.notte(k, cal, l) for k in COPPIE for l in (1, -1)}
    arg = (cal, chiusi, d_sera, fx, notti)
    prove = {}
    for ver in "ABC":
        prove[ver] = simula(c[c["versione"] == ver], COPPIE, *arg)
    a = c[c["versione"] == "A"]
    accanto = {"A_8_dollaro": simula(a, DOLLARO, *arg), "A_21_incroci": simula(a, INCR, *arg), "A_spese_doppie": simula(a, COPPIE, *arg, raddoppia=True)}
    dentro = dentro_il_giorno({v: (prove[v][0], prove[v][1]) for v in "ABC"}, cal)
    sh = [esame(prove[v][0], [0.0])["sharpe"] for v in "ABC"]
    esiti = {}
    for nome, r in list(prove.items()) + list(accanto.items()):
        esiti[nome] = misure(r[0], r[1], r[2], r[3], r[4], sh)
    for v in "ABC":
        serie, fatte = prove[v][0], prove[v][1]
        controlla_serie(serie)
        serie.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.10g")
        salva_operazioni(v, fatte)
        x = dentro[v]
        esiti[v]["dentro_giorno_peggiore"] = [str(x.idxmin().date()), float(x.min())]
        esiti[v]["speciali"] = {g: {"dentro": float(x[g]), "chiusura": float(serie[g]),
                                    "posizioni": [(p["coppia"], p["lato"], round(p["f"], 2)) for p in fatte if p["giorno"] < pd.Timestamp(g) <= p["giorno_uscita"]]} for g in SPECIALI}
        e = esiti[v]
        registra(v, "eseguita", f"{e['scritta']}; annuo {e['rendimento_annuo']:.5f}; discesa {e['discesa_max']:.4f}; sharpe {e['sharpe']:.3f}; t {e['t_robusto']:.2f}; p {e['probabilita']:.3f}; operazioni {e['operazioni']}")
    for nome in accanto:
        e = esiti[nome]
        registra(nome, "accanto (non conta come versione)", f"annuo {e['rendimento_annuo']:.5f}; sharpe {e['sharpe']:.3f}; operazioni {e['operazioni']}")
    # ogni coppia da sola (versione A)
    soli = {k: simula(a, [k], *arg) for k in COPPIE}
    serie_c = pd.DataFrame({k: v[0] for k, v in soli.items()})
    serie_c.rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8g")
    sh_c = [esame(serie_c[k], [0.0])["sharpe"] for k in COPPIE]
    righe = []
    gruppo = esiti["A"]["per_coppia_dollari"]
    for k in COPPIE:
        e = misure(*soli[k], sh_c)
        righe.append((k, e["operazioni"], e["motivi_uscita"].get("protezione", 0), e["rendimento_annuo"], e["discesa_max"], e["sharpe"], e["t_robusto"], e["probabilita"],
                      e["media_lorda_posizione"], e["media_netta_posizione"], e["spese_prezzi_anno"], e["interessi_pagati_anno"], e["interessi_incassati_anno"],
                      len(e["anni_in_perdita"]), e["scritta"], gruppo.get(k, 0.0) / CONTO))
    pd.DataFrame(righe, columns="coppia operazioni protezioni annuo discesa sharpe t probabilita media_lorda media_netta spese_anno interessi_pagati interessi_incassati anni_in_perdita esame contributo_nel_gruppo".split()).to_csv(
        QUI / "per_coppia.csv", index=False, float_format="%.6g")
    # conteggi senza rendimenti
    n = pd.read_parquet(DATI / "affollamento.parquet")
    esiti["conteggi"] = {v: g.groupby("anno")[["affollati", "fallite", "fallite_usabili"]].sum().to_dict("index") for v, g in n.groupby("versione")}
    esiti["mancate_entrate"] = n.groupby(["versione", "coppia"])["mancata_entrata"].first().groupby(level=0).sum().to_dict()
    esiti["candidati"] = c.groupby("versione").size().to_dict()
    (QUI / "esiti.json").write_text(json.dumps(esiti, indent=1, ensure_ascii=False, default=lambda x: x.item() if hasattr(x, "item") else str(x)), encoding="utf-8")
    for k, e in esiti.items():
        if k[0] in "ABC" and "scritta" in e:
            print(k, f"annuo {e['rendimento_annuo'] * 100:.2f}% dd {e['discesa_max'] * 100:.1f}% sh {e['sharpe']:.2f} op {e['operazioni']} |", e["scritta"])


if __name__ == "__main__":
    main()
