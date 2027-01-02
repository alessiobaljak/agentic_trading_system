"""Prova 61: esegue le tre versioni, le 28 coppie da sole (versione A), le letture accanto, e salva i file."""
from __future__ import annotations
import json
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "/home/user/agentic_trading_system/forex/ricerca/prova_061")
import calcolo as K
import voci
from forex.ricerca import dati, esame

QUI = K.QUI
GIORNI_BRUTTI = ("2016-10-07", "2019-01-03", "2024-08-05")


def registra(versione: str, parametri: str, stato: str, sh=float("nan"), ra=float("nan"), scritta="") -> None:
    ora = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M")
    with open(QUI + "/varianti.csv", "a", encoding="utf-8") as f:
        f.write(f"{versione},{ora},\"{parametri}\",{stato},{sh:.4f},{ra:.5f},\"{scritta}\"\n")


def parti(r: dict) -> dict:
    """Spese e guadagni in frazione del conto, media l'anno (ogni operazione sul conto di quando si apre)."""
    o = r["operazioni"]
    anni = len(K.CAL) / 260
    return {k: float((o[k] / o["E"]).sum() / anni) for k in ("lordo", "diff", "scarto", "tassi", "margine", "netto")}


def dentro_il_giorno(versioni: dict, prezzi: dict) -> dict:
    """Perdita peggiore dentro il giorno, minuto per minuto, contro il conto della sera prima. Una coppia alla volta."""
    griglia = pd.date_range("2016-01-01", "2025-01-01", freq="min").values.astype("datetime64[ns]")
    U = {v: np.zeros(len(griglia), "float64") for v in versioni}
    for c in K.GRUPPO:
        m = dati.minuti(c)
        p = pd.Series(m.c.values, index=m.index.values.astype("datetime64[ns]")).reindex(griglia).ffill().bfill().values
        del m
        cv = 1 / p if c.startswith("USD") else np.ones(len(p))
        for v, r in versioni.items():
            o = r["operazioni"]
            for x in o[o.coppia == c].itertuples():
                i, j = griglia.searchsorted(np.datetime64(x.entrata)), griglia.searchsorted(np.datetime64(x.uscita))
                U[v][i:j] += x.lato * x.unita * (p[i:j] - x.pe) * cv[i:j]
                U[v][j:] += x.lato * x.unita * (x.pe_uscita - x.pe) * x.cv_uscita
                lati = prezzi[c]["nl"] if x.lato > 0 else prezzi[c]["nv"]
                for g in np.flatnonzero((K.FINE_G > np.datetime64(x.entrata)) & (K.FINE_G <= np.datetime64(x.uscita))):
                    if g == len(K.CAL) - 1:
                        continue
                    s = prezzi[c]["sera"][g]
                    U[v][griglia.searchsorted(K.FINE_G[g]):] += x.unita * s * (1 / s if c.startswith("USD") else 1) * lati[g]
    out = {}
    a, b = griglia.searchsorted(K.INIZIO_G), griglia.searchsorted(K.FINE_G)
    for v, r in versioni.items():
        prima = np.concatenate([[1.0], r["equity"][:-1]])
        peggio = np.array([(1 + U[v][i:j].min()) / e - 1 if j > i else 0.0 for i, j, e in zip(a, b, prima)])
        scarto = np.abs(1 + U[v][b - 1] - r["equity"])[:-1]
        k = int(peggio.argmin())
        out[v] = {"peggiore": float(peggio[k]), "giorno": str(K.CAL[k].date()), "controllo_contro_le_sere_mediana": float(np.median(scarto)), "controllo_massimo": float(scarto.max())}
    return out


