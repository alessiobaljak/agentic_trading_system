# Prova 159 (il giorno in cui il dividendo viene pagato): NON MISURABILE, il passo 0 non è passato
**Nessun rendimento è stato calcolato.** La strategia non è né promossa né bocciata: il controllo delle date non raggiunge la soglia scritta prima.
Limiti: periodo 1/4/2020-31/12/2024, un solo anno di ribasso; universo e dividendi da Alpaca, con società uscite mancanti e simboli riusati.
## Passo 0 (250 eventi, il massimo previsto; seme 159)
| | trovati (soglia 100) | data coincidente (soglia 95%) |
|---|---|---|
| dopo la rilettura a mano (vale questa) | **77** | 75 su 77 (97,4%); per anno da 92,9% a 100% |
| solo programma | 86 | 76 su 86 (88,4%) |
La soglia non si raggiunge in nessuno dei due conti. Dove il documento c'è, la data di Alpaca è quasi sempre giusta: manca il documento.
Verifica della ricerca: per 24 non trovati a caso ho letto tutti i documenti di tutti i loro 8-K (120 moduli, 311 file): nessuna data in più.
Molte società non depositano alla SEC l'annuncio del dividendo (basta il comunicato stampa). Le 2 date sbagliate vere: FANG 2023 (27/11 invece di 24/11)
e LMT 24/3/2021 (dividendo di Aerojet segnato come di Lockheed).
## Eventi (solo conteggio): minimo rispettato
V1 1.104 (2020: 168; 2021: 209; 2022: 239; 2023: 247; 2024: 241); V2 2.629. Versioni V1-V5 e controlli C1-C4: non eseguiti.
## Errori nei dati (non corretti)
Simbolo riusato: dividendi di una società e prezzi di un'altra per B (Barnes/Barrick, 11 eventi V1), COR (CoreSite/Cencora, 2) e AMTD (2, solo V2).
AMC ha un rendimento da dividendo del 185% nella lista. In questa sessione Alpaca risponde 401 (le chiavi non vengono aggiunte): usati solo i file già scaricati.
## Modifiche in corsa
Il lettore delle date è stato corretto tre volte (plurali, obbligazioni e privilegiate, «cash dividend»), senza rendimenti e con tutti i casi rifatti.
Dieci esiti corretti a mano: `risultati/correzioni_a_mano.csv`. Letture: `AMBIGUITA.md`; prove: `VERIFICA.md`.
