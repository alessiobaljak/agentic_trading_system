# Prova 076: ambiguità chiuse prima di ogni rendimento

Chiuse il 2 gennaio 2027 alle 11:19 UTC. A quell'ora erano stati fatti solo i controlli sui dati (`forex/ricerca/prova_076/controllo_dati.py`): nessun rendimento calcolato o guardato.

## Controlli sui dati (superati)
* Venerdì dal 25/12/2015 al 27/12/2024: 471 attesi, 0 senza valore `TG`.
* Gli otto valori delle agenzie: scarto massimo 0,050 miliardi (limite 0,15).
* Settimane con segnale: 78 (soglia 2) e 138 (soglia 1), come nelle regole.
* Martedì senza prezzo entro 5 minuti dalle 13:00 di Londra: da 2 a 3 su 470 per coppia.

## Letture scelte
1. **Settimana**: ogni martedì `m` guarda il venerdì `v = m − 4`. Segnale acceso e coppia chiusa: si apre (se c'è il prezzo; altrimenti quella coppia salta la settimana, e il martedì dopo, se il segnale è ancora acceso, riprova). Acceso e coppia aperta: non si fa niente, anche se manca il prezzo. Spento e coppia aperta: si chiude al primo prezzo dalle 13:00 in poi.
2. **Prezzo alle 13:00**: apertura del primo minuto che comincia dalle 13:00 alle 13:05 di Londra.
3. **v = 25/12/2015**: la sua entrata cade il 29/12/2015, quindi non si usa.
4. **Operazione**: una per coppia, dalla apertura alla chiusura, anche se dura più settimane.
5. **Quota**: 1,5 volte il conto (da sola: 1 volta) calcolato al momento dell'apertura, con le posizioni già aperte valutate all'ultimo prezzo di quel momento. Il numero di unità resta fisso fino alla chiusura.
6. **Dollari**: il guadagno nasce nella seconda valuta e si converte al cambio dell'uscita (o della sera, per una posizione aperta); la quota in dollari si fissa al cambio dell'entrata.
7. **Interessi**: sul valore in dollari della posizione all'apertura, una volta per ogni giorno di `calendario()` le cui 17:00 di New York cadono fra entrata e uscita. Il 25 dicembre e il 1° gennaio non si contano (scelta fissa della scheda), nemmeno se cadono di mercoledì.
8. **Valutazione della sera**: ultimo prezzo di vendita prima delle 17:00 di New York, senza spese d'uscita (si pagano quando si chiude).
9. **31/12/2024**: la posizione ancora aperta si chiude all'ultimo minuto disponibile, con le spese normali di quell'ora.
10. **Differenza doppia**: si raddoppia tutto quello che dà `spese.differenza`, commissione compresa (più prudente).
11. **Versione C**: dopo `v = 16/09/2022` il segnale è spento; le posizioni aperte si chiudono con la regola normale.
12. **Anni fermi**: la scritta dell'esame resta quella di `esame.py` (chiarimento della sessione principale).
13. **Letture per coppia**: le sette coppie col franco, quota 1, solo con la regola A; nella probabilità si contano tutte le sette. La scheda dice di calcolare tutte le 48 coppie: le regole della prova dicono di no per le altre 41, e valgono le regole.
14. **Movimento lordo senza leva**: per ogni settimana con segnale (regola A), prezzo di vendita alle 13:00 di martedì contro quello del martedì dopo, nel verso che compra il franco, senza spese; la media è su tutte le settimane e coppie che hanno il prezzo d'entrata.
15. **Perdita dentro il giorno**: per le posizioni vendute si usa il massimo di ogni minuto, per quella comprata il minimo, contro il conto delle 17:00 del giorno prima.
16. **Dati dei depositi**: il file è quello di oggi (data di pubblicazione 28/12/2026), non quello uscito allora.

## Dove sta ciascuna spesa (`forex/ricerca/prova_076/calcolo.py`, funzione `giro`, salvo dove detto)
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita, all'ora in cui si compra | `spese.differenza` sul prezzo di chi compra: l'uscita per chi è venduto, l'entrata per CHFJPY |
| Commissione 0,007% a giro | già dentro `spese.differenza` |
| Scarto di ogni ordine (0,002%) | `spese.scarto` sul prezzo d'entrata e su quello d'uscita, contro di noi |
| Per 3 con notizie e banche centrali | funzione `forte` (le ore fisse della scheda e `banche_centrali.csv`, entro 5 minuti dal minuto eseguito): differenza del mercato e scarto per 3, commissione no |
| Fascia 16:55-17:00 di New York | già dentro `spese.differenza` |
| Interessi della notte, mercoledì tripla | `spese.notte`, divisi in differenza dei tassi e margine dell'intermediario (0,75% l'anno) |
| Lira turca, emergenti, cambi legati | non toccano queste coppie |
| Interessi sui contanti fermi | non contati (scheda) |
