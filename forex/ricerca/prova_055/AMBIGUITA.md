# Prova 055: ambiguità chiuse prima di ogni rendimento

Scritte il 2 gennaio 2027 alle 09:25 UTC, prima di scaricare i cambi della banca centrale, di leggere i prezzi e di calcolare qualunque rendimento.
Regole salvate in git: `forex/ricerca/prova_055/REGOLE.md` (controllo fatto, nessuna modifica in sospeso). Nessuna cambia la domanda.

## Segnale
1. Fine di un mese o di una parte: ultimo cambio della banca centrale disponibile entro l'ultimo giorno di quel mese o parte, quello di decisione compreso (esce alle 14:15, si scambia alle 15:00). Il mese o la parte che finisce quel giorno è quindi finito e sta nella finestra.
2. Giorni di scambio per le parti, anche negli anni di sola storia: lunedì-venerdì senza 25 dicembre e 1° gennaio, la stessa regola di `dati.calendario()`.
3. Finestra della versione A per il mese m: le variazioni dei mesi da m-240 a m-1 che esistono per quella valuta. Almeno 5 valori del mese uguale a m.
4. Finestra della versione B: i 120 mesi interi prima del mese della parte (anche per la media di tutte le parti). Minimo non scritto per B: 60 mesi, come i 5 anni di A.
5. La media delle dieci valute usa le dieci scritte nelle regole; se una valuta emergente non ha il cambio, non ha punteggio.
6. Punteggio della coppia uguale a zero: nessuna posizione.

## Gruppi accanto e coppia da sola
7. "Le 28" e "le altre 20": la parte di quelle coppie dentro la stessa strategia (stesse scelte, stesse quote), non una nuova classifica dentro il sottogruppo. La somma delle due parti è il risultato intero (prima della capitalizzazione). "Le 28" = principali e incroci di `coppie.py`.
8. Coppia da sola: conto suo da 10.000 $, sempre 1 volta il conto nel segno di D, solo per la versione fissata. Per il suo esame `sharpe_versioni` = gli Sharpe delle 48.
9. "Quota da una sola valuta": guadagno netto delle coppie che contengono la valuta diviso il totale (può superare 100); accanto, il risultato per valuta con metà di ogni coppia a ciascuna.

## Entrata, quote, conto
10. Valore nuovo di una posizione: 0,2 (C: 0,1 per A e 0,1 per B, sommate) per il conto alla chiusura del giorno prima; il conto si capitalizza. La differenza fra posizione voluta e posizione tenuta si scambia alle 15:00 di Francoforte, anche quando il verso non cambia.
11. Prezzo: apertura del primo minuto con inizio alle 15:00 di Francoforte o dopo. Se arriva dopo le 17:00 di New York la notte si paga sulla posizione vecchia. Se dopo le 15:00 del 31 dicembre 2024 non c'è nessun prezzo, si chiude all'ultimo disponibile e si conta il caso.
12. Versione C: si ribilancia a ogni fine parte (comprende la fine del mese), componente A compresa.
13. Conversione in dollari: chiusura del giorno prima della seconda valuta. Per il 4 gennaio 2016 (manca il giorno prima) la chiusura del giorno stesso, solo per la conversione.
14. Chiusura di ogni giorno: ultimo prezzo del giorno di scambio (17:00 di New York), anche se il giorno ha meno di 60 minuti; se non ce n'è nessuno resta quello di prima e gli interessi si pagano lo stesso.

## Dove sta ogni spesa del README
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita, per coppia e ora | `spese.differenza(coppia, istante del vero scambio, forti)`, sul valore comprato; le vendite ricevono il prezzo |
| In più fra le 16:55 e le 17:00 di New York | già dentro `spese.differenza` |
| Commissione 0,007% a giro | già dentro `spese.differenza`, non si triplica |
| Scarto di ogni ordine | `spese.scarto(coppia)` su compere e vendite, per 3 con notizie forti |
| Notizie forti e riunioni (per 3, entro 5 minuti) | funzione `forti` in `forex/ricerca/prova_055/motore.py`: orari del README nelle loro città e `forex/ricerca/banche_centrali.csv` (ora del posto di ogni banca) |
| Interessi della notte, margine, notte tripla | `spese.notte(coppia, giorno, lato)` per ogni giorno di calendario con posizione aperta alle 17:00, sul valore in dollari alla chiusura; incassati e pagati separati |
| Margine separato | interessi senza margine meno interessi veri, calcolato a parte |
| Lira turca, 20 punti in più a chi vende lire | conto a parte: 0,20/360 in più per notte sulle posizioni comprate di USDTRY ed EURTRY |
| Differenza doppia | conto a parte: 2 volte `spese.differenza` |

## Fuori periodo
15 gennaio 2015 (nel README, fra i giorni da guardare): fuori dal 2016-2024, le regole non lo chiedono, non si calcola.
