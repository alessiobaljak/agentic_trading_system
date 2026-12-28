"""Prova 207: 5 scelte rifatte a mano, tabella degli eventi senza simbolo, registro delle 4 versioni. Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_207.chiusura"""
import csv, hashlib, json, warnings
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_207 import dati as X
from stock.ricerca.prova_207.eventi import D

QUI = Path(__file__).parent
# Che fine hanno fatto gli eventi senza simbolo: letto nei documenti dell'8-K e nell'elenco dei moduli della SEC (scritto a mano, per cik).
QUOTATE_DOPO = {1346980: "fuori borsa; in borsa (NYSE) solo nel 2018", 949039: "non quotata; in borsa (NYSE) solo nel 2022", 1403853: "in borsa (NYSE American) da ottobre 2017, due mesi dopo",
                1567892: "fuori borsa; in borsa (NYSE American) solo da ottobre 2022, quattro mesi dopo", 1603923: "fuori borsa; in borsa (Nasdaq) solo nel 2021",
                75488: "controllata di PG&E: azioni ordinarie non quotate; la capogruppo è un evento a parte, con simbolo PCG"}


def a_mano(o):
    """5 righe della V0 a caso, rifatte dai file grezzi con un conto separato da dati.operabile."""
    e = pd.read_csv(D / "eventi_base.csv", keep_default_na=False).set_index("acc")
    cal = [str(x.date()) for x in X.V.calendario()]; R = []
    for r in o[(o.versione == "V0") & (o.stato != "mai scambiata")].sample(5, random_state=207).itertuples():
        giorno = e.accettato[r.acc][:10]; dopo = [g for g in cal if g > giorno]; ingresso = dopo[20]
        for lettura in ("allora", "oggi"):
            d = pd.read_csv(D / "barre" / f"{r.acc}_raw_{lettura}.csv.gz")
            if (d.Volume > 0).any(): break
        b = {g: (c, v) for g, c, v in zip(d.ora, d.Close, d.Volume) if v > 0}
        valori = sorted(b[g][0] * b[g][1] if g in b else 0.0 for g in dopo[:20]); med = (valori[9] + valori[10]) / 2
        quota = sum(g in b for g in dopo[:20]) / 20; prezzo = b.get(ingresso, (None,))[0]
        stato = ("nessuno scambio il giorno d'ingresso" if prezzo is None else "scambi in meno di tre quarti delle sedute" if quota < .75
                 else "prezzo sotto 5" if prezzo < 5 else "controvalore sotto 1 milione" if med < 1e6 else "ok")
        R.append(dict(simbolo=r.simbolo, giorno_8k=giorno, ingresso=ingresso, prezzo=prezzo, mediana_milioni=round(med / 1e6, 2), quota_sedute=quota, a_mano=stato, programma=r.stato, uguale=stato == r.stato))
    return pd.DataFrame(R)


def main():
    o = pd.read_csv(D / "operabili.csv")
    m = a_mano(o); m.to_csv(QUI / "a_mano.csv", index=False); print(m.to_string(index=False))
    e = pd.read_csv(D / "eventi_base.csv", keep_default_na=False)
    s = e[e.simbolo == ""].copy(); s["nome"] = [pd.read_csv(D / "doc" / f"cik{c}.csv", keep_default_na=False).nome.iloc[0] for c in s.cik]
    s["che_fine"] = [QUOTATE_DOPO.get(c, "nessuna quotazione in borsa trovata (tolta dal listino, non quotata o solo fuori borsa)") for c in s.cik]
    s[["cik", "nome", "accettato", "visti", "che_fine"]].to_csv(QUI / "senza_simbolo.csv", index=False)
    ok = o[o.stato == "ok"].merge(e[["acc", "accettato"]], on="acc"); cal = X.V.calendario()
    ok["ingresso"] = [str(cal[int(i)].date()) for i in ok.e]
    ok[["versione", "simbolo", "accettato", "ingresso", "mediana", "acc"]].sort_values(["versione", "ingresso"]).to_csv(QUI / "operazioni_scelte.csv", index=False)
    codice = hashlib.sha1(b"".join((QUI / n).read_bytes() for n in ("eventi.py", "scarica.py", "dati.py", "controlli.py"))).hexdigest()[:10]
    regole = hashlib.sha1((QUI / "REGOLE.md").read_bytes()).hexdigest()[:10]
    f = QUI / "varianti.csv"; assert not f.exists(), "il registro si scrive in sola aggiunta: una volta"
    with f.open("w", newline="", encoding="utf-8") as g:
        w = csv.writer(g); w.writerow(["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "impronta_regole", "impronta_codice", "seme", "giorni", "operazioni", "misure", "esito", "note"])
        for v, p in X.VERSIONI.items():
            par = {**p, "peso_massimo": 0.10, "spese_titoli": 0.0015, "spese_spy": 0.0002}
            x = o[(o.versione == v) & (o.stato == "ok")]
            w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), "207", v, json.dumps(par), hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10], "1 giorno (eventi)",
                        regole, codice, "nessuno", "", len(x), "{}", "non misurabile", "controllo 3: V0 con 20 operazioni, meno di 40; nessun rendimento calcolato"])
    print("versioni registrate 4 | senza simbolo", len(s))


if __name__ == "__main__":
    warnings.filterwarnings("ignore"); main()
