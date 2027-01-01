# Prova 003: ambiguità chiuse prima di ogni rendimento

Chiuse il 1° gennaio 2027 alle 10:50 UTC (nessun rendimento calcolato).

## Letture scelte
1. «Entro 5 minuti»: primo minuto con inizio fra l'ora indicata e l'ora + 5 minuti compresi; il prezzo è la sua apertura.
2. Uscita mancante: primo minuto successivo fino alle 16:59 di New York dello stesso giorno di scambio (apertura); se non c'è, chiusura dell'ultimo minuto disponibile dopo l'entrata; se non c'è nessun minuto dopo l'entrata, prezzo dell'entrata stessa (restano le spese).
3. Giorno: ogni data D di `calendario()`. Le ore di Francoforte, Londra e New York sono quelle della data D in quella città; le 07:00 e le 09:55 di Tokyo (versione C) sono della data D di Tokyo (cadono la sera di D-1 in Europa, dopo le 17:00 di New York).
4. Resa di una gamba: lato x (uscita / entrata - 1) - (differenza all'entrata + differenza all'uscita)/2 - scarto all'entrata - scarto all'uscita. Nelle coppie con il dollaro in testa (versione B) il guadagno è riportato in dollari: lato x (1 - entrata / uscita).
5. Giorno del conto: somma delle gambe x quota (1,5 in A e C, 3/7 in B), sul conto di inizio giorno; poi capitalizzazione giorno per giorno.
6. Differenza e scarto per 3: solo sull'ordine che cade entro 5 minuti dalla decisione (metà differenza di quell'ordine e il suo scarto). Dal 21 luglio 2022 l'uscita delle 14:15 di Francoforte nei giorni di decisione della Banca centrale europea, date lette sul sito ufficiale (20 date 2022-2024: 21/7, 8/9, 27/10, 15/12/2022; 2/2, 16/3, 4/5, 15/6, 27/7, 14/9, 26/10, 14/12/2023; 25/1, 7/3, 11/4, 6/6, 18/7, 12/9, 17/10, 12/12/2024). Vale per tutte le coppie che hanno quell'ordine.
7. Versione C: alle 09:55 di Tokyo ci sono due ordini distinti (chiusura e apertura), ognuno paga la sua metà di differenza e il suo scarto.

## Punto segnalato, non corretto
«Chiuso prima del calcolo» dice che le altre ore fisse di A non cadono entro 5 minuti da dati regolari. Le 08:00 di Francoforte sono le 07:00 di Londra, ora a cui, a quanto ricordo (NON verificato qui), escono dati britannici forti dal 2020. La regola scritta si esegue com'è (solo Banca centrale europea). Accanto, solo come controllo di spesa e non come versione: tripla spesa sull'entrata del mattino di GBPUSD in TUTTI i giorni dal 2020 (peggio del vero).

## Dove sta ogni spesa di forex/README.md
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita | `calcolo.py`, `spese.differenza` a entrata e uscita, metà e metà |
| Ricarico dell'intermediario | già dentro `spese.differenza` |
| Scarto di ogni ordine | `calcolo.py`, `spese.scarto` due volte per gamba |
| Notizie forti | moltiplicatore 3 (punto 6) |
| Interessi della notte | nessuna posizione passa le 17:00 di New York: zero; `calcolo.py` lo controlla (entrata e uscita nello stesso giorno di scambio) |
| Lira turca, Singapore | nessuna coppia della prova |
| Contanti fermi | non contati |
| Ordini in attesa | nessuno |
