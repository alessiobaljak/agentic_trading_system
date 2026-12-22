# Prova 142: la rotazione a leva «TQQQ for the long term» dei forum (con il rifugio nel VIX quando è salito troppo), regole scritte prima, 22 dicembre 2026

## Perché
Strategia pubblica di Composer e dei forum, molto seguita: TradingView «TQQQ For The Long Term (Virtual Portfolio)», fly_coolbot, tradingview.com/script/VDJRKuOu/; versione Composer: my.tradingview.com/script/CiW6StdS-TQQQ-for-the-Long-Term-Composer. Ragioni: leva solo in tendenza (Gayed e Bilello 2016), rimbalzo dopo gli eccessi di vendita (Nagel 2012), volatilità comprata dopo gli eccessi di acquisto (il pezzo col perché più debole). La 35 (RSI a 2 giorni) e le 108, 121, 123 (leva sopra la media) ne provano pezzi separati; l'insieme con fondi a leva, fondo sul VIX e fondi inversi mai. Rischio alto di regole cucite sul passato, dichiarato. Le versioni in giro hanno soglie diverse: quella sotto è fissata ora (ricostruita dalle descrizioni pubbliche, non dal codice originale) e non si cambia.

## Primo passo: controllo dei dati
Prezzi giornalieri aggiustati di SPY, QQQ, TQQQ, SPXL, TECL, SQQQ, UVXY, TLT: Alpaca 2016-2024 e Yahoo per il controllo (e per 2012-2015). Frazionamenti inversi di UVXY e SQQQ controllati uno per uno (nessun salto giornaliero falso). UVXY è passato da leva 2 a 1,5 nel febbraio 2018: annotarlo, non correggerlo.

## Regola base (RSI a 10 giorni alla Wilder sulle chiusure; medie semplici)
1. Se SPY è sopra la media a 200 giorni: se RSI(TQQQ) > 79 allora UVXY; altrimenti se RSI(SPXL) > 80 allora UVXY; altrimenti TQQQ.
2. Se SPY è sotto: se RSI(TQQQ) < 31 allora TECL; altrimenti se RSI(SPY) < 30 allora SPXL; altrimenti, se TQQQ è sotto la sua media a 20 giorni, fra SQQQ e TLT quello con l'RSI più alto; altrimenti TQQQ.
Un solo fondo, 100% del conto, nessun debito. Segnale alla chiusura, scambio all'apertura dopo.

## Varianti (6)
| V | Regola |
|---|---|
| V1 | base |
| V2 | base, segnale col prezzo delle 15:45 e scambio in chiusura (barre al minuto) |
| V3 | SPY 50% + base 50% (ribilanciamento mensile) |
| V4 | base senza UVXY (al suo posto contanti) |
| V5 | SPY 75% + base 25% |
| V6 | stessa struttura senza leva: TQQQ e SPXL diventano QQQ e SPY, TECL diventa XLK, SQQQ diventa PSQ, UVXY contanti |

Controllo: le stesse quote di giorni per fondo, a blocchi di 10 giorni spostati a caso (500 volte). Costi 0,05% per lato su tutti i fondi salvo SPY e QQQ (0,02%). Si scrivono a parte 2012-2015 (solo Yahoo), 2016-2021 (prima della diffusione) e 2022-2024 (dopo). Versione **fissata ora** per il periodo chiuso: **V3**.

## Periodo, esame, costi, consegne (come le prove 134-139)
* Sviluppo fino al 31/12/2024 (`stock/VAULT.md`; `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)`: t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016 o dal primo anno con dati.
* Accanto, sempre (fuori dall'esame): **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra lo SPY negli stessi giorni E discesa massima non peggiore. Si scrivono anche anni, beta, 2018, 2020, 2022, giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): 0,02% per lato su SPY, QQQ, IWM e le 100 più scambiate, 0,05% sulle altre; tassa SEC sulle vendite; debito oltre il 100% del conto 6,75% l'anno su 360 giorni, **non ridotto dal ricavato dei corti** (accanto, solo informazione, la versione compensata); corti: prestito 3%, dividendi pagati, niente fondi quotati nei corti sulle società, margine ogni giorno con chiusura forzata, conto mai sotto zero; somma di lunghi e corti mai oltre 2 volte il conto.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, `VERIFICA.md` (controllo dei dati), test sui conti. Ambiguità in `AMBIGUITA.md`, chiuse **prima** del calcolo.
