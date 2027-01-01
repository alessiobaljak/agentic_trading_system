# Prova 020: ambiguità chiuse

Scritte il 01/01/2027 alle 13:28 UTC, sul salvataggio 6fb15ab2, prima del calcolo intero.
Nota sui tempi: il controllo a mano (4 operazioni singole, `controllo.py`) è girato un minuto prima che questo file fosse scritto, perché il primo comando di scrittura è stato fermato dal blocco delle prove indipendenti.
Le scelte qui sotto erano già nel programma `motore.py` con cui è girato quel controllo, e non sono cambiate dopo.

## Letture scelte
1. **V**: ultimo prezzo di vendita di un minuto fra le 15:00 e le 16:00 di New York di venerdì; se in quell'ora non c'è, la coppia salta la settimana. Se il venerdì è il 25 dicembre o il 1° gennaio: ultimo prezzo prima delle 16:00 del giovedì.
2. **D**: apertura del primo minuto fra le 18:00 e le 19:00 di domenica.
3. **Controllo delle 03:00**: il prezzo noto alle 03:00, cioè la chiusura dell'ultimo minuto fra le 02:30 e le 03:00 (non il prezzo a cui poi si entra). Condizione: (mezzo alle 03:00 meno mezzo di V), nel verso del salto, almeno un terzo del salto.
4. **Entrata**: apertura del primo minuto dalle 03:00 alle 03:30 comprese.
5. **Prezzi di mezzo**: vendita x (1 + differenza/2) con la differenza normale di quell'ora (senza il "per 3" delle notizie, che è una spesa).
6. **Ampiezza media**: media semplice delle ultime 20 ampiezze vere dei giorni di `dati.giorni` (prezzo di vendita), venerdì compreso. Servono 20 giorni, quindi le prime settimane del 2016 non danno segnali.
7. **Obiettivo V**: il prezzo V di vendita com'è scritto (non il mezzo): è la lettura più severa per tutti e due i lati.
8. **Protezione**: a una ampiezza media dal prezzo d'entrata pagato o ricevuto (spese comprese).
9. **Finestra delle notizie**: da 5 minuti prima a 5 minuti dopo le ore fisse del README, per differenza e scarto (entrate, uscite, soglie degli ordini).
10. **Uscita a tempo**: apertura del primo minuto dalle 16:00 (venerdì per A e C, lunedì per B). Se non ce n'è, il primo dopo. Oltre il 31/12/2024 non si guarda: ciò che è ancora aperto si chiude all'ultimo prezzo disponibile del 2024.
11. **Tetti**: si scorrono i segnali della settimana dal salto più grande; uno che supera 4 volte in tutto o 2 volte netto su una valuta si salta e si passa al successivo.
12. **Interessi**: una notte per ogni 17:00 di New York attraversata, solo nei giorni di `calendario()` (25 dicembre e 1° gennaio non contati, come nel README).
13. **Conto**: ogni posizione vale 0,5 volte il conto all'entrata; la serie giornaliera è la somma delle variazioni delle posizioni in frazione del conto. Valutazione alle 17:00: ultimo prezzo di vendita (chi ha venduto: prezzo d'acquisto di quell'ora).
14. **serie_coppie_A**: ogni coppia da sola a 1 volta il conto.
15. **Quota di una valuta**: somma del netto delle operazioni che contengono quella valuta, divisa per il netto totale (le quote sommano a 2).
16. **Differenza doppia e lira +20 punti**: conti accanto (differenza doppia sulla A; lira su A, B, C); la differenza doppia non cambia il segnale né le operazioni scelte, solo i prezzi pagati e le soglie degli ordini.

## Dove sta ogni spesa (`motore.py`)
* Differenza (tabella per coppia, mese, giorno, ora; con il ricarico 0,01% e l'allargamento delle 16:55-17:00): `spese.differenza`, in `Coppia.d`; pagata una volta per giro, quando si compra (entrata di chi compra, uscita di chi ha venduto).
* Scarto per ogni ordine a mercato o a stop: `spese.scarto`, in `Coppia.s`; l'obiettivo (ordine a limite) non lo paga, ma il prezzo deve superare il livello di almeno lo scarto.
* Notizie forti e salti: differenza e scarto per 3 (funzione `notizie`); il salto oltre la protezione si paga all'apertura del minuto (`operazione`).
* Interessi della notte con margine e notte tripla: `spese.notte` (`operazione`).
* Lira turca: 20 punti in più per chi la vende, conto accanto (`extra` in `operazione`).
* Niente ordine a limite di chi compra fra le 16:55 e le 18:00 di New York (`Coppia.nolimite`).
* Guadagno in dollari con il cambio del giorno prima: `dati.in_dollari` (`Coppia.usd`).
* Singapore senza tasso ufficiale, 360 giorni, margini per valuta: dentro `spese`.
* Interessi sui contanti fermi: non contati.

## Segnalazione (non ferma il calcolo)
Le regole chiedono i prezzi di mezzo con la tabella delle differenze; il README dice che un segnale non usa mai quella tabella perché contiene anche anni futuri. Vale la regola della prova, che è esplicita: lo sguardo avanti è solo sulla larghezza della differenza, non sui prezzi.
