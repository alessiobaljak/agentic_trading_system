# Prova 036: ambiguità chiuse prima di ogni rendimento

Regole salvate nel commit fb2eff56. Chiuse il 1° gennaio 2027 alle 15:32 UTC, prima di scaricare i volumi e di calcolare qualunque rendimento.

## Dato e volume
1. La data di una riga di Yahoo è la data di New York del suo istante. Si tengono solo le righe da lunedì a venerdì, dal 1° gennaio 2015 al 31 dicembre 2024 (il resto è scartato prima di salvare).
2. «Fra 9 giorni prima e 2 dopo il terzo mercoledì»: estremi compresi.
3. «Volumi disponibili prima»: tutte le righe precedenti con volume presente e maggiore di zero (anche nei giorni di passaggio), le ultime 250; con meno di 15 il giorno non è valido.
4. «I 20 volumi validi precedenti»: gli ultimi 20 giorni che hanno passato i filtri 1 e 2, senza il giorno t; con meno di 10 il volume relativo non esiste.
5. I giorni t che producono operazioni sono quelli di `calendario()` 2016-2024; il «giorno di scambio prima» e «dopo» sono i vicini in `calendario()`. Non si usano prezzi del 2015: il primo giorno del 2016 non ha segnale.
6. Controllo sulle date: «vicino a 1» per il 23 giugno 2016 si legge come fra 0,5 e 1,5.

## Segnale
7. Prezzo delle 16:00: chiusura dell'ultimo minuto che comincia fra le 15:30 e le 15:59 di New York; il prezzo di mezzo usa la differenza a quel minuto. Per yen, canadese e franco la valuta vale 1 diviso il prezzo di mezzo della coppia.
8. Una valuta senza uno dei due prezzi delle 16:00 esce dal gruppo di quel giorno prima del calcolo dei pesi (è noto la sera di t). Se restano meno di due, niente operazioni. Resti tutti nulli: niente operazioni.

## Entrata, uscita, notti
9. «Entro 5 minuti»: apertura del primo minuto che comincia fra l'ora fissata e 4 minuti dopo.
10. Uscita: apertura del primo minuto dall'ora fissata in poi, senza limite; le notti sono i giorni di `calendario()` le cui 17:00 di New York cadono fra entrata e uscita vera (il mercoledì vale tre).
11. A e C: l'operazione si fa solo se il giorno dell'uscita è entro il 31 dicembre 2024 (l'ultimo segnale dell'anno 2024 che uscirebbe nel 2025 non si calcola).

## Letture informative
12. 28 coppie: ogni coppia nel verso in cui è quotata (per esempio EURGBP), stessa costruzione di A (si toglie la media del gruppo, somma dei pesi 3). La media dipende dal verso di quotazione: è una lettura solo informativa.
13. Coppia da sola: 1 volta il conto, contro il segno del proprio movimento di t, stesse ore di A; per un incrocio volume relativo = media dei due, entrambi validi, sotto 1. La probabilità conta i 28 rapporti fra guadagno e oscillazione.
14. Le due letture informative vanno nel registro delle varianti come «lettura», non contano nella probabilità di A, B, C.

## Dove sta ogni spesa (tutto in `motore.py`)
* Differenza fra acquisto e vendita: `spese.differenza` all'istante dell'ordine di acquisto (entrata se si compra la coppia, uscita se si vende), una intera a giro; contiene già il ricarico di 0,01% e l'allargamento delle 16:55-17:00.
* Scarto: `spese.scarto` su ognuno dei due ordini (0,002%).
* Notizie forti e salti: differenza e scarto per 3 per l'ordine che cade fra l'ora dell'annuncio e 5 minuti dopo (ore fisse del README, ogni giorno) o entro 5 minuti prima o dopo una riunione di `banche_centrali.csv` (tutte le banche, prudente). Il numero di ordini toccati va nei risultati.
* Interessi della notte: `spese.notte` (margine 0,75% in tutti e due i versi, notte tripla il mercoledì, giovedì per USDCAD).
* Guadagno in dollari: `dati.guadagno` con `dati.in_dollari` della seconda valuta al giorno prima dell'entrata e al giorno prima dell'uscita.
* Margine e leva: 3 volte il conto all'apertura (1 volta per la coppia da sola); nessuna chiusura forzata a questa leva.

## Serie giornaliera
15. Un'operazione che passa le 17:00 è valutata quel giorno al prezzo di vendita delle 17:00 (ultimo minuto prima), con le spese già pagate e le notti; il resto va nel giorno dell'uscita. Guadagno di ogni giorno in frazione del conto = somma di peso per guadagno.

## Controllo dei dati (15:31 UTC, prima di ogni rendimento)
* 24 giugno 2016 e 9 novembre 2016: volume relativo sopra 1 per tutte le sette (da 1,44 a 5,09). Conteggi dei casi uguali a quelli scritti nelle regole.
* 23 giugno 2016: da 0,97 a 1,35 per sei valute; sterlina 1,82, fuori dalla fascia scritta al punto 6 (era il giorno del voto sull'uscita dall'Unione europea). Il controllo delle regole cerca uno spostamento di un giorno: il 24 è più alto del 23 in tutte le sette (sterlina 5,03 contro 1,82), quindi la data non è spostata e si va avanti.

## Fermata (1° gennaio 2027, 15:34 UTC), scritta dalla sessione principale dal rapporto di chi calcolava
Il volume gratuito di Yahoo non regge: dal 2017 al 2024, per euro, sterlina, yen, australiano e canadese, circa 63 giorni su 100 riportano un contratto quasi fermo, e il filtro delle regole non li toglie. Nessuna versione calcolata. Il filtro non si riscrive: cambierebbe la domanda.
