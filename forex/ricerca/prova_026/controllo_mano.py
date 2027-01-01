"""Controllo a mano: rifà alcune operazioni con un programma separato, minuto per minuto. A schermo soltanto (ci sono prezzi)."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_026 import segnale as s, motore

NY = s.NY


def speciale(coppia, istante, dec):
    """Per 3? Scritto da capo, un istante alla volta."""
    u = pd.Timestamp(istante).tz_localize("UTC")
    liste = [(u.tz_convert(NY), [(8, 30), (10, 0), (14, 0)]),
             (u.tz_convert("Europe/London"), [(12, 0), (7, 0) if u.year >= 2020 else (9, 30)]),
             (u.tz_convert("Europe/Berlin"), [(14, 15) if u >= pd.Timestamp("2022-07-01", tz="UTC") else (13, 45)])]
    for loc, ore in liste:
        for ora, minuto in ore:
            if abs(loc.hour * 60 + loc.minute - ora * 60 - minuto) <= 5:
                return 3
    for v in (coppia[:3], coppia[3:]):
        for e in dec.get(v, []):
            if abs((pd.Timestamp(istante) - e).total_seconds()) <= 300:
                return 3
    return 1


def rifai(coppia, scheda, tenuta, dec):
    d = dati.minuti(coppia, [scheda["fine"].year - 1, scheda["fine"].year, scheda["fine"].year + 1] if 2016 < scheda["fine"].year < 2024 else [scheda["fine"].year])
    fine = scheda["fine"]
    cand = d[(d.index >= fine - pd.Timedelta(hours=1)) & (d.index < fine)]
    apertura, chiusura = cand["o"].iloc[0], cand["c"].iloc[-1]
    dopo = d[d.index >= fine]
    te = dopo.index[0]
    lato = 1 if chiusura < apertura else -1
    ob, pr = (apertura + chiusura) / 2, 2 * chiusura - apertura
    sp = lambda x: spese.differenza(coppia, [x])[0] * speciale(coppia, x, dec)
    sl = lambda x: spese.scarto(coppia) * speciale(coppia, x, dec)
    ny = te.tz_localize("UTC").tz_convert(NY)
    giorno = (ny + pd.Timedelta(hours=7)).date()
    limite = min(te + pd.Timedelta(hours=tenuta), pd.Timestamp(f"{giorno} 15:55", tz=NY).tz_convert("UTC").tz_localize(None))
    entrata = dopo["o"].iloc[0] * ((1 + sp(te)) * (1 + sl(te)) if lato == 1 else (1 - sl(te)))
    for ist, r in dopo.iterrows():
        if ist >= limite:
            prezzo, motivo = r["o"] if lato == 1 else r["o"] * (1 + sp(ist)), "tempo"
        else:
            a = 1.0 if lato == 1 else 1 + sp(ist)
            ap, alto, basso = r["o"] * a, r["h"] * a, r["l"] * a
            if (lato == 1 and basso <= pr) or (lato == -1 and alto >= pr):
                oltre = ap <= pr if lato == 1 else ap >= pr
                prezzo, motivo = ap if oltre else pr, "protezione"
            elif ist > te and ((lato == 1 and alto >= ob * (1 + sl(ist))) or (lato == -1 and basso <= ob * (1 - sl(ist)))):
                prezzo, motivo = ob, "obiettivo"
            else:
                continue
        uscita = prezzo * ((1 - sl(ist)) if lato == 1 else (1 + sl(ist)))
        netto = lato * (uscita / entrata - 1)
        print(f"{coppia} lato {lato} candela {apertura:.5f}->{chiusura:.5f} obiettivo {ob:.5f} protezione {pr:.5f}")
        print(f"  entrata {te} {entrata:.5f} diff {sp(te):.5%} scarto {sl(te):.4%} | uscita {ist} {motivo} {uscita:.5f} diff {sp(ist):.5%} scarto {sl(ist):.4%}")
        return dict(entrata=te, uscita=ist, motivo=motivo, netto_prezzo=netto, lato=lato)


def main():
    rng = np.random.default_rng(26)
    dec = s.decisioni()
    richieste = [("GBPUSD", 1, None), ("EURJPY", -1, None), ("AUDNZD", None, "protezione"), ("USDCAD", None, "obiettivo"), ("EURCHF", -1, "obiettivo")]
    for coppia, lato, motivo in richieste:
        m = motore.prepara(coppia, dec)
        q = motore.candidati(m, dec, ("A",))["A"]
        schede = []
        for r in q.itertuples():
            x = motore.operazione(m, r.fine, r.o, r.c, 4, 1, percorso=False)
            if not isinstance(x, str):
                schede.append(x[0])
        scelte = [x for x in schede if (lato is None or x["lato"] == lato) and (motivo is None or x["motivo"] == motivo) and x["notti"] == 0]
        x = scelte[int(rng.integers(len(scelte)))]
        x = {**x, "fine": pd.Timestamp(x["fine"])}
        y = rifai(coppia, x, 4, dec)
        motore_np = x["lordo"] - x["differenza"] - x["scarto"]
        cambio = motore.cambio_prima(m, x["giorno"])
        uguale = (pd.Timestamp(x["entrata"]) == y["entrata"] and pd.Timestamp(x["uscita"]) == y["uscita"] and x["motivo"] == y["motivo"]
                  and x["lato"] == y["lato"] and abs(motore_np - y["netto_prezzo"]) < 1e-9)
        print(f"  coincide: {uguale} (motivo {x['motivo']}, giorno {x['giorno']}, cambio {cambio:.4f})")
    notturne = []
    for coppia in ("EURHUF", "USDTRY", "USDZAR", "GBPUSD"):
        m = motore.prepara(coppia, dec)
        for r in motore.candidati(m, dec, ("A",))["A"].itertuples():
            x = motore.operazione(m, r.fine, r.o, r.c, 4, 1, percorso=False)
            if not isinstance(x, str) and x[0]["notti"]:
                notturne.append(x[0])
        if notturne:
            break
    if notturne:
        x = notturne[0]
        g = pd.Timestamp(x["giorno"])
        t = spese.tassi().loc[g]
        a, b = x["coppia"][:3], x["coppia"][3:]
        marg = max(spese.MARGINE.get(a, spese.MARGINE_BASE), spese.MARGINE.get(b, spese.MARGINE_BASE))
        triple = 3 if g.dayofweek == (3 if x["coppia"] in spese.GIOVEDI else 2) else 1
        atteso = (x["lato"] * (t[a] - t[b]) - marg) / 360 * triple
        print(f"notte: {x['coppia']} lato {x['lato']} {g.date()} tassi {t[a]:.4f}/{t[b]:.4f} atteso {atteso:.6f} motore {x['interessi']:.6f} notti {x['notti']} uscita {x['uscita']}")
    else:
        print("notte: nessuna operazione con una notte nelle coppie guardate")


if __name__ == "__main__":
    main()
