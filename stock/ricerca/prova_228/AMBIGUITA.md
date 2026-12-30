# Prova 228: ambiguità chiuse prima di ogni rendimento
Scritte il 2026-12-30 11:35 UTC, prima di scaricare i prezzi e di calcolare qualunque rendimento. Regole: REGOLE.md (salvate in git; verificato con lo stato dei file, senza leggere la storia).

1. **Settimana**: settimana ISO. Segnale alla chiusura dell'ultima seduta; ordine all'apertura della prima seduta della settimana dopo. La prima posizione (4 gennaio 2016) viene dal segnale del 31 dicembre 2015.
2. **Rendimento delle 20 sedute**: chiusura rettificata (con dividendi) di oggi diviso quella di 20 sedute prima, meno 1. Differenza XLU meno VTI > 0: difesa; <= 0: attacco.
3. **Prezzo di esecuzione**: apertura di Yahoo rettificata (Open x AdjClose / Close); valore del conto alla chiusura rettificata.
4. **V2, metà SPY e metà SSO**: metà e metà al momento del cambio; poi le quote si muovono da sole (nessun riequilibrio: «si cambia solo se cambia il segnale»).
5. **SPY di confronto**: comprato alla stessa apertura del 4 gennaio 2016 e tenuto fino alla chiusura del 31 dicembre 2024, senza spese (prudente per la strategia). Prezzi da stock/ricerca/dati/SPY.csv (README). Lo stesso file per lo SPY comprato dalla V2. Nessuna vendita finale, né per la strategia né per lo SPY.
6. **«Rende più dello SPY con discesa non peggiore»**: rendimento annuo composto più alto e discesa più grande (sulle chiusure, con il valore iniziale) non più profonda.
7. **Due probabilità** (come nel codice delle prove): (a) esame(V1, confronto=SPY, contanti=, sharpe_versioni=[V1,V2 oltre i contanti], n_versioni=2), «probabilità di battere lo SPY»; (b) esame(V1 meno SPY, sharpe_versioni=[V1-SPY, V2-SPY], n_versioni=2), probabilità con lo sconto. I contanti nella differenza si elidono.
8. **Segnale rimescolato**: la serie dei segnali settimanali del 2016-2024 ruotata a cerchio di k settimane, con 26 <= k <= N-26; 100 valori di k diversi estratti con seme 228. «Il criterio» è la condizione 1 (criterio del proprietario), la lettura che rende più difficile stare entro 5.
9. **Spese** (nel file prova.py, funzione simula):
   - commissione Alpaca su ETF: 0;
   - scarto e slittamento: 0,02% per lato, come dicono le regole, anche per SSO e VTI (il README dà 0,05% ai titoli fuori dai più scambiati: vale il testo delle regole);
   - tassa SEC: 20,60 $ per milione sulle vendite, per tutto il periodo;
   - tassa FINRA: 0,000166 $ per azione venduta, al massimo 8,30 $ per ordine;
   - asta d'apertura: 0,0043 $ per azione per lato (README, «chi usa le aste»), perché il prezzo di Yahoo è quello d'apertura; si conta in aggiunta allo 0,02% (prudente). Il numero di azioni usa il prezzo di Yahoo, rettificato per i frazionamenti;
   - dividendi: nella chiusura rettificata (incassati, reinvestiti allo stacco);
   - debito, corti, prestito, margini: non si applicano (la leva di SSO è dentro il fondo, il suo costo è nel prezzo);
   - interessi sui contanti: conto tutto investito; i contanti (FRED DTB3, contanti.py, file già presente) servono solo a togliere l'interesse nell'esame;
   - frazioni di azione ammesse (solo acquisti).
10. **Dati**: XLU, VTI, SSO scaricati da Yahoo in stock/ricerca/dati/p228/, dal 2014-11-01 al 2024-12-31. SPY dal file comune già presente.
11. **Registro**: stock/ricerca/prova_228/varianti.csv (area azioni), non research/trials/.

## Controllo dei dati (2026-12-30 11:36 UTC, sempre prima di ogni rendimento)
12. Il primo controllo (dati.py) segnava SSO: 27 dividendi nel 2016-2024 contro una soglia di 30-40 scelta da chi esegue (non dalle regole). L'elenco dei dividendi di Yahoo ha gli stessi 27 (ProShares non paga tutti i trimestri) e coincide con la rettifica (scarto massimo 0,0016%). Confronto con una seconda fonte (seconda_fonte.py, Alpaca, 2264 sedute, nessuna mancante): differenza di rendimento annuo SSO -0,03 punti, VTI 0,00, XLU +0,09, SPY +0,12 (ad Alpaca mancano tre dividendi dello SPY, noto dal README). Giudizio: la soglia era sbagliata, i dati passano; si prosegue.
13. I prezzi di Yahoo sono rettificati per tutti i frazionamenti fino a oggi: un frazionamento successivo al 2024 cambia solo la scala dei prezzi (e quindi il numero di azioni nelle tasse per azione), non i rendimenti.
