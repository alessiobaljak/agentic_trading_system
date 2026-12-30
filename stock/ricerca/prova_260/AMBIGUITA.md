# Prova 260: ambiguità chiuse prima di ogni rendimento

Scritto il 30 dicembre 2026 alle 22:24 UTC, dopo il solo controllo dei dati (`controllo_dati.py`) e prima del segnale e di ogni rendimento.
Scelta sempre la lettura più ovvia. Non ho trovato nelle regole risultati di altre prove né del 2025-2026.

## Segnale
1. Tasso di un giorno: DTB3 del giorno di borsa prima / 100 / 252, la stessa convenzione di `contanti.py`.
2. DTB3 prima del 2006: scaricato da FRED (1992-2024) in `dati/p260/`; dal 2006 è identico a `dati/p61_fred_DTB3.csv` (0 differenze su 4754 giorni). Serve al segnale e,
   solo per l'informazione sul 1994-2015, agli interessi.
3. Dividendo: ricavato dal rapporto fra chiusura rettificata e chiusura di Yahoo (SPY non ha frazionamenti); 129 stacchi 1993-2024, quattro l'anno (cinque nel 2004).
4. Il primo N è a fine marzo 1994 (servono 252 notti). Al primo trimestre N è uguale alla soglia e non c'è posizione di prima: lo stato è «notti non alte».
5. «0,1 punti l'anno»: |N - soglia| x 252 < 0,001.
6. «Cambi di stato nel 2016-2024»: quelli eseguiti alla prima seduta di un trimestre dal 2016 al 2024 (compreso il confronto fra 2016 T1 e 2015 T4).

## Conto
7. Conto nuovo: 10.000 $ in contanti, comprato all'asta d'apertura del 4 gennaio 2016. Lo SPY di confronto parte dalla stessa asta (primo giorno: chiusura / apertura - 1),
   poi rendimento totale di Yahoo (chiusura rettificata), senza costi (a favore dello SPY). Accanto, solo informazione, il conto che prosegue dalla chiusura del 31/12/2015.
8. Quote intere (arrotondate per difetto): gli ordini in asta di Alpaca non ammettono frazioni [da verificare sul conto demo].
9. «Nessun ritocco dentro»: se lo stato non cambia non si ordina niente, neanche a inizio trimestre; la leva di partenza si muove col prezzo.
10. Dividendo accreditato in contanti il giorno di stacco (non alla data di pagamento), a chi aveva le quote la sera prima; non reinvestito.
11. Interessi sui contanti positivi: una volta per seduta, tasso di `contanti.py` (/252). Debito: 6,75% / 360 per i giorni di calendario della notte.
12. Margine 30% controllato alla chiusura di ogni giorno; accanto il minimo sul prezzo più basso della giornata.

## Esame
13. Gli Sharpe delle tre versioni passati a `esame` sono quelli oltre i contanti; per le differenze, quelli delle tre serie versione meno SPY.
14. Discesa massima: sulle chiusure, con il conto di partenza compreso fra i massimi.
15. Rimescolato: le regole dicono «scorrere o rimescolare»; faccio tutti e due (1.000 scorrimenti circolari estratti a caso e 1.000 rimescolate a blocchi di 4 trimestri,
    seme 260) e chiedo che il criterio passi al massimo in 50 giri su 1.000 in ciascuno. La sequenza è quella dei 123 stati eseguiti dal 1994 T2 al 2024 T4. Si usa la V1.
16. Anni in perdita composti: guadagno composto del conto nell'anno meno guadagno composto degli interessi nello stesso anno.
17. Giorni efficaci: accanto, t e probabilità con i giorni efficaci mai sopra i giorni veri.

## Dove sta ogni costo di `stock/README.md` (file `prova.py`)
| Costo | Nel calcolo |
|---|---|
| Commissione Alpaca 0 | nessun addebito |
| Tassa SEC 20,60 $ per milione venduto | su ogni vendita, stesso valore per tutti gli anni |
| Tassa FINRA 0,000166 $ per azione venduta, al massimo 8,30 $ per ordine | su ogni vendita |
| Registro degli scambi 0,000003 $ per azione | su ogni acquisto e vendita |
| Asta 0,0043 $ per azione per lato (misura 193) | su ogni acquisto e vendita |
| Scarto e slittamento | 0: si entra e si esce solo in asta |
| Debito 6,75% su 360 giorni | sui contanti negativi |
| Margine 30% sui fondi quotati | controllo ogni giorno, chiusura forzata |
| Dividendi | incassati in contanti |
| Scoperto, prestito, margine dei corti, debito con gamba corta | non si applicano (nessun corto) |
| Operazioni volontarie 100 $ | non si applicano (SPY) |

## Vincoli che non ho potuto o dovuto seguire
* Non ho controllato con git che le regole siano salvate né letto il commit: il compito vieta di leggere la storia di git.
* FRED: il primo scarico è caduto per un errore di protocollo; ripetuto con lo stesso comando in HTTP/1.1.
