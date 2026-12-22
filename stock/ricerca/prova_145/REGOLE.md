# Prova 145: seguire il giorno nell'ultima mezz'ora quando gli operatori di opzioni sono «corti di gamma», regole scritte prima, 22 dicembre 2026

## Perché
Chi ha venduto opzioni deve coprirsi comprando quando il prezzo sale e vendendo quando scende: nell'ultima mezz'ora il movimento del giorno continua (Baltussen, Da, Lammers e Martens 2021, Journal of Financial Economics 142, «Hedging Demand and Market Intraday Momentum»; bozza in rete dal 2020, campione fino al 2020). Chi paga: chi è costretto a coprirsi. I giorni con gamma negativa sono quelli dei ribassi, quindi la regola dovrebbe guadagnare quando la borsa scende. Nuova rispetto alla 8 (prima mezz'ora, ogni giorno), alla 68 (solo giorni di grandi movimenti) e alla 116 (GEX per la quota tenuta di notte). Video visti solo nei titoli (youtube.com/watch?v=LCQjLbjvVpw, «Using GEX to Determine Direction for Day Trading»): nessuna regola ripresa.

## Dati e primo passo
* GEX giornaliera di SqueezeMetrics dal 2/5/2011 (`prova_116/dati/DIX_raw.csv`, scaricata il 20 dicembre). Si usa **solo il valore del giorno prima** (t−1). Limite (trappola 44): il fornitore può riscrivere la storia; se il revisore non lo accetta, la prova vale solo in avanti.
* SPY al minuto di Alpaca 2016-2024 (scaricare i giorni che mancano). Controllo: giorni di mezza seduta con la loro chiusura; meno di 20 giorni mancanti, se no fermarsi.

## Regole
* ROD(t) = prezzo delle 15:30 / chiusura di t−1 − 1 (chiusura rettificata). Alle 15:30 si cambia la quota in SPY secondo il segno di ROD; alla chiusura (ordine d'asta, inviato alle 15:45) si torna al 100%. Nelle mezze sedute: 30 minuti prima della chiusura.
* «Gamma bassa» = GEX(t−1) sotto il suo 20° percentile degli ultimi 252 giorni (fino a t−1).
* Costo: 0,02% per lato sulla quota scambiata alle 15:30, 0 in asta. Nessun interesse (in giornata).

## Varianti (6)
| V | Regola |
|---|---|
| V1 | SPY 100% sempre; nei giorni di gamma bassa quota 200% se ROD > 0, 0% se ROD < 0 |
| V2 | come V1 con «gamma bassa» = GEX(t−1) < 0 |
| V3 | come V1 con il 40° percentile |
| V4 | V1 più il contrario nei giorni di gamma alta (GEX sopra l'80° percentile: 0% se ROD > 0, 200% se ROD < 0) |
| V5 | solo la scommessa, in contanti il resto: +100% o −100% di SPY nell'ultima mezz'ora nei giorni di gamma bassa |
| V6 | controllo: V1 in tutti i giorni, senza guardare la GEX |

Versione **fissata ora** per il periodo chiuso: **V1**. Accanto: 2021-2024 (dopo la pubblicazione) da solo; punti base lordi e netti per giorno; 1.000 estrazioni di giorni a caso in numero uguale.

## Periodo, esame, costi, consegne (come le prove 134-143)
* Sviluppo fino al 31/12/2024 (`stock/VAULT.md`; `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)`: t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016 o dal primo anno con dati.
* Accanto, sempre (fuori dall'esame): **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra lo SPY negli stessi giorni E discesa massima non peggiore. Si scrivono anche anni, beta, 2018, 2020, 2022, giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): 0,02% per lato su SPY, QQQ, IWM e le 100 più scambiate, 0,05% sulle altre, salvo dove le regole sopra dicono di più; tassa SEC sulle vendite; debito oltre il 100% del conto 6,75% l'anno su 360 giorni, non ridotto dal ricavato dei corti; corti: prestito 3%, dividendi pagati, margine ogni giorno con chiusura forzata, conto mai sotto zero; somma di lunghi e corti mai oltre 2 volte il conto.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, `VERIFICA.md` (controllo dei dati), test sui conti. Ambiguità in `AMBIGUITA.md`, chiuse **prima** del calcolo.
