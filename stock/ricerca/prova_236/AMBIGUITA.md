# Prova 236: letture scelte e controlli, scritte PRIMA di ogni rendimento

Ora di scrittura (UTC): 2026-12-30 16:41:08

## Letture scelte (la più ovvia)
1. Dati: barre giornaliere Yahoo di QQQ `dati/yahoo_QQQ.csv` (quelle usate dal codice della 35, non `QQQ.csv` che le regole della 35 nominano: chiusure identiche 2016-2024); SPY con dividendi da `dati/SPY.csv` (README). Posizione della chiusura sulla barra non corretta per dividendi (è un rapporto).
2. Calendario delle operazioni: la passeggiata continua della 35 (`simula_ibs`, dal 2000): segnale alla chiusura di t, acquisto all'apertura di t+1, vendita alla chiusura di t+2; un segnale nel giorno di uscita è ammesso. Il conto da 10.000 $ del 2016-2024 parte il 4 gennaio 2016 e prende le operazioni con entrata da quel giorno. Un'operazione ancora aperta al 31/12/2024 si chiude all'ultima chiusura.
3. Quota 200% (o 150%) del valore del conto al momento dell'acquisto, quote frazionarie fisse fino alla vendita: nessun ribilanciamento il secondo giorno.
4. Dividendi: chi ha le quote alla chiusura della vigilia incassa il dividendo il giorno di stacco (ricavato dal fattore di correzione di Yahoo), in contanti.
5. Debito: a ogni chiusura con posizione aperta, contanti negativi x 6,75% x notti di calendario fino alla seduta dopo / 360.
6. Margine: valore del conto / valore delle quote almeno 30% a ogni chiusura; sotto, vendita alla chiusura. Il minimo della seduta si guarda solo come informazione.
7. «Rende di più con discesa non peggiore»: guadagno composto annuo del conto contro SPY con dividendi, stessi giorni; discesa sulle chiusure.
8. «Le due probabilità»: (a) `esame(x, SPY, contanti=, sharpe_versioni=[A, B], n_versioni=2)` -> probabilità di battere lo SPY; (b) `esame(x - SPY, sharpe_versioni=[A-SPY, B-SPY], n_versioni=2)` -> probabilità con lo sconto. Tutte e due almeno 0,80.
9. Contanti: DTB3 di `contanti.py`. Nella serie principale i soldi fermi non rendono niente; l'esame toglie il DTB3 lo stesso, come scritto. «Accanto, con gli interessi»: DTB3 aggiunto nei giorni senza posizione.
10. Segnale rimescolato: A, 100 giri, stesso numero di operazioni del 2016-2024, ognuna di 2 sedute, giorni di entrata a caso senza sovrapposizioni (anche una dietro l'altra, come la regola), seme 236.
11. «Episodio» = una singola operazione; i 5 tolti sono quelli col rendimento del conto più alto (messi a zero).
12. 2000-2015: stesso motore e stessi costi di oggi (compreso il 6,75% fisso); solo informazione. Contanti prima del 2006: DTB3 scaricato da FRED in `dati/p236/`.
13. Entrata 5 minuti dopo: apertura Yahoo x (prezzo 09:35 / prezzo 09:30) dalle barre al minuto di Alpaca già salvate (solo file fino al 2024); il 9 e 16 marzo 2020 (sospensione all'apertura) si prende la prima barra dalle 09:35, divisa per la prima barra dalle 09:30.
14. «Scarto doppio, 0,05% per lato»: due letture separate, 0,04% e 0,05%.
15. Parità: 35 a quota 100% con `simula_ibs` contro `prova_035/risultati/serie_nette.csv.gz` (limite 0,00001 al giorno). In più il motore del conto a quota 100% sui prezzi corretti e senza tasse, contro la stessa serie (controllo del motore).
16. «Anno in perdita» per l'esame: media degli scarti giornalieri sugli interessi (`esame.py`). Accanto il guadagno composto dell'anno, sopra zero e sopra gli interessi composti.
17. `giudizio.py` si applica anche a B, ma le condizioni della lettura valgono per A.

## Dove sta ogni costo del README (in `prova.py`)
| Voce | Dove |
|---|---|
| Commissione Alpaca 0 | niente da aggiungere |
| Tassa SEC 20,60 $ per milione venduto | `conto()`, alla vendita |
| Tassa FINRA 0,000166 $ per azione, al massimo 8,30 $ | `conto()`, alla vendita |
| Scarto 0,02% per lato su QQQ | `conto()`, acquisto e vendita; accanto 0,04% e 0,05% |
| Scarto fuori seduta, aste, 0,0043 $ per azione delle aste | non si applica: ordini frazionari, in seduta, non in asta (il peso dei 0,0043 $ si scrive come informazione) |
| Prestito dei titoli, dividendi pagati dai corti, margine dei corti, debito con gamba corta | non si applica: solo comprato |
| Dividendi | `conto()`, giorno di stacco |
| Debito 6,75% su 360 giorni oltre il 100% | `conto()`, per notte di calendario |
| Margine minimo 30% sui fondi quotati | `conto()`, ogni chiusura |

## Controlli dei dati (prima dei rendimenti)
QQQ e SPY 2000-2024: 6.289 sedute, stessi giorni, nessun prezzo mancante o negativo, nessuna barra incoerente, nessun volume zero, nessun doppione. Dividendi 2016-2024: 36 per QQQ e 36 per SPY, nessuno negativo. Alpaca contro Yahoo (apertura-chiusura di QQQ, 2016-2024, 2.264 sedute): scarto mediano 0,002%, massimo 0,20%. Barre al minuto: 2.262 sedute su 2.264 con 09:30 e 09:35 (mancano 9 e 16 marzo 2020, punto 13). Passati.
