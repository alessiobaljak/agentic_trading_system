# Prova 136: rimbalzo di gennaio dei titoli venduti per le tasse, regole scritte prima, 22 dicembre 2026

## Perché
A fine anno chi ha perdite vende per scontarle dalle tasse, qualunque sia il prezzo; finita la pressione il prezzo risale (Poterba e Weisbenner 2001, Journal of Finance; Grinblatt e Moskowitz 2004, Journal of Financial Economics; Starks, Yong e Zheng 2006, «Tax-loss selling and the January effect: evidence from municipal bond closed-end funds», Journal of Finance: fondi chiusi in mano ai privati). Mai provata come prova a sé. Dichiarato: effetto noto da quarant'anni, pochi eventi (8): il t da 3 è quasi irraggiungibile, conta il criterio del proprietario.

## Primo passo: controllo dei dati
Azioni: Alpaca dal 2016, **con le società uscite** (contarle per anno; se mancano, fermarsi). Fondi chiusi di obbligazioni comunali: Yahoo, elenco fissato prima di guardare i prezzi; Yahoo tiene quasi solo i vivi (limite da scrivere). Prezzi non aggiustati per i filtri.

## Regole
Perdita dell'anno = rendimento dalla prima chiusura dell'anno alla chiusura del sesto ultimo giorno di borsa di dicembre. Acquisto alla chiusura del quinto ultimo giorno di dicembre. Azioni piccole: prezzo almeno 5 $, controvalore mediano a 63 giorni fra 1 e 20 milioni di $, le 30 peggiori, pesi uguali (costo 0,10% per lato, controllo 0,30%). Fondi chiusi: i 15 peggiori dell'elenco, pesi uguali (0,10% per lato).

## Varianti (6); la gamba è aperta solo nella finestra, fuori dalla finestra resta la base
| V | Regola |
|---|---|
| V1 | SPY 100% sempre, più azioni 50%; uscita al decimo giorno di gennaio |
| V2 | come V1, uscita al ventesimo giorno di gennaio |
| V3 | come V1, la gamba coperta vendendo IWM per lo stesso valore |
| V4 | solo la gamba azioni al 100%, contanti il resto dell'anno |
| V5 | SPY 100% più fondi chiusi 50% lunghi e MUB 50% corto |
| V6 | SPY 100% più V1 e V5 a metà ciascuna |

Controlli: 30 titoli a caso dello stesso universo (1.000 volte); stessa regola a giugno. Finestre: dicembre 2016 - gennaio 2024 (quella di dicembre 2024 esce nel 2025: esclusa). Versione **fissata ora** per il periodo chiuso: **V1** (finestra dicembre 2025).
Nota per la sessione principale: la finestra 2026 comincia il 24 dicembre 2026; si può scrivere in avanti il solo elenco dei titoli, senza ordini, se queste regole sono salvate prima.

## Periodo, esame, costi, consegne (uguali per le prove 134-139)
* Sviluppo fino al 31/12/2024 (`stock/VAULT.md`; `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)`: t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016 o dal primo anno con dati.
* Accanto, sempre (fuori dall'esame): **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra lo SPY negli stessi giorni E discesa massima non peggiore. Si scrivono anche anni, beta, 2018, 2020, 2022, giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): 0,02% per lato su SPY, QQQ, IWM e le 100 più scambiate, 0,05% sulle altre; tassa SEC sulle vendite; debito oltre il 100% del conto 6,75% l'anno su 360 giorni, **non ridotto dal ricavato dei corti** (accanto, solo informazione, la versione compensata); corti: prestito 3%, dividendi pagati, niente fondi quotati nei corti sulle società, margine ogni giorno con chiusura forzata, conto mai sotto zero; somma di lunghi e corti mai oltre 2 volte il conto.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, `VERIFICA.md` (controllo dei dati), test sui conti. Ambiguità in `AMBIGUITA.md`, chiuse **prima** del calcolo.
