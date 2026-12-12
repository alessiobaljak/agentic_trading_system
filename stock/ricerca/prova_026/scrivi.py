"""Scrive RISULTATI.md della prova 26 (legge risultati/risultati.json). Lancio: python3 -m stock.ricerca.prova_026.scrivi"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).parent
o = json.loads((QUI / "risultati" / "risultati.json").read_text(encoding="utf-8"))
d = pd.DataFrame(o["variabili"]).T
for c in ["sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita", "beta", "sharpe_senza_costi", "costo_bp_giorno", "p_sconto", "p_sconto_n",
          "p_famiglie", "p_batte_spy", "giorni", "sharpe_spy", "giorni_senza_posizione", "giorni_con_posizione", "eventi", "esposizione"]:
    d[c] = pd.to_numeric(d[c], errors="coerce")
for c in ("candidata", "candidata_famiglie", "candidata_senza_sconto", "pochi_eventi"):
    d[c] = d[c].astype(str) == "True"
cop = o["copertura"]
sr = d["sharpe"]
q = sr.quantile([0, .25, .5, .75, 1]).round(2).tolist()
migliore = sr.idxmax()

# correlazione con la prova 22 (EAR), solo lettura
ser = pd.read_csv(QUI / "risultati" / "serie_nette.csv.gz", index_col=0, parse_dates=True)
s22 = pd.read_csv(QUI.parent / "prova_022" / "risultati" / "serie_nette.csv.gz", index_col=0, parse_dates=True)
ear = [c for c in s22.columns if c.startswith("EAR")]
corr = {}
for vn in (migliore, "VENERDI|tenuta=63|lato=corto|contro=spy", "IN_RITARDO|tenuta=63|lato=corto|contro=spy"):
    if vn in ser:
        cc = [ser[vn].corr(s22[e]) for e in ear]
        corr[vn] = (float(np.nanmin(cc)), float(np.nanmax(cc)))


def riga(vn, m):
    anni = ",".join(str(a) for a in m["anni_non_positivi"]) or "nessuno"
    ev = "" if pd.isna(m["eventi"]) else f"{int(m['eventi'])}"
    return (f"| {vn} | {m['inizio']} | {int(m['giorni'])} | {int(m['giorni_senza_posizione'])} | {ev} | {m['sharpe']:.2f} | {m['annuo_composto'] * 100:.1f}% | "
            f"{m['discesa_max'] * 100:.0f}% | {m['t_robusto']:.2f} | {m['p_sconto']:.3f} | {m['p_famiglie']:.3f} | {m['p_batte_spy']:.2f} | {anni} | "
            f"{m['beta']:+.2f} | {m['sharpe_senza_costi']:.2f} | {m['costo_bp_giorno']:.2f} |")


INT = ("| variante | inizio | giorni | giorni senza posizione | eventi | Sharpe (252 giorni) | rendimento annuo composto | discesa più grande | t robusto | "
       "prob. con sconto (N=31) | prob. con famiglie | prob. di battere lo SPY | anni non positivi | beta | Sharpe senza costi | costo (punti base al giorno) |\n"
       "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
L = []
a = L.append
cand = d[d["candidata"]]
a("# Prova 26: il momento del comunicato degli utili, risultati (12 dicembre 2026)\n")
a("## Riepilogo")
a(f"* **Candidate: {len(cand)}.** Esito secondo l'esame scritto prima: **{'promettente per: ' + ', '.join(cand.index) if len(cand) else 'non promettente'}**. "
  f"Calcolate {len(d)} varianti su 31; {len(o['falliti'])} mai in posizione (VENERDI_SERA: solo 258 comunicati in 9 anni, mai 10 titoli attivi insieme, nemmeno a 63 giorni): contano nel registro come fallite e nel conto N = 31.")
a(f"* Sharpe netti: minimo {q[0]}, 25% {q[1]}, mediana {q[2]}, 75% {q[3]}, massimo {q[4]} ({migliore}); positivi {int((sr > 0).sum())} su {len(sr)}; "
  f"positivi senza costi {int((d['sharpe_senza_costi'] > 0).sum())}. Soglia dello sconto (N = 31, V di tutte): Sharpe annuo circa {o['soglia_sharpe_ufficiale']:.2f}. "
  f"Famiglie per correlazione: {o['gruppi']}.")
a(f"* Le 16 classifiche sul ritardo hanno **tutte Sharpe negativo** (da {d[d.famiglia == 'ritardo in classifica']['sharpe'].min():.2f} a {d[d.famiglia == 'ritardo in classifica']['sharpe'].max():.2f}): "
  "nel campione chi ritarda non va peggio, va un po' meglio di chi anticipa. Il verso contrario non era nella griglia e non si prova (vedi proposte).")
a("* I 3 Sharpe positivi con costi sono venerdì a 63 giorni (0,11, sempre in posizione), venerdì a 5 giorni (0,02) e in ritardo a 5 giorni (0,01; questi due con posizione in meno del 15% dei giorni): tutti circa zero; nessuno batte lo SPY con probabilità 0,80 (massimo 0,14).")
a(f"* Registro: `stock/ricerca/prova_026/varianti.csv` (39 righe: 31 + 8 ripetizioni dichiarate, vedi anomalie).\n")
a("## La prova come è scritta e scala di tempo")
a("Regole in `stock/ricerca/prova_026/REGOLE.md` (committate prima del calcolo, commit 30478d1) e `griglia.py`; letture chiuse in `VERIFICA.md`. "
  "Ritardo del comunicato 2.02 sull'anno prima e sulla media dei 3 anni, in classifica (10%/20%, tenuta 21/63 giorni, in pari o con SPY) e a eventi "
  "(IN_RITARDO ≥7 giorni, IN_ANTICIPO ≤−7, VENERDI, VENERDI_SERA, e «due lati»; tenuta 5/21/63). Giorni di borsa, entrata alla chiusura del giorno di reazione, guadagno dal giorno dopo; "
  "costi del motore (0,02% / 0,05%, SPY 0,01%, tassa SEC, prestito 3%). Periodo 2016-2024 (fino al 31/12/2024); il periodo chiuso non è stato toccato.\n")
a("## Implementazione")
a("`segnali26.py` (pulizia dei comunicati, ritardi, matrici, controllo di data), `prova.py` (motore della prova 18 e funzioni della 22 senza modifiche; gamba SPY lunga con copia controllata), "
  "`test_prova26.py` (6 prove del codice, passate), `scrivi.py`. Codice non ancora committato al momento del calcolo (lo fa la sessione principale); seme 18.\n")
a("## Varianti provate")
a(f"31 varianti della griglia, nessuna fuori griglia: 28 calcolate, 3 mai in posizione. Registro in sola aggiunta: `stock/ricerca/prova_026/varianti.csv`. "
  f"Copertura: {cop['quota_azioni_giorno_con_cik'] * 100:.1f}% delle azioni-giorno con CIK; comunicati tenuti nel pannello {cop['comunicati_tenuti_nel_pannello']}; "
  f"eventi (prima dell'ammissione giornaliera) {cop['eventi_per_sigla']}; ritardo sull'anno disponibile sul {cop['copertura_ritardo_anno'] * 100:.0f}% delle azioni-giorno, sulla media sul {cop['copertura_ritardo_media'] * 100:.0f}%.\n")
a("## Risultati (ordinati per Sharpe; tutti i numeri netti dei costi)")
a(INT)
for vn, m in d.sort_values("sharpe", ascending=False).iterrows():
    a(riga(vn, m))
a("\nVarianti VENERDI_SERA (3): nessuna posizione in 9 anni (mai 10 titoli attivi), nessuna misura.\n")
a("## Variante migliore e sensibilità alle varianti vicine")
m = d.loc[migliore]
a(f"Migliore per Sharpe: **{migliore}**: Sharpe {m['sharpe']:.2f}, rendimento annuo composto {m['annuo_composto'] * 100:.1f}%, t robusto {m['t_robusto']:.2f}, probabilità con sconto {m['p_sconto']:.3f}, "
  f"batte lo SPY con probabilità {m['p_batte_spy']:.2f}: **non passa**. Vicine: stesso segnale a 21 giorni Sharpe {d.loc['VENERDI|tenuta=21|lato=corto|contro=spy', 'sharpe']:.2f}, a 5 giorni "
  f"{d.loc['VENERDI|tenuta=5|lato=corto|contro=spy', 'sharpe']:.2f} (quasi sempre senza posizione): il segno non regge fra le tenute vicine. Sharpe senza costi {m['sharpe_senza_costi']:.2f}, costo {m['costo_bp_giorno']:.2f} punti base al giorno.")
a("Correlazione giornaliera con le 16 varianti EAR della prova 22 (solo informazione): " + "; ".join(f"{k}: da {lo:.2f} a {hi:.2f}" for k, (lo, hi) in corr.items()) + ". Nessuna candidata, quindi niente confronto con candidate di altre prove (nessuna prova in `risultati.json` ne ha).\n")
a("## Anomalie e possibili errori di motore o dati")
a("* **Errore mio, corretto con ripetizione dichiarata**: nel primo lancio le 8 classifiche «con SPY» sono fallite per un errore di codice (`-` su una matrice booleana). Corretto (nessun parametro cambiato), "
  "ricalcolato tutto e ri-registrate solo quelle 8 righe come RIPETIZIONE; le 8 righe FALLITA restano nel registro. Le altre 20 varianti sono identiche nelle due esecuzioni (stesso codice, seme fisso).")
a("* VENERDI_SERA mai in posizione (258 eventi in 9 anni): coerente con la regola dei 10 titoli, non un errore.")
a("* Molte varianti a eventi con tenuta corta restano senza posizione quasi tutti i giorni (colonna «giorni senza posizione»): gli Sharpe di H5 riguardano pochi giorni e hanno poco peso.")
a("* IN_ANTICIPO e «due lati» a 5 giorni cominciano solo ad agosto 2019 (prima mai 10 titoli attivi): gli «anni non positivi» prima del 2019 non sono significativi per quelle righe.")
a("* Il ritardo sulla media comincia nel 2017 (servono 3 anni di comunicati dal 2014); gli anni giudicati sono 2017-2024. Nessun errore di dati visto: le date di accettazione sono sempre prima della reazione (controllo automatico).\n")
a("## Varianti non previste che proporrei (non eseguite)")
a("* **Il verso opposto del ritardo in classifica** (comprare chi ritarda, vendere chi anticipa): le 16 classifiche hanno Sharpe tutti negativi, ma provare il verso opposto dopo averlo visto sarebbe una scelta sul risultato; solo con regole nuove scritte prima e con un perché a parte.")
a("* Soglia dei titoli attivi più bassa per gli eventi rari (VENERDI_SERA) o raggruppare la sera di venerdì con la sera dei giorni prima di una festa: solo con regole nuove.\n")
a("## Domande aperte")
a("1. L'8-K/A è stato escluso (la prova 22 li teneva): conferma? 2. «In pari» e «SPY»: ho letto «SPY» come solo i corti in ritardo con SPY lungo (non il contrario, come la 22): conferma?")
a("3. Il minimo di 10 titoli per lato nel «due lati» (invece di 10 in tutto): conferma? 4. Il candidato è deciso con lo sconto N = 31 e V di tutte le 31 (come la 22); con le famiglie non cambia l'esito (nessuna candidata in entrambi i modi). "
  "5. Nessuna variante ha 2016 completo per il ritardo sulla media (parte dal 2017): accettato come limite.\n")
a("## Letture delle regole che ho dovuto scegliere (dettaglio in VERIFICA.md)")
a("8-K/A fuori; pulizia dei 20 giorni in catena sulle date di reazione; ritardo = differenza − 364; ritardo sulla media con numero d'ordine nell'anno solare e limite ±30 giorni; "
  "classifica «SPY» = corti in ritardo + SPY lungo; seme 18 per le parità; eventi: pesi uguali fra attivi, 0,5 + 0,5, ricalcolo giornaliero con finestra r..r+H−1; «due lati» con 10 per lato; "
  "conteggio eventi sui giorni di reazione con titolo ammesso; candidata con sconto N = 31 e V di tutte (come la prova 22).")
(QUI / "RISULTATI.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("RISULTATI.md scritto")
