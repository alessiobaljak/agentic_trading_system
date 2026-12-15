# Paper a tavolino delle prove 60 e 61

Decisione del proprietario del 15 dicembre 2026: «60 e 61 paper». Qui si seguono in avanti, giorno per giorno, le due prove **solo con calcoli
e file**: nessun ordine, nessun conto, niente di `stock/servizio/`.

## Cosa segue
Sei linee, ognuna parte da 100:

| Linea | Cosa | Base del rendimento |
|---|---|---|
| 60-V1 | prova 60, variante 1: volatilità su 21 giorni, obiettivo 15%, quota fra 0,25 e 1,5 | apertura-apertura |
| 60-V5 | prova 60, variante 5: 21 giorni, obiettivo 20%, quota fino a 2 | apertura-apertura |
| 61-V1 | prova 61, variante 1: SPY al 100% più la gamba di tendenza a 252 giorni su TLT, GLD, DBC, UUP (lunga e corta, r = 4%) | chiusura-chiusura |
| 61-V2 | prova 61, variante 2: come la 1 con 126 giorni | chiusura-chiusura |
| SPY | lo SPY tenuto, comprato all'apertura del 16/12 (confronto delle 61) | chiusura-chiusura |
| SPY-apertura | lo SPY tenuto, da apertura ad apertura (confronto delle 60) | apertura-apertura |

## Da quando e con quali regole
* Le quote di partenza si decidono alla **chiusura del 15/12/2026** e gli ordini vanno all'**apertura del 16/12/2026**, il primo giorno di
  borsa dopo la decisione. La prima quota si prende sempre (come la prima quota delle due prove).
* Poi le regole di `stock/ricerca/prova_060/REGOLE.md` e `prova_061/REGOLE.md`, con le letture delle loro `VERIFICA.md`:
  * **60**: si decide alla chiusura dell'ultimo giorno di borsa di ogni settimana, l'ordine va all'apertura del giorno dopo, banda 0,10.
    Costi: 0,01% per lato più la tassa SEC sulle vendite; la parte sopra 1 paga DFF + 1% l'anno, la parte sotto 1 rende DTB3; i tassi sono
    quelli del giorno di borsa prima, per ogni giorno di calendario. Il costo di scambio si conta nel giorno in cui la quota nuova comincia a
    rendere (la prima riga delle 60 è il 17/12).
  * **61**: si decide alla chiusura dell'ultimo giorno di borsa del mese, l'ordine va all'apertura del giorno dopo; una classe cambia solo se
    cambia il segno o di almeno 0,10; somma dei valori assoluti mai sopra 1,5. Costi: 0,05% per lato; il lungo paga DFF + 1%, il corto 0,3%
    l'anno (nessun interesse sul ricavato); lo SPY non si scambia.
* Le funzioni del segnale si **importano da `prova.py` senza modificarle** (`sigma`, `decisioni`, `quote` della 60; `fine_mese`,
  `bersagli`, `ordini`, `limita` della 61). In `aggiorna.py` c'è solo la contabilità giornaliera, scritta come `conto` della 60 e
  `simula` della 61 ma che comincia dal giorno di partenza. `test_paper_parita.py` controlla che, sui dati del 2016-2024, dia le stesse quote
  e gli stessi rendimenti netti di `prova.py` (tutte le 2.258 righe della 60 e le 4.238 della 61, uguali entro 1e-12).
* Letture mie (dichiarate): la decisione di partenza del 15/12 è un martedì, non una fine settimana o mese: è la decisione del proprietario;
  dopo, il calendario è quello delle prove. Le 61 partono da zero alla decisione del 15/12 (come la prova parte da zero) e il primo giorno
  lo SPY si compra all'apertura. Un giorno si conta solo quando è chiuso (dalle 16:15 di New York), quando tutti e cinque i fondi lo hanno e
  quando FRED ha pubblicato i tassi del giorno prima: così una riga scritta non cambia più.

## Il periodo chiuso (`stock/VAULT.md`)
Dal 1° gennaio 2025 i dati sono chiusi per il giudizio delle prove. Il paper legge i prezzi dal giugno 2025 **solo** per riempire le finestre
dei segnali (fino a 252 + 63 giorni) e calcolare le quote dalla decisione del 15/12/2026 in avanti. È **vietato** calcolare, stampare o salvare
un rendimento di strategia per una data prima del 16/12/2026:
* `_guardia` in `aggiorna.py`: il motore rifiuta una partenza prima del 16/12/2026 se i dati passano il 31/12/2024 (le partenze vecchie sono
  ammesse solo sui dati di sviluppo, per il test di parità);
* `controlla_righe`: prima di scrivere, errore se una riga ha una data prima del 16/12/2026;
* i prezzi scaricati non si salvano su disco;
* `test_paper_avanti.py` lo controlla.

## Come si lancia
```
python3 -m stock.paper.aggiorna                 # dalla cartella del repository, ogni giorno dopo la chiusura di New York
python3 -m pytest stock/paper -q                # i test
```
Rilanciabile quante volte si vuole: aggiunge in coda a `paper_60_61.csv` solo le righe dei giorni nuovi (`data, linea, tipo, quota, lordo,
costi, rendimento_netto, valore`; `tipo` è `partenza` o `giorno`; per le 61 `quota` è la posizione di ogni fondo) e riscrive
`STATO_PAPER.md` (al massimo 30 righe: valori di oggi, rendimento da inizio, confronto con lo SPY sulla stessa base, ultima decisione).
Dati: Yahoo con l'agente «Mozilla/5.0» (SPY, TLT, GLD, DBC, UUP, prezzi aggiustati); FRED `DFF` e `DTB3` (fredgraph.csv) **senza** quell'agente,
perché con quello il proxy dell'ambiente chiude la connessione verso FRED (visto il 15/12/2026).
Prima della chiusura del 15/12 il file ha solo l'intestazione e lo stato mostra quote **provvisorie** (non scritte).
