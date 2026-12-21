# Prova 124 — risultati 2016-2024 (periodo chiuso NON aperto: nessuna variante passa il criterio; non committato)
**Cosa può sbagliare**: (1) con barre da 5 minuti e la regola «stop e entrata nella stessa barra = perdita», l'80% dei riempimenti (campione 12 giorni) tocca lo stop nella barra d'entrata: il 97% delle operazioni V1 finisce allo stop; è l'effetto della regola, non provato con barre al minuto; (2) lo scarto è la mediana dei titoli, non quello dell'ordine stop vero (slittamento oltre il livello non misurato); (3) dati aggiustati (ATR e prezzi), filtri su prezzi grezzi; (4) prestito dei corti non pagato; (5) conto fisso 40.000 $, nessun composto fra operazioni.
**Scarto misurato (M1, mediana, per lato, barre al minuto 2016-2024; scritto in `risultati/costi_minuto.csv` PRIMA dei rendimenti)**: entrata 9:35 = 0,113% (altre) / 0,118% (100 più scambiati); uscita 15:55 = 0,049% / 0,051%. Due barre (M2, solo informazione): 0,164% / 0,166% e 0,067%.
| Variante | Sharpe oltre contanti | t robusto | anni negativi | annuo conto | discesa (SPY 15,1% / −34%) | op./anno | rendimento medio per op. / costo | esame | criterio |
|---|---|---|---|---|---|---|---|---|---|
| V1 originale | −40,8 | −88 | 9 su 9 | −90,6% | −100% | 3931 | −36 bp / 23 bp | no | no |
| V2 solo lungo | −27,9 | −66 | 9 su 9 | −71,4% | −100% | 2052 | −35 / 23 | no | no |
| V3 50 titoli | −52,6 | −93 | 9 su 9 | −90,4% | −100% | 9798 | −35 / 23 | no | no |
| V4 barra 15 min | −45,2 | −96 | 9 su 9 | −89,9% | −100% | 3635 | −37 / 23 | no | no |
| V5 leva 2 | −32,8 | −55 | 9 su 9 | −79,5% | −100% | 2938 | −38 / 24 | no | no |
| V6 a mercato 9:35 | −13,9 | −36 | 9 su 9 | −79,0% | −100% | 4637 | −17 / 23 | no | no |
| (a) direzione contraria | −46,0 | −105 | 9 su 9 | −82,3% | −100% | 2625 | −41 / 23 | no | no |
| (d) costo doppio | −67,8 | −104 | 9 su 9 | −97,0% | −100% | 3931 | −53 / 47 | no | no |
Quota allo stop: V1 97%, V6 92%. Correlazione con lo SPY: da −0,06 a +0,06. Controlli a caso (200 estrazioni, seme 124): (b) volume sotto 1,0: annuo mediano −90,4%, 95° percentile −90,2%; (c) universo: −90,8% / −90,6%; V1 (−90,6%, Sharpe −40,8) NON batte il 95° percentile in nessuno dei due: scelta del volume anomalo senza effetto misurabile.
Esito: **non promettente** (perde in ogni anno anche prima dei costi: V1 −13 bp lordi per operazione). Versione per il periodo chiuso: nessuna → non aperto. Misure in `risultati/risultati.json`, serie `risultati/serie_*.csv`, varianti `varianti.csv` (10 righe: 8 + 2 controlli a caso), `AMBIGUITA.md`, `VERIFICA.md`.
