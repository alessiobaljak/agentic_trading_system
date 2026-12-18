# Il confronto per il conto vero di gennaio (18 dicembre 2026)

Scritto dalla sessione principale **prima del calcolo**. Il proprietario, 18 dicembre 2026: «Prepara il confronto per il conto vero»,
dopo i numeri della prova 258 sul 2025-2026 (G1 ×4,47 e G11 ×4,35 contro F5 ×3,46 al 300%) e della prova 239 (F5 e G11 metà e metà).
Oggi il conto vero (spento) è impostato su F5 al 300% (decisione del 3 dicembre); il demo su G1.

## Chi si confronta (fisso)
1. F5 da sola; 2. G1 da sola; 3. G11 da sola; 4. G1 neutra da sola;
5. **F5 e G11 metà e metà** (prova 239);
6. **le quattro insieme**, un quarto a testa (prove 168 e 228).
Nessun'altra miscela: più miscele provate, più è facile trovarne una fortunata.

## Come si calcola (fisso)
* Tutte al **300%** (pesi ×1,5, come oggi), nel motore orario delle prove 257 e 258 (stesse spese, stesso scarto di prezzo, funding con il
  pro rata dei motori, ripartenza giusta dopo lo stop), con **lo stop del conto vero**: −35% dal massimo, fuori fino al primo lunedì almeno 3
  giorni dopo.
* Le miscele sono **un conto solo** diviso in parti (una per strategia), riportate alle quote fisse ogni lunedì alle 00:00, con le spese
  dello spostamento (somma dei |cambio| delle quote × 0,07%, ordine limite più scarto); lo stop guarda il valore **del conto intero** alle
  chiusure orarie e, se scatta, chiude tutte le parti.
* Due periodi e il totale: **sviluppo** dal 4 gennaio 2021 al 29 dicembre 2024; **periodo chiuso** dal 30 dicembre 2024 al 6 dicembre 2026
  (già aperto per la prova 258 con lo stesso motore: qui non si giudica un'idea nuova, si misurano le strategie in corso sugli stessi giorni);
  **tutto** dal 4 gennaio 2021 al 6 dicembre 2026.
* Per ognuna e per ogni periodo: guadagno composto e l'anno, Sharpe dei giorni, discesa più grande (alle chiusure orarie e a fine giorno),
  quante volte scatta lo stop del conto vero, ogni anno solare, il mese peggiore; e su 1.000 USDT di partenza il saldo alla fine.
* **Il conto piccolo**: con 1.000 USDT (500 o 250 per parte nelle miscele), quante posizioni del giorno sono sotto il minimo di Binance
  (5 USDT di valore) e quanta parte del peso voluto si perde per questo (in media e nel caso peggiore).

## Chi decide
I numeri vanno al **portfolio-allocator**, che applica `allocazione/REGOLE.md` e propone; poi al proprietario. Nessun cambio al conto
vero senza la sua richiesta esplicita, il codice per la strategia scelta (se diversa da F5), live-path-reviewer e il suo ok per il riavvio.

## Cosa si consegna
`allocazione/confronto_gennaio.py`, `allocazione/CONFRONTO_GENNAIO_RISULTATI.md` e le serie dei giorni in `allocazione/confronto_gennaio/`
(nomi `miscela_*.csv.gz` e `strategia_*.csv.gz`: sono strategie già nel conto delle prove, non varianti nuove).
