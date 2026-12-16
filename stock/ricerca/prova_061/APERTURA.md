# Prova 61: apertura del periodo chiuso (scritta prima di aprirlo, 16 dicembre 2026)

Decisione del proprietario (16 dicembre 2026): «sì, apri il periodo chiuso per 60 e 61». La prova non ha passato l'esame (probabilità di
battere lo SPY sotto 0,80); il periodo chiuso si apre per sua scelta, come per la prova 40. Nessuna revisione: lo si scrive.

## Cosa si apre
* **Solo due varianti, scelte prima di aprire**: **61-V1** (252 giorni) e **61-V2** (126 giorni): le due del paper. Le varianti 3, 4 e 5 non si calcolano sul periodo chiuso.
* **Stesso codice** di `prova.py` (nessuna modifica a segnale, finestre, orari, bande, costi): 0,05% per lato sulla gamba, prestito DFF + 1,0% sul lungo della gamba, 0,3% sul corto, come in REGOLE.md e VERIFICA.md.
* **Periodo chiuso**: dal 2 gennaio 2025 all'ultima chiusura disponibile nei dati al giorno del calcolo (al massimo l'11 dicembre 2026,
  ultimo giorno del periodo chiuso; i giorni dal 16 dicembre li segue il paper in `stock/paper/`).
* **Al netto degli interessi** (decisione del proprietario del 15 dicembre): ogni Sharpe, per la strategia e per lo SPY, si calcola sul
  rendimento oltre i contanti (`stock/ricerca/contanti.py`, DTB3 del giorno prima), anche quello di riferimento del 2016-2024.

## Come si giudica (stock/VAULT.md, regola di base, più il confronto con lo SPY)
Una variante passa il periodo chiuso solo se tutte e quattro sono vere:
1. rendimento netto positivo sul periodo chiuso;
2. Sharpe oltre i contanti almeno la metà di quello del 2016-2024 calcolato allo stesso modo;
3. discesa massima non oltre 1,5 volte quella del 2016-2024;
4. batte lo SPY: Sharpe oltre i contanti più alto di quello dello SPY tenuto negli stessi giorni. Il rendimento totale contro lo SPY si
   scrive accanto, senza giudicare.

Si scrivono anche, senza giudicare: rendimento per anno (2025 e 2026 a oggi), aprile 2025, la discesa peggiore e quando.
Nessun ritocco dopo l'apertura: qualunque sia l'esito, le varianti restano come sono. Il periodo chiuso non si riapre per questa prova.
