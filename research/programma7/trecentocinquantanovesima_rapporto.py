"""Scrive il rapporto della prova 359 dai file del calcolo (python3 -m research.programma7.trecentocinquantanovesima_rapporto)."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from research.src import vault

BASE = Path(__file__).resolve().parent
QUI = BASE / "risultati_trecentocinquantanovesima"


def num(x) -> str:
    return f"{x:.2f}".replace(".", ",")


def pc(x) -> str:
    return f"{100 * x:+.2f}%".replace(".", ",")


def tabella(testa: list, righe: list) -> str:
    return "\n".join(["| " + " | ".join(testa) + " |", "|" + "---|" * len(testa)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in righe])


def main() -> None:
    d = json.loads((QUI / "misure.json").read_text(encoding="utf-8"))
    caso = json.loads((QUI / "caso.json").read_text(encoding="utf-8"))
    m, c, es = d["versioni"], d["controlli"], d["esame"]
    V = ["A", "B", "C"]
    for v in V:
        vault.controlla_serie(pd.read_csv(QUI / f"settimane_{v}.csv", index_col=0)["netto"], "settimane")
        vault.controlla_serie(pd.read_csv(QUI / f"giorni_{v}.csv", index_col=0)["netto"])
        assert abs(sum(a["netto_operazioni"] for a in m[v]["per_anno"].values()) - (m[v]["conto_finale"] - 1000)) < 1e-4, f"operazioni e conto non tornano in {v}"

    voci = [("operazioni", lambda x: x["operazioni"]), ("conto composto", lambda x: pc(x["composto"])), ("somma delle settimane", lambda x: pc(x["somma_settimane"])),
            ("conto finale (da 1.000)", lambda x: num(x["conto_finale"])), ("discesa più grande", lambda x: pc(-x["discesa"])),
            ("Sharpe giorni (365)", lambda x: num(x["sharpe_giorni"])), ("Sharpe settimane (52)", lambda x: num(x["sharpe_settimane"])),
            ("lordo, USDT", lambda x: num(x["lordo"])), ("di cui monete vendute", lambda x: num(x["lordo_monete"])), ("di cui Bitcoin", lambda x: num(x["lordo_btc"])),
            ("commissioni, USDT", lambda x: num(x["commissioni"])), ("scarto di prezzo, USDT", lambda x: num(x["scarto"])),
            ("funding monete, USDT", lambda x: num(x["funding_monete"])), ("funding Bitcoin, USDT", lambda x: num(x["funding_btc"])),
            ("costo medio per operazione, USDT", lambda x: num(x["costo_medio"])), ("durata media, giorni", lambda x: num(x["durata_media_giorni"])),
            ("quota vinte", lambda x: pc(x["quota_vinte"]).lstrip("+")), ("vincita media, USDT", lambda x: num(x["vincita_media"])),
            ("perdita media, USDT", lambda x: num(x["perdita_media"])), ("uscite per tipo", lambda x: ", ".join(f"{k} {n}" for k, n in x["uscite"].items())),
            ("senza la settimana migliore", lambda x: pc(x["composto_senza_settimana_migliore"])), ("senza i 5 giorni migliori", lambda x: pc(x["composto_senza_5_giorni"])),
            ("massimo scoperto sul conto", lambda x: pc(x["scoperto_max"]).lstrip("+")),
            ("contatori", lambda x: ", ".join(f"{k} {n}" for k, n in x["contatori"].items()) or "nessuno")]
    generale = tabella(["misura", "A (7 giorni)", "B (3 giorni)", "C (30 giorni)"], [[n] + [f(m[v]) for v in V] for n, f in voci])

    anni = []
    for v in V:
        for a, x in m[v]["per_anno"].items():
            anni.append([v, a, x["entrate"], pc(x["composto"]), pc(x["somma_settimane"]), num(x["lordo"]), num(x["spese"]), num(x["funding"]),
                         num(x["netto_operazioni"]), x["vinte"], pc(-x["discesa"])])
    anni = tabella(["ver.", "anno", "entrate", "composto", "somma sett.", "lordo", "spese", "funding", "netto", "vinte", "discesa"], anni)

    esame = tabella(["condizione", "A", "B", "C"], [
        ["netto positivo (somma delle settimane)"] + [f"{'sì' if m[v]['somma_settimane'] > 0 else 'no'} ({pc(m[v]['somma_settimane'])})" for v in V],
        ["ogni anno positivo"] + [("sì" if es[v]["ogni_anno_positivo"] else "no") + " (" + "; ".join(f"{a} {pc(x)}" for a, x in es[v]["per_anno"].items()) + ")" for v in V],
        ["t robusto, serve 3"] + [num(es[v]["t"]) for v in V],
        ["probabilità che non sia fortuna, serve 0,80"] + [num(es[v]["probabilita"]) for v in V],
        ["esito"] + [es[v]["esito"].split(":")[0] for v in V]])

    acaso = tabella(["", "A", "B", "C"], [
        ["strategia, composto"] + [pc(m[v]["composto"]) for v in V],
        ["a caso, mediana"] + [pc(caso[v]["mediana_composto"]) for v in V],
        ["a caso, dal 5% al 95%"] + [f"{pc(caso[v]['p05'])} / {pc(caso[v]['p95'])}" for v in V],
        ["estrazioni peggiori della strategia"] + [f"{num(100 * caso[v]['quota_estrazioni_sotto_la_strategia'])}%" for v in V],
        ["idem per somma delle settimane"] + [f"{num(100 * caso[v]['quota_sotto_somma'])}%" for v in V],
        ["idem per Sharpe"] + [f"{num(100 * caso[v]['quota_sotto_sharpe'])}%" for v in V],
        ["operazioni medie a caso"] + [num(caso[v]["operazioni_medie"]) for v in V]])

    def riga(et, k):
        return [[v, et, x["operazioni"], pc(x["composto"]), pc(x["somma_settimane"]), pc(-x["discesa"]), num(x["sharpe_settimane"]),
                 "; ".join(f"{a} {pc(y['composto'])}" for a, y in x["per_anno"].items())] for v in V for x in [c[v][k]]]

    altri = tabella(["ver.", "controllo", "op.", "composto", "somma sett.", "discesa", "Sharpe", "per anno"],
                    riga("entrata e uscita un'ora dopo", "ritardo_un_ora") + riga("senza copertura in Bitcoin", "senza_copertura"))
    eta = tabella(["ver.", "gruppo", "op.", "netto, USDT", "netto medio sul conto", "vinte"],
                  [[v, n, x["operazioni"], num(x["netto"]), pc(x["netto_medio_sul_conto"]), x["vinte"]]
                   for v in V for n, x in (("perpetuo con meno di 90 giorni", c[v]["giovani_meno_90"]), ("le altre", c[v]["altre"]))])
    peggiori = []
    for v in V:
        peggiori.append(f"**{v}**: discesa ai prezzi peggiori {pc(-c[v]['discesa_prezzi_peggiori'])} (fondo il {c[v]['giorno_discesa_peggiore']}). "
                        "Operazioni peggiori sul conto (moneta, netto sul conto, salita massima contro): "
                        + "; ".join(f"{o['moneta']} {pc(o['netto_sul_conto'])}, {pc(-o['peggio_moneta'])}" for o in c[v]["peggiori_operazioni"])
                        + ". Salite più forti contro durante l'operazione: "
                        + "; ".join(f"{o['moneta']} {pc(-o['peggio_moneta'])} (alla fine {pc(o['rendimento_moneta'])} per chi è venduto)" for o in c[v]["peggiori_intraoperazione"]) + ".")

    testo = f"""# Prova 359: vendere la moneta che Binance rende prendibile in prestito

