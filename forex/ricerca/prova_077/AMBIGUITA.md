# Prova 077: ambiguità chiuse prima di ogni rendimento

Scritte il 2 gennaio 2027 alle 11:18 UTC, prima di aprire un prezzo per questa prova. Regole salvate in git prima del calcolo.
Conteggio fatto prima di scrivere, senza prezzi (solo calendario e tassi): dentro le finestre unite di A l'ordine delle valute non cambia mai il gruppo, quindi la lettura 1 non sposta il risultato di A e di B.

## Letture scelte
1. **Finestra unita**: due finestre che si toccano sono una finestra sola; all'inizio della seconda si riordina e si cambia solo ciò che è diverso; ciò che resta non si ridimensiona.
2. **Prezzo delle 16:00**: l'apertura del primo minuto che comincia fra le 16:00 e le 16:05 di New York (solo in avanti). Uscita: apertura del primo minuto dalle 16:00 in poi; se non ce n'è più entro il 31/12/2024, l'ultimo prezzo.
3. **Coppia senza prezzo all'entrata**: salta tutta la finestra unita. Nel confronto «tenuta sempre» (un periodo solo di nove anni) si riprova al cambio dopo.
4. **Conto all'apertura**: 10.000 $ più il guadagno chiuso, più le posizioni ancora aperte valutate all'ultima sera, più i loro interessi fino a lì.
5. **Notti**: una per ogni 17:00 di New York dei giorni di `dati.calendario()` fra entrata e uscita.
6. **Coppia da sola**: differenza di tasso di almeno 1,00 punti compreso; conto proprio di 10.000 $, quota 1 volta.
7. **Gruppi di coppie da sole (28, 20, 48)**: media semplice ogni giorno dei guadagni delle singole coppie (conto diviso in parti uguali), senza leva in più.
8. **Probabilità**: A e B contano le due versioni; ogni coppia da sola conta tutte le 48 coppie; i tre gruppi contano le tre letture di gruppo; «fuori» e «sempre» contano le due fra loro.
9. **Giorni fuori**: il complemento delle finestre di A dalla prima finestra (25/01/2016) al 31/12/2024, ordinando all'inizio di ogni tratto. «Sempre»: dalla stessa prima finestra, riordinando a ogni inizio e fine delle finestre di A.
10. **Cambio della seconda valuta** (incroci e coppie col dollaro davanti): l'ultimo prezzo noto all'entrata e all'uscita (o alla sera, per le posizioni aperte).
11. **Spese per 3**: solo, come dicono le regole, entro 5 minuti dagli annunci di `banche_centrali.csv` (tutte le otto banche, ora del posto convertita). Le ore fisse della scheda (dati economici) non si applicano perché le regole dicono «solo»; nessuna entrata o uscita in orario cade alle 16:00 di New York su una di quelle ore. Si conta quante uscite in ritardo ci cadono.
12. **Lira**: «la regola la compra» vuol dire comprare lire (vendere USDTRY o EURTRY). Se una volta vende lire (compra quelle coppie) si riporta il conto con 20 punti in più.

## Dove sta ogni spesa nel calcolo (`motore.py`)
* Differenza fra acquisto e vendita: `spese.differenza` all'ora in cui si compra (entrata per chi compra, uscita per chi vende), funzione `prezza`.
* Commissione 0,007% a giro: già dentro `spese.differenza`.
* Chiusura fra le 16:55 e le 17:00: già dentro `spese.differenza` (conta solo per uscite in ritardo).
* Scarto di ogni ordine: `spese.scarto` su entrata e uscita, funzione `prezza`.
* Per 3 sugli annunci: argomento `forti` di `spese.differenza`, e scarto per 3 nello stesso istante, funzione `prezza`.
* Interessi della notte con margine, notte tripla (mercoledì; giovedì USDCAD e USDTRY): `spese.notte`, funzione `prezza`; il margine è separato con la tabella `spese.MARGINE`.
* Guadagno in dollari: conversione al momento dell'uscita o della sera, funzioni `prezza` e `cambi`.
* Interessi sui contanti fermi: non contati (scheda del mercato).
* Ordini in attesa, protezioni, obiettivi: la prova non ne ha.
