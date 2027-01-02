"""Controllo a mano: tre operazioni scelte a caso (seme fisso) rifatte dai file grezzi, minuto per minuto, senza il motore. Stampa solo a schermo."""
import math
import random
from pathlib import Path
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.prova_057 import motore

CARTELLA = Path(__file__).parents[1] / "dati" / "minuti"
random.seed(57)
inizi = motore.finestre_forti()
coppie = random.sample(["EURUSD", "GBPUSD", "USDJPY", "AUDNZD", "GBPJPY", "EURCHF"], 3)
casi = [("acquisto a tempo", 1, False), ("vendita a tempo", -1, False), ("protezione", random.choice([1, -1]), True)]
for (cosa, lato, prot), nome in zip(casi, coppie):
    c = motore.Coppia(nome, inizi)
    op = random.choice([x for x in c.operazioni("A") if x["lato"] == lato and x["protetta"] == prot])
    g = motore.GIORNI[op["k"]]
    grezzi = pd.concat([pd.read_parquet(f) for f in sorted(CARTELLA.glob(f"{nome}_{g.year}*.parquet"))]).sort_index().astype(float)
    u = grezzi.index.tz_localize("UTC")
    t8 = (g + pd.Timedelta(hours=8)).tz_localize("Europe/London")
    t16 = (g + pd.Timedelta(hours=16)).tz_localize("Europe/London")
    da = (g - pd.Timedelta(hours=7)).tz_localize("America/New_York")
    prima = grezzi[(u >= da) & (u < t8)]
    H, B = prima["h"].max(), prima["l"].min()
    passo = 0.5 if H >= 50 else 0.05 if H >= 5 else 0.005
    liv = (math.floor(H / passo + 1e-6) + 1) * passo if lato == 1 else (math.ceil(B / passo - 1e-6) - 1) * passo
    soglia = liv * (1 + 0.00002 * lato)
    giorno = grezzi[(u >= t8) & (u < t16)]
    for istante, r in giorno.iterrows():
        if (lato == 1 and r["h"] >= soglia) or (lato == -1 and r["l"] <= soglia):
            break
    te = istante.tz_localize("UTC")

    def spesa(ist):
        forte = bool(motore.in_finestra(pd.Series([ist.value]).to_numpy() * (1 if ist.unit == "ns" else 1000), inizi)[0])
        return float(spese.differenza(nome, [ist.tz_localize(None)], [forte])[0]), spese.scarto(nome) * (3 if forte else 1)

    d_e, s_e = spesa(te.as_unit("ns"))
    grezzo_e = max(soglia, r["o"]) if lato == 1 else min(soglia, r["o"])
    pe = grezzo_e * (1 + d_e) * (1 + s_e) if lato == 1 else grezzo_e * (1 - s_e)
    stop = liv * (1 - 0.0015 * lato)
    fine = min(te + pd.Timedelta(minutes=60), t16.tz_convert("UTC"))
    esce = None
    for ist, m in grezzi[(grezzi.index >= istante) & (grezzi.index < istante + pd.Timedelta(days=5))].iterrows():
        x = ist.tz_localize("UTC").as_unit("ns")
        d_x, s_x = spesa(x)
        if x >= fine and ist > istante:
            pu = m["o"] * (1 - s_x) if lato == 1 else m["o"] * (1 + d_x) * (1 + s_x)
            esce, perche = x, "tempo"
            break
        if lato == 1 and m["l"] <= stop:
            pu = (stop if ist == istante else min(stop, m["o"])) * (1 - s_x)
            esce, perche = x, "protezione"
            break
        if lato == -1 and m["h"] * (1 + d_x) >= stop:
            pu = (stop if ist == istante else max(stop, m["o"] * (1 + d_x))) * (1 + s_x)
            esce, perche = x, "protezione"
            break
    netto = lato * (pu / pe - 1)
    lon = lambda x: x.tz_convert("Europe/London").strftime("%H:%M")
    print(f"{cosa}: {nome} {g.date()} lato {lato:+d}; minuti prima delle 8: {len(prima)}; H {H:.5f} B {B:.5f} livello {liv:.5f}")
    print(f"  entrata {lon(te)} Londra a {pe:.5f} (differenza {d_e*100:.4f}%, scarto {s_e*100:.4f}%); uscita {lon(esce)} ({perche}) a {pu:.5f} (diff. {d_x*100:.4f}%, scarto {s_x*100:.4f}%)")
    print(f"  netto a mano {netto*100:+.5f}%, motore {op['netto']*100:+.5f}%; ore motore {lon(pd.Timestamp(op['e'], tz='UTC'))}-{lon(pd.Timestamp(op['u'], tz='UTC'))}; notti {op['k_u']-op['k']}; uguale: {abs(netto-op['netto']) < 1e-9}")
