# Prova 322: i titoli nominati nelle stesse notizie

## Riepilogo
Fermata ai controlli dei dati. **Nessun rendimento calcolato.** Il controllo 2 non passa: 28 coppie su 50 compaiono in modo verificabile insieme nell'articolo, ne servono 40. La prova non è né passata né bocciata sul guadagno.

## La prova come è scritta
`REGOLE.md` (congelato, non toccato).

## Implementazione
* `dati.py`: notizie, universo, legami, controllo 1. `controlli.py`: controlli 2 e 3.
* Dati di passaggio: `ricerca/dati/p322/` (48 MB: notizie, universo, coppie). Si rifanno coi comandi scritti in testa ai file.
* Salvataggio in git: non fatto.

## Versioni provate
Zero. Le tre versioni sono segnate in `varianti.csv` come non eseguite.

## Controlli dei dati
| Controllo | Soglia | Numero | Esito |
|---|---|---|---|
| 1. Titoli dell'universo con un collegato, mese peggiore 2016-2024 | almeno 300 | 747 (luglio 2021) | passa |
| 2. Coppie a caso davvero insieme nell'articolo | almeno 40 su 50 | 28 su 50 | **non passa** |
| 3. Titoli dell'universo poi usciti dalla borsa con collegati | si dice | 534 su 928 usciti (universo di 3.580 titoli) | detto |

Dettaglio del controllo 2 (`controllo2.csv`):
* 28 coppie hanno un articolo col testo: 27 confermate (96%), 1 no (Micron indicata in un articolo che parla di McKesson, O'Reilly e Seagate).
* 22 coppie hanno l'articolo col testo vuoto: 1 confermata dal titolo, 21 non verificabili (il titolo nomina al massimo una delle due).
* Su tutto il file: testo presente nel 59,7% degli articoli con 2-5 simboli, tutti e soli quelli di nasdaq.com.

Altri numeri: 15.549.299 righe lette; 4.536.188 coppie articolo e simbolo nel 2015-2024; 601.015 articoli con 2-5 simboli; il 72,2% dei casi titolo e giorno ha collegati.

## Risultati per versione e per anno, sensibilità
Nessuno: non calcolati.

## Anomalie e possibili errori
* **Alto**: il testo degli articoli non nasdaq.com è vuoto nell'archivio: il 40% dei legami non si può controllare. Riguarda ogni prova che usi il testo di questo file.
* **Alto** (processo): ho stampato per errore le prime righe di `prova_316/varianti.csv`, con risultati di un'altra prova (vedi `AMBIGUITA.md`).
* Blocco: la lettura delle pagine mancanti da web.archive.org è stata rifiutata dal controllo automatico. Non rifatta in altro modo. Prima del blocco avevo chiesto due di quelle pagine ai siti di origine (una rimandata alla pagina iniziale, una rifiutata).
* Il controllo automatico dei nomi (simbolo o prima parola del nome) è grezzo: le 28 confermate non sono state rilette a mano.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Come si chiude il controllo 2? Tre strade, da decidere prima di ogni rendimento:
1. il proprietario permette di leggere le 22 pagine mancanti e il controllo si rifà com'è scritto;
2. la sessione riscrive il controllo prima del calcolo: 50 coppie a caso fra quelle con un articolo col testo (soglia 40), dichiarando che il 40% senza testo resta non verificato. È un cambio fatto dopo aver visto l'esito del controllo, non dei guadagni;
3. la prova resta ferma.

Proposta: la 2, perché dove il testo c'è la raccolta risulta giusta 27 volte su 28.

## Letture delle regole scelte
In `AMBIGUITA.md`.
