"""Scrive RISULTATI.md dalla prova 18 (legge risultati/risultati.json). Lancio: python3 -m stock.ricerca.prova_018.scrivi"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).parent
o = json.loads((QUI / "risultati" / "risultati.json").read_text(encoding="utf-8"))
d = pd.DataFrame(o["variabili"]).T
num = ["sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita", "beta", "sharpe_senza_costi", "sharpe_senza_salti", "costo_bp_giorno",
       "p_sconto", "p_sconto_111", "p_famiglie", "p_batte_spy", "giorni", "esposizione", "scambio_giorno", "sharpe_spy", "annuo_somma"]
for c in num:
    d[c] = d[c].astype(float)
d["candidata"] = d["candidata"].astype(float) > 0
d["candidata_2018"] = d["candidata_2018"].astype(float) > 0
d = d.sort_values("sharpe", ascending=False)
cand = d[d["candidata"]]


def riga(vn, m):
    anni = ",".join(str(a) for a in m["anni_non_positivi"]) or "nessuno"
    return (f"| {vn} | {m['inizio']} | {int(m['giorni'])} | {m['sharpe']:.2f} | {m['annuo_composto'] * 100:.1f}% | {m['discesa_max'] * 100:.0f}% | "
            f"{m['t_robusto']:.2f} | {m['probabilita']:.2f} | {m['p_sconto']:.3f} | {m['p_batte_spy']:.2f} | {anni} | {m['beta']:+.2f} | "
            f"{m['sharpe_senza_costi']:.2f} | {m['sharpe_senza_salti']:.2f} | {m['costo_bp_giorno']:.2f} |")


INT = ("| variante | inizio | giorni | Sharpe | rendimento annuo composto | discesa più grande | t robusto | prob. senza sconto | prob. con sconto "
       "| prob. di battere lo SPY | anni non positivi | beta | Sharpe senza costi | Sharpe senza salti >100% | costo (punti base al giorno) |\n"
       "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
sh = d["sharpe"]
q = sh.quantile([0, .1, .25, .5, .75, .9, 1]).round(2).tolist()
L = []
a = L.append
a("# Prova 18: la fabbrica dei segnali fra azioni, risultati (12 dicembre 2026)\n")
a("## Riepilogo")
a(f"* **Candidate: {len(cand)}.** Esito secondo l'esame scritto prima: **non promettente** per tutte le {len(d)} varianti calcolate "
  f"({'nessuna candidata' if not len(cand) else ', '.join(cand.index)}).")
a(f"* **Varianti calcolate: {int(o['n_varianti'])}, fallite: {len(o['falliti'])}.** Le regole dicono 129 (43 segnali × 3 tenute), ma i segnali scritti "
  "sono 37 (VERIFICA.md punto 1): 6 segnali non esistono nel testo e non li ho inventati. Per lo sconto del conto delle prove uso comunque N = 129.")
a(f"* Lo Sharpe più alto netto è {sh.max():.2f} ({d.index[0]}); lo SPY tenuto sugli stessi giorni ha Sharpe circa {d['sharpe_spy'].iloc[0]:.2f}. "
  f"Sharpe netti: minimo {q[0]}, 25% {q[2]}, mediana {q[3]}, 75% {q[4]}, massimo {q[6]}; positivi {int((sh > 0).sum())} su {len(sh)}; "
  f"positivi senza costi {int((d['sharpe_senza_costi'] > 0).sum())}.")
a(f"* Tre varianti (la tendenza lunga 252-21, con tenute 1, 5 e 21) passano la probabilità senza sconto (0,81-0,89) ma non il resto: anni negativi "
  f"(2018, 2021, 2023), t robusto sotto 1,3, probabilità con sconto 0,001, probabilità di battere lo SPY sotto 0,08.")
a("* Non ho giudicato la credibilità.\n")
a("## La prova come è scritta e scala di tempo")
a("Regole: `stock/ricerca/prova_018/REGOLE.md` (commit d4f177e): 12 famiglie di segnali sui titoli dell'universo mensile delle 500 azioni più scambiate "
  "(Alpaca, 2016-2024, con le uscite dalla borsa), comprato il 10% più alto e venduto il 10% più basso, in pari, tenuta di 1, 5 o 21 giorni di borsa con "
  "portafogli sovrapposti, entrata e uscita alla chiusura. Costi 0,02% (primi 100) o 0,05% per lato sul valore cambiato, tassa SEC 0,00206% sulle vendite, "
  "prestito 3% l'anno. Scala di tempo: giorni di borsa, 252 l'anno. Esame: `prova_001/esame.py` (battere lo SPY con probabilità almeno 0,80) più lo sconto "
  "del conto delle prove (N = 129), ogni anno positivo, t robusto almeno 3, beta fra −0,3 e +0,3.\n")
a("## Implementazione")
a("* `fabbrica.py` (motore vettoriale giorni × titoli, riusabile), `segnali.py` (i 37 segnali), `conto.py` (sconto per le prove e famiglie per correlazione, "
  "adattati da `research/programma6/asticella.py` senza toccarlo), `prova.py` (la prova), `scrivi.py` (questo rapporto), `test_fabbrica.py` (10 test, tutti passati: "
  "nessuno sguardo nel futuro per ogni segnale vero e un segnale finto con il domani che viene scoperto; il motore non paga il segnale sulla barra stessa; "
  "portafogli sovrapposti a mano; costi sul valore cambiato con compensazione; costi alti fuori dai primi 100; uscita dalla borsa; classifica del 10%; "
  "meno di 50 ammessi).")
a("* Commit di partenza: d4f177e; il codice della prova non è ancora committato (lo fa la sessione principale). Seme 18. Risultati in `risultati/` "
  "(`risultati.json`, `serie_nette.csv.gz`). Tempo di calcolo circa 70 secondi.\n")
a("## Varianti provate")
a(f"* Totale **{int(o['n_varianti'])}** (37 segnali × tenute 1, 5, 21); nessuna fallita. Registro: `stock/ricerca/prova_018/varianti.csv` (una riga per variante, "
  "in sola aggiunta, con ora, parametri, commit, seme, giorni, misure ed esito).")
a("* Elenco dei segnali: rimbalzo K1-2-3-5-10; tendenza (21,0), (63,0), (126,21), (252,21); notte, giorno e notte meno giorno su K5-21-63-252; "
  "volatilità bassa K21-63; lotteria K21-63; asimmetria K63-252; volume insolito (1 giorno e 5 giorni); salto della notte (rimbalzo e continuazione); "
  "distanza dal massimo K63-252; stagione (mese e giorno della settimana); beta basso 252; combinazione semplice.\n")
a("## Risultati")
a("Tutte le varianti ordinate per Sharpe netto (Sharpe su 252 giorni; «prob. senza sconto» e «prob. con sconto» sono le probabilità che non sia fortuna; "
  "con sconto: N = 129, V di tutti gli Sharpe).\n")
a(INT)
for vn, m in d.iterrows():
    a(riga(vn, m))
a("")
a("### Distribuzione degli Sharpe netti (quanto ci si aspetta dal caso)")
a(f"Percentili 0/10/25/50/75/90/100: {q}. Media {sh.mean():.2f}, deviazione {sh.std():.2f}. Con 111 prove e questa dispersione, lo Sharpe annuo che serve per "
  f"valere come «non fortuna» con N = 129 è circa **{o['soglia_sharpe_ufficiale']:.2f}** (soglia dello sconto, prima ancora della lunghezza della serie); "
  f"il massimo trovato è {sh.max():.2f}. La dispersione è larga soprattutto perché molti segnali perdono (volume insolito da −1,1 a −2,4, salto con continuazione fino a −1,7): "
  "per questo V è alta e lo sconto severo. Senza lo sconto resterebbero comunque fuori dall'esame tutte (anni negativi, t robusto sotto 3).")
a(f"Conto accanto, non ufficiale: con N = 111 la miglior probabilità con sconto è {d['p_sconto_111'].max():.3f}; con il metodo a famiglie "
  f"(14 gruppi per correlazione, V simmetrica su {len(o['v_gruppi'])} gruppi) la miglior probabilità è {d['p_famiglie'].max():.3f}. "
  f"Candidate sul periodo comune 2018-2024 (solo informativo): {int(d['candidata_2018'].sum())}.\n")
a("### Le prime 10 per Sharpe netto")
a(INT)
for vn, m in d.head(10).iterrows():
    a(riga(vn, m))
a("")
a("### Candidate")
a("Nessuna." if not len(cand) else "\n".join(f"* {v}" for v in cand.index))
a("")
a("## Variante migliore e sua sensibilità alle varianti vicine")
b = d.iloc[0]
a(f"Migliore: **{d.index[0]}**, Sharpe {b['sharpe']:.2f}, rendimento annuo composto {b['annuo_composto'] * 100:.1f}%, discesa più grande {b['discesa_max'] * 100:.0f}%, "
  f"t robusto {b['t_robusto']:.2f}, anni non positivi {b['anni_non_positivi']}, beta {b['beta']:+.2f}, costo {b['costo_bp_giorno']:.2f} punti base al giorno, "
  f"Sharpe senza costi {b['sharpe_senza_costi']:.2f}. Le vicine: la tendenza 252-21 è positiva in tutte e tre le tenute ({d.loc['2 tendenza K252 S21 | H1', 'sharpe']:.2f}, {d.loc['2 tendenza K252 S21 | H5', 'sharpe']:.2f}, "
  f"{d.loc['2 tendenza K252 S21 | H21', 'sharpe']:.2f} con tenuta 1, 5, 21); la 126-21 è debole ({d.loc['2 tendenza K126 S21 | H1', 'sharpe']:.2f}, "
  f"{d.loc['2 tendenza K126 S21 | H5', 'sharpe']:.2f}, {d.loc['2 tendenza K126 S21 | H21', 'sharpe']:.2f}); le finestre corte 63 e 21 sono negative "
  f"({d.loc['2 tendenza K63 S0 | H21', 'sharpe']:.2f} e {d.loc['2 tendenza K21 S0 | H21', 'sharpe']:.2f} con tenuta 21). Il risultato tiene solo sulla tendenza lunga che salta l'ultimo mese, "
  "ma con Sharpe 0,3-0,4 (lo SPY tenuto ne ha circa 0,84) e tre o quattro anni su nove non positivi.\n")
a("## Anomalie e possibili errori di motore o dati")
a("* **Il numero dei segnali.** 37 segnali scritti, non 43 (111 varianti, non 129): vedi sopra e VERIFICA.md punto 1.")
a("* **Rendimenti assurdi nei dati** (241 giorni-titolo con rendimento sopra +100%, fino a +52.600%, probabilmente simboli riusati dopo un fallimento o "
  "nomi con pochi scambi; per esempio GPOR 18/05/2021, AQB 2017, ERNA 2016, LINE 2024). Non corretti. Sensibilità: azzerando i salti sopra 100% lo Sharpe cambia al "
  f"massimo di 0,03 (media 0,01), quindi nessun risultato dipende da loro.")
a("* **Compensazione dei titoli.** Con tenute lunghe lo stesso titolo lungo in una parte e corto in un'altra si compensa (e non si pagano i costi): "
  "il lordo medio tenuto scende a circa 0,83 con tenuta 21 e 0,92 con tenuta 5 (1,0 con tenuta 1). È la lettura di «sul valore cambiato»; non cambia lo "
  "Sharpe, ma rende più piccolo il rendimento in valore.")
a(f"* Costi: il costo medio va da {d['costo_bp_giorno'].min():.2f} a {d['costo_bp_giorno'].max():.2f} punti base al giorno (mediana "
  f"{d['costo_bp_giorno'].median():.2f}); {int((d['sharpe_senza_costi'] > 0).sum())} varianti su {len(d)} sono positive senza costi, {int((sh > 0).sum())} dopo i costi.")
a("* Entrata alla chiusura di t con segnale di t (limite scritto nelle regole): per i segnali di un solo giorno (rimbalzo K1, salto della notte, volume "
  "insolito) la perdita netta potrebbe essere in parte un artefatto dell'ipotesi, ma peggiorerebbe, non migliorerebbe.")
a("* Il motore e i dati: niente errori trovati; il motore è nuovo (test piccoli passati, ma nessun confronto con un secondo motore indipendente). "
  "`pann.ammessi` è 0 nel primo mese (l'universo parte da febbraio 2016).\n")
a("## Varianti non previste che proporrei (non eseguite)")
a("* I 6 segnali che mancano per arrivare a 43: vanno scritti.")
a("* Stagione con il mese e il giorno della settimana **del giorno che si guadagna** (t+1), non di t.")
a("* La tendenza lunga 252-21 (l'unica famiglia debole ma positiva) ripulita dal beta o dal settore, e su un universo di 1000 titoli.")
a("* Entrata all'apertura del giorno dopo, con il segnale della chiusura di t (più realistica).")
a("* Quota più stretta (5%) o più larga (20%) per i segnali di tendenza; ribilanciamento con peso uguale al capitale.\n")
a("## Domande aperte")
a("1. Quali sono i 6 segnali mancanti (43 contro 37)? Vanno scritti prima di rifare il conto con 129 varianti.")
a("2. N = 129 con V di 111 Sharpe è la lettura che ho scelto (più severa); con N = 111 o con le famiglie nessuna cambia l'esito (nessuna candidata in nessuno dei due conti).")
a("3. La stagione si riferisce al giorno t (lettura alla lettera) o al giorno guadagnato?")
a("4. Va bene che i titoli opposti in cohorti diverse si compensino (lordo sotto 100% con tenuta lunga)?\n")
a("## Le letture delle regole che ho dovuto scegliere")
a("Elencate in `VERIFICA.md` (24 punti): numero dei segnali, finestra inclusiva della tendenza, denominatore e segno del volume insolito, stagione riferita al giorno t, "
  "k = 10% arrotondato per difetto con parità a seme fisso, ammessi, compensazione dei costi, classe dei costi dal mese prima, prestito sui giorni di calendario, ultima chiusura "
  "per le uscite, periodo di ogni variante (dal primo segnale più H giorni), N = 129 e V di tutte, beta della variante sullo SPY, candidata.")
(QUI / "RISULTATI.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print(len(L), "righe scritte")