def main() -> None:
    prezzi, segnali = K.prepara()
    ris = {v: K.conto(K.GRUPPO, K.bersagli_gruppo(segnali[v]), 0.5, prezzi) for v in "ABC"}
    parametri = {"A": "finestra 91 giorni, 3 contro 3, quota 0,5 (fissata)", "B": "finestra 28 giorni", "C": "91 giorni meno movimento di 4 settimane"}
    sh = [esame.sharpe(ris[v]["serie"]) for v in "ABC"]
    riep = {}
    for v, r in ris.items():
        e = esame.esame(r["serie"], sh)
        o = r["operazioni"]
        ora = o.entrata.dt.tz_localize("UTC").dt.tz_convert("Europe/London")
        ritardo = (ora.dt.hour * 60 + ora.dt.minute) - 485
        uscite = o[o.uscita < o.uscita.max()]
        ora_u = uscite.uscita.dt.tz_localize("UTC").dt.tz_convert("Europe/London")
        rit_u = (ora_u.dt.hour * 60 + ora_u.dt.minute) - 485
        riep[v] = {"esame": {k: e[k] for k in ("scritta", "sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "mesi_in_guadagno", "per_anno", "giorni_efficaci")},
                   "operazioni": len(o), "spese_anno": parti(r), "leva_apertura": r["leva_apertura"], "leva_sera": r["leva_sera"],
                   "entrate_in_ritardo": [int((ritardo != 0).sum()), int((ritardo.abs() > 5).sum())], "uscite_in_ritardo": [int((rit_u != 0).sum()), int((rit_u.abs() > 5).sum())],
                   "esecuzioni_con_spesa_tripla": int(K.forti(o.entrata).sum() + K.forti(uscite.uscita).sum()),
                   "giorni_brutti": {g: float(r["serie"][g]) for g in GIORNI_BRUTTI},
                   "per_coppia_somma": {k: float(x) for k, x in r["contributi"].sum().items()},
                   "per_coppia_operazioni": o.groupby("coppia").size().to_dict()}
        registra(v, parametri[v], "eseguita", e["sharpe"], e["rendimento_annuo"], e["scritta"])
        r["serie"].rename("netto").rename_axis("giorno").to_csv(f"{QUI}/serie_{v}.csv", float_format="%.10f")
        tab = pd.DataFrame({"entrata_utc": o.entrata, "uscita_utc": o.uscita, "coppia": o.coppia, "quantita": o.lato * o.quota})
        for k in ("lordo", "diff", "scarto", "tassi", "margine", "netto"):
            tab[{"lordo": "prezzo_prima_delle_spese", "diff": "differenza"}.get(k, k)] = o[k] / o["E"]
        tab.sort_values(["entrata_utc", "coppia"]).to_csv(f"{QUI}/operazioni_{v}.csv.gz", index=False, float_format="%.8f")
    # letture accanto sulla versione A (non sono versioni)
    bA = K.bersagli_gruppo(segnali["A"])
    for nome, opz in (("senza_spese", {"diff": 0, "scarto": 0, "notte": 0}), ("senza_interessi", {"diff": 1, "scarto": 1, "notte": 0}),
                      ("differenza_doppia", {"diff": 2, "scarto": 1, "notte": 1})):
        for v in "ABC":
            r = K.conto(K.GRUPPO, K.bersagli_gruppo(segnali[v]), 0.5, prezzi, opz)
            e = esame.esame(r["serie"], sh)
            riep[v][nome] = {k: e[k] for k in ("sharpe", "t_robusto", "rendimento_annuo", "anni_in_perdita", "per_anno")}
    # dentro il giorno
    for v, x in dentro_il_giorno(ris, prezzi).items():
        riep[v]["dentro_il_giorno"] = x
    # coppie da sole, versione A
    soli, pari = {}, {}
    for c in K.COPPIE28:
        b, pari[c] = K.bersagli_coppia(segnali["punteggi91"], c)
        soli[c] = K.conto([c], b, 1.0, prezzi)
    shc = [esame.sharpe(r["serie"]) for r in soli.values()]
    righe = []
    for c, r in soli.items():
        e = esame.esame(r["serie"], shc)
        s = parti(r)
        righe.append({"coppia": c, "rendimento_annuo": e["rendimento_annuo"], "sharpe": e["sharpe"], "t_robusto": e["t_robusto"], "probabilita": e["probabilita"],
                      "discesa_max": e["discesa_max"], "anni_in_perdita": len(e["anni_in_perdita"]), "esame": e["scritta"], "mesi_in_guadagno": e["mesi_in_guadagno"],
                      "operazioni": len(r["operazioni"]), "settimane_in_pari": pari[c], "prezzo_anno": s["lordo"], "differenza_anno": s["diff"], "scarto_anno": s["scarto"],
                      "tassi_anno": s["tassi"], "margine_anno": s["margine"], "contributo_nel_gruppo_A": riep["A"]["per_coppia_somma"].get(c, np.nan)})
    pc = pd.DataFrame(righe).sort_values("rendimento_annuo", ascending=False)
    pc.to_csv(f"{QUI}/per_coppia.csv", index=False, float_format="%.6f")
    pd.DataFrame({c: r["serie"] for c, r in soli.items()}).rename_axis("giorno").to_csv(f"{QUI}/serie_coppie_A.csv.gz", float_format="%.8f")
    registra("A", "28 coppie da sole, quota 1", "eseguita", scritta=f"passano {int((pc.esame == 'esame intero: passa').sum())} su 28")
    with open(QUI + "/riepilogo.json", "w", encoding="utf-8") as f:
        json.dump(riep, f, indent=1, default=float)
    # controlli 2 e 3 della correzione sul calendario
    d = voci.leggi()
    d = d[d.giorno >= "2016-01-01"]
    for valuta, voce, ammessi in (("AUD", "Employment Change", [3]), ("EUR", "German ZEW Economic Sentiment", [1]), ("CAD", "Employment Change", [4]), ("USD", "Unemployment Claims", [2, 3])):
        x = d[(d.Currency == valuta) & (d.Event == voce)]
        print("giorno fisso", valuta, voce, int(x.giorno.dt.dayofweek.isin(ammessi).sum()), "su", len(x))
    u = voci.uscite()
    fs = u.assign(fs=u.giorno.dt.dayofweek > 4).groupby(["valuta", "voce"]).fs.mean()
    print("sabato o domenica, quota massima per voce:", float(fs.max()), "voci", len(fs))
    print("fatto")


if __name__ == "__main__":
    main()
