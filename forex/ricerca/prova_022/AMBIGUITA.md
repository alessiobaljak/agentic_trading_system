# Prova 022: letture chiuse prima del calcolo

Scritte il 1° gennaio 2027 alle 13:44 UTC, prima di ogni rendimento.

## Conseguenza delle regole da sapere prima (non è una scelta)
Con una sola regressione e ogni esempio inserito anche rovesciato, tutto ciò che non cambia segno rovesciando la coppia (ora, giorno della
settimana, ampiezza) ha per forza peso zero: per metà degli esempi il bersaglio è l'opposto. Quindi il modello scritto non può usare ora,
giorno e ampiezza; nella versione C restano solo corpo e ombre. Le regole sono univoche: si eseguono così e lo si scrive nel rapporto.

## Esempi e bersaglio
1. Esempi (per imparare, per la soglia e per scambiare) = le sole candele scambiabili (4 ore: 21, 1, 5, 9, 13; 1 ora: dalle 21 alle 15
   comprese, 19 al giorno), dal lunedì al venerdì come giorno di scambio. È il conto a mente delle regole (5 candele al giorno).
2. Bersaglio = chiusura meno apertura della candela (il movimento che l'operazione può prendere), diviso il passo, tagliato a ±5. Per la
   candela delle 13 è quella intera fino alle 17 (come è definita la candela); l'uscita resta alle 16:50.
3. Un esempio per imparare richiede la candela bersaglio valida (15 minuti per ora). Per scambiare NON si chiede (si saprebbe dopo): basta
   la candela del segnale e un prezzo entro 5 minuti dall'inizio.
4. La candela del segnale è quella che finisce quando comincia il bersaglio (la casella subito prima): se manca o non è valida, non si entra
   e non si impara.
5. Anno di un esempio = anno del giorno di scambio. Il modello dell'anno impara da tutti i giorni di scambio precedenti dal 2013.

## Dati che il programma guarda
6. «Ultime N candele» = le ultime N candele valide fino a quella del segnale. Movimento di k candele = chiusura meno chiusura di k candele
   valide prima. Passo: 30 candele (4 ore), 720 (1 ora), in prezzo, ampiezza = massimo meno minimo. Servono almeno 121 candele (4 ore) o
   720 (1 ora) di storia.
7. Posto della chiusura centrato in zero (da -0,5 a 0,5). Distanze: massimo del giorno prima meno chiusura e chiusura meno minimo, diviso il
   passo; rovesciando si scambiano. Giorno prima = ultimo giorno lun-ven con almeno 60 minuti, precedente al giorno della candela bersaglio.
8. Forza di una valuta = media, col segno (+ se è la prima della coppia), dei movimenti di 1 e 6 candele delle altre coppie (tutte le 48) che
   hanno la candela del segnale; zero se nessuna (dollaro di Hong Kong). Rovesciando si scambiano le due valute.
9. Freno: 0,01 per il numero degli esempi contati con il rovescio (equivale a 0,01 sulle medie). Nessuna costante (è zero per simmetria).
10. Soglia: 97° percentile del valore assoluto della previsione sugli esempi di insegnamento delle 28 coppie; si entra se è superata.

## Operazioni
11. Entrata al primo minuto fra l'inizio e l'inizio + 5 minuti (le regole dicono 5, non i 30 delle scelte fisse).
12. Uscita all'apertura del primo minuto dalla fine della candela in poi (16:50 per quella delle 13); se passa le 17:00 si conta la notte.
13. Più di 4 insieme: si contano anche le posizioni ancora aperte per un'uscita in ritardo; scelta per previsione più forte, fra le coppie con
    il prezzo d'entrata. Le 28 e le altre 20 hanno ciascuna il proprio limite di 4. Coppia da sola: nessun limite oltre la regola.
14. Le altre 20: le regole dicono «esame loro»; il numero dell'esame si dà contando la sola loro versione e, più severo, contando anche le tre
    del gruppo; vale il più severo.
15. Rendimento in dollari: cambio del giorno prima all'entrata e all'uscita, quindi il rapporto è 1 (posizione in giornata).
16. Protezione: distanza di 3 passi dal prezzo pagato (comprensivo di differenza e scarto).

## Dove sta ogni spesa (forex/README.md)
- Differenza fra acquisto e vendita: `sim.py`, `spese.differenza` all'ora dell'acquisto (entrata di chi compra, uscita di chi vende); dentro
  c'è il ricarico dell'intermediario e l'allargamento 16:55-17:00.
- Scarto: `sim.py`, `spese.scarto` su entrata, uscita e protezione.
- Notizie (per 3 differenza e scarto): `sim.py`, funzione `notizie`, orari fissi delle «Scelte fisse» e `banche_centrali.csv`, da 5 minuti
  prima a 5 dopo.
- Interessi della notte: `sim.py`, `spese.notte`, solo per le posizioni che passano le 17:00 (prezzo mancante); pagati e incassati separati.
  Lira turca: si conta quante posizioni in lire passano la notte (il conto a +20 punti serve solo se ce ne sono che vendono lire).
- Ordini in attesa a limite: non ce ne sono. Protezione: a stop, all'apertura del minuto se il prezzo ha saltato.
- Leva: al massimo 4 posizioni da 1 volta il conto; si scrive l'esposizione massima per valuta.

## Correzione del programma (1° gennaio 2027, verso le 14:00 UTC, dopo il primo calcolo intero)
La scelta delle posizioni considerava chiusa un'uscita in ritardo fino a 5 minuti: si poteva arrivare a 5 insieme, contro la lettura 13 e le
regole (al massimo 4). Corretta; calcolo e controllo del bersaglio rimescolato rifatti. Nel registro le righe del primo calcolo restano.
La prima correzione non contava le posizioni fermate dalla protezione nel primo minuto (si poteva aprirne 5 nello stesso istante): corretta
anche questa e rifatti di nuovo i due calcoli. Valgono solo i file dell'ultimo calcolo.