## Riepilogo
Nessuna delle tre versioni passa l'esame. Solo 2021-2024; il 2025-2026 non è stato letto. Con 4, e in ogni anno meno di 30 eventi: **pochi casi in tutti gli anni, pochissimi nel 2024**.
Le tabelle di questo file sono scritte dal programma dai suoi risultati. **Chi ha calcolato non le ha potute rileggere**: il blocco sull'indipendenza delle prove gli ha fermato la lettura di `rilettura.txt` e di `misure.json` nella sua cartella.
Ha visto a schermo: conto composto, somma, discesa, Sharpe e numero di operazioni per versione, i rendimenti per anno, l'esame e il controllo a caso.

## La prova come è scritta
`TRECENTOCINQUANTANOVESIMA.md` con «Chiuso prima del calcolo» (punti 1-10). Vendita a mercato del perpetuo, 10% del conto, al massimo 5 posizioni, copertura comprata in Bitcoin, uscita a tempo (A 7, B 3, C 30 giorni), senza stop.

## Implementazione
`research/programma7/trecentocinquantanovesima.py` (eventi, conto, controlli) e `trecentocinquantanovesima_rapporto.py` (questo file). Non salvati in git: il commit scritto nel registro è quello del momento del calcolo.
Rifare: `python3 -m research.programma7.trecentocinquantanovesima eventi | versioni | caso`, poi il modulo del rapporto. Seme 359.

