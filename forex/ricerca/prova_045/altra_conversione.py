"""Seconda lettura della conversione in dollari: il guadagno di ogni giorno al cambio della sera dello stesso giorno invece di quello del giorno prima.
Stesse posizioni, stesse spese, stesse tre versioni. Conta anche i giorni con posizioni oltre 2 volte il conto."""
from calcolo import *
import gc, json, time
from forex.ricerca.esame import esame, sharpe

ev = eventi_forti(); r = rendimenti()
VERS = {v: pesi_coppie(pesi_valute(r, v)) for v in "ABC"}; LETT = pesi_lettura(r)
info, oggi = {}, {}
for c in sorted(set(LETT) | {c for p in VERS.values() for c in p}):
    info[c] = prepara(c, ev)
    a, b = c[:3], c[3:]
    conv = np.ones(N) if b == "USD" else 1 / info[c]["mark"] if a == "USD" else dati.in_dollari(b).reindex(CAL).ffill().bfill().to_numpy()
    oggi[c] = dict(info[c], prima=conv)
    gc.collect()
ris = {}
sim = {v: simula(oggi, VERS[v]) for v in "ABC"}
s = [sharpe(sim[v]["netto"]) for v in "ABC"]
righe = []
ora = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())
for v, z in sim.items():
    e = esame(pd.Series(z["netto"], index=CAL), s)
    lordo = float(((z["lordo_vecchio"] + z["lordo_nuovo"]).sum(axis=1) / z["Eprima"]).sum() / (N / 260))
    base = simula(info, VERS[v])
    somma = sum(np.abs(base["q"][:, j]) * info[c]["mark"] * info[c]["prima"] for j, c in enumerate(base["nomi"])) / base["Eprima"]
    ris[v] = dict(esame=e, lordo_anno=lordo, giorni_oltre_2_05=int((somma > 2.05).sum()), finale=float(z["finale"]))
    righe.append(dict(ora=ora, versione=f"{v}, seconda lettura (cambio dello stesso giorno)", esame=e["scritta"], rendimento_annuo=round(e["rendimento_annuo"], 6), sharpe=round(e["sharpe"], 4),
                      t_robusto=round(e["t_robusto"], 3), probabilita=round(e["probabilita"], 4), discesa_max=round(e["discesa_max"], 4)))
lett = {c: simula(oggi, {c: LETT[c]}) for c in sorted(LETT)}
sc = [sharpe(z["netto"]) for z in lett.values()]
es = {c: esame(pd.Series(z["netto"], index=CAL), sc) for c, z in lett.items()}
ris["coppie"] = dict(passano=sum(e["passa"] for e in es.values()), in_guadagno=sum(e["rendimento_annuo"] > 0 for e in es.values()), mediana=float(np.median([e["rendimento_annuo"] for e in es.values()])))
righe.append(dict(ora=ora, versione="lettura per coppia, seconda lettura", esame=f"{ris['coppie']['passano']} coppie su {len(es)} passano", rendimento_annuo=round(ris["coppie"]["mediana"], 6)))
vecchio = pd.read_csv(QUI / "varianti.csv", nrows=0).columns
pd.DataFrame(righe).reindex(columns=vecchio).to_csv(QUI / "varianti.csv", mode="a", header=False, index=False)
(QUI / "altra_conversione.json").write_text(json.dumps(ris, indent=1, default=str))
for v in "ABC":
    e = ris[v]["esame"]; print(v, e["scritta"], round(e["rendimento_annuo"] * 100, 3), round(e["sharpe"], 3), round(e["mesi_in_guadagno"], 1), round(e["discesa_max"], 3), ris[v]["giorni_oltre_2_05"], {a: round(x * 100, 2) for a, x in e["per_anno"].items()}, round(ris[v]["lordo_anno"] * 100, 3))
print(ris["coppie"])