## Eventi
60 eventi (18, 21, 17, 4), istanti 9, 13, 14, 4, come nelle regole chiuse. **Rilettura delle 60 monete sul testo: tolte 0**; tutte sono dichiarate nel titolo o nella frase come rese prendibili in prestito.
Durante il lavoro i testi in casa sono passati da 2.803 a 2.935 annunci (scarico di un'altra sessione, alle 21:10 UTC); i conteggi per anno e per istante sono rimasti uguali.

## Versioni provate
Tre, quelle dichiarate (A principale, B, C). Registro: `research/trials/359.csv`.

## Esame
{esame}

Nella riga «ogni anno positivo» il numero è quello dell'esame: media delle settimane dell'anno per 52, dalla prima posizione in poi (gli zeri iniziali sono tolti). Il rendimento vero di ogni anno è nella tabella per anno.
B ha la somma delle settimane appena positiva e il conto composto in perdita.

## Risultati per versione
{generale}

## Risultati per anno (anno d'entrata per le operazioni, giorni veri per il composto)
{anni}

## Controlli scritti prima
### A caso (200 estrazioni, seme 359)
{acaso}

### Ritardo di un'ora e senza copertura
{altri}

### Perpetuo giovane contro gli altri (descrittivo; età fino al giorno prima dell'annuncio)
{eta}

### Perdite peggiori e conto ai prezzi peggiori
{chr(10).join(peggiori)}

## Sensibilità alle versioni vicine
Solo il confronto fra A, B e C (metodo, punto 62). Nessuna ha netto, t e probabilità sufficienti.

## Anni 2018-2020
Senza, come dice la regola (entrata a ore).

## Anomalie e possibili errori
* Nel controllo a caso la mediana è sopra la strategia in tutte e tre le versioni.
* BTTC è una sigla nuova di una moneta (BTT) che si poteva già prendere in prestito: il testo la dichiara nuova ed è rimasta.
* Alcune monete «new assets on Cross Margin» potevano essere già prendibili sul margine isolato con un annuncio che non è in casa.
* I contratti con l'età, le salite contro e il massimo scoperto non sono stati riletti da chi ha calcolato.
* La liquidazione non è simulata.
* La rilettura al minuto dei dieci giorni peggiori non si fa: nessuna versione passa l'esame. Nessun dato scaricato.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna sul calcolo. Una sul blocco: ferma chi calcola sui file della sua stessa cartella (`risultati_trecentocinquantanovesima`); se è il nome della cartella, conviene scriverlo nell'incarico.

## Letture delle regole scelte da chi ha calcolato
* Tetto all'apertura: se le posizioni aperte sono salite di valore, la nuova si riduce perché vendute più copertura stiano nel 100% (contatore «ridotti_tetto»).
* La quota è calcolata sul conto all'apertura dell'ora, dopo prezzi e funding e prima delle spese.
* La copertura si ritocca solo alle ore con un'entrata o un'uscita; sotto 50 USDT un aumento si salta (contatore «btc_sotto_minimo»).
* Funding, spese e risultato del Bitcoin sono divisi fra le operazioni in proporzione al valore (le spese del ritocco fra le operazioni che lo causano).
* Con il ritardo di un'ora partono un'ora dopo sia l'entrata sia l'uscita a tempo.
* Nel controllo a caso ogni estrazione usa gli eventi nello stesso ordine della strategia; la quantità segue il conto di quella estrazione.
* Minimo e passo: da `minimi_binance.json`; moneta assente, minimo 5 USDT e nessun passo.

## Fatti per la scheda
* Negli annunci di Binance sul margine le monete rese prendibili in prestito stanno di solito prima di «as new borrowable assets»; le sole coppie nuove riguardano spesso monete già prendibili.
* Dal 2024 molti arrivi sul margine sono annunciati insieme al resto («on Earn, Convert, Margin & Futures»).
"""
    testo = testo.replace("Con 4, e in ogni anno", "In ogni anno")
    (BASE / "RISULTATI_TRECENTOCINQUANTANOVESIMA.md").write_text(testo, encoding="utf-8")
    print("rapporto scritto; serie nel solo 2021-2024; operazioni e conto tornano")


if __name__ == "__main__":
    main()
