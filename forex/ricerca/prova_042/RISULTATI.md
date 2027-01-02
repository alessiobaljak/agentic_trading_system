# Prova 042: ferma prima dei rendimenti (2 gennaio 2027)

## Riepilogo
**Nessun rendimento calcolato.** Il controllo delle differenze fra i prezzi non passa: con `scarica.differenze`, come chiedono le regole, la differenza esce **negativa** dal 2000 all'inizio di aprile 2009. Il controllo dell'orologio invece passa. La prova non è né confermata né bocciata.

## La prova come è scritta
`REGOLE.md` (salvata, 11a0bb32). Letture in `AMBIGUITA.md`.

## Implementazione
Tutto in `forex/ricerca/prova_042/`, non ancora salvato in git: `differenze.py` (scarico e tabella; ora si ferma se trova valori negativi), `controlli.py` (calendario, prezzi presenti, orologio), `diagnosi_differenze.py` (segno e larghezza). Il programma del calcolo non è stato scritto. Dati in `forex/ricerca/dati/p042/` (300 KB; nessun archivio grezzo su disco).

## Il problema
Negli archivi degli scambi di HistData, fino a marzo o aprile 2009, la colonna letta come «prezzo di vendita» è più alta di quella letta come «prezzo di acquisto»: le due sono invertite. La scheda del mercato lo dice già per i minuti (fino ad aprile 2009 sono il prezzo di acquisto). Lo strumento comune calcola la differenza con il segno, quindi per quegli anni farebbe **incassare** la differenza invece di pagarla.

| Anno | Scambi col segno negativo | Differenza con lo strumento, ore 18-22 di New York (punti base) | Larghezza senza segno (punti base) |
|---|---|---|---|
| 2000 | 100% | -4,71 | 4,71 |
| 2001 | 100% | -4,12 | 4,12 |
| 2002 | 100% | -3,90 | 3,90 |
| 2003 | 100% | -4,21 | 4,21 |
| 2004 | 45% | +0,17 (media di segni opposti, senza senso) | 4,23 |
| 2005 | 100% | -3,80 | 3,80 |
| 2006 | 100% | -3,41 | 3,41 |
| 2007 | 100% | -3,41 | 3,41 |
| 2008 | 100% | -3,87 | 3,87 |
| 2009 | 100% | -2,21 | 2,21 |
| 2010 | 0% | 2,23 | 2,23 |
| 2011 | 0% | 3,67 | 3,67 |
| 2012 | 0% | 2,42 | 2,42 |
| 2013 | 0% | 2,11 | 2,11 |
| 2014 | 0% | 1,96 | 1,96 |
| 2015 | 0% | 0,42 | 0,42 |

Marzo di ogni anno (giugno 2000). Sono le differenze misurate sul mercato, senza commissione, prima del minimo sulla mediana dei 16 anni. L'inversione è a giornate intere: un solo giorno misto su tutti (nel 2004, quando metà del mese è in un verso e metà nell'altro).

## Proposta (da decidere, non applicata)
La differenza è la **larghezza fra i due prezzi senza segno**, scambio per scambio, poi tutto come nello strumento (mediana del minuto, media per giorno e ora). Non cambia la domanda. Dove la correzione va fatta lo decide la sessione principale: nello strumento comune, oppure solo in questa prova con le tabelle già pronte in `forex/ricerca/dati/p042/diagnosi_assoluta/`. Dopo il sì restano: tre operazioni a mano e il calcolo intero, una volta sola.

## Versioni provate
Nessuna. In `varianti.csv` ci sono due righe, A e B, «non calcolata».

## Risultati per versione e per anno, sensibilità, condizioni
Non calcolati.

## Controlli che si sono potuti fare
* **Orologio: passa.** Picco dell'ampiezza alle 9:54 o 9:55 in tutte le otto caselle (quattro periodi, estate e inverno). Anno per anno (informazione) il picco è 9:54-9:55 in 15 anni su 16; nel 2001 è alle 9:59.
* **Scambi e minuti hanno la stessa ora** (controllati giugno 2000, marzo 2001, 2002, 2006, 2012: combaciano senza spostamento).
* **Scadenze**: 1.119 fra il 30 maggio 2000 e il 31 dicembre 2015. Senza prezzo entro 5 minuti dalle 8:00, dal 2000 al 2015: 11, 20, 29, 3, 2, 2, 1, 1, 1, 0, 0, 0, 1, 1, 1, 1 (75 in tutto).

## Anomalie
* I prezzi a un minuto del 2000-2002 sono molto bucati: nella fascia 8-11 di Tokyo quasi nessun giorno del 2000 e solo circa un quarto dei giorni del 2001 ha almeno 150 minuti su 180. Le ampiezze e le uscite di quegli anni poggiano su pochi prezzi.
* In marzo e aprile 2002 gli archivi non hanno né giovedì né venerdì.
* Nel 2015 la differenza di marzo (0,42 punti base) è circa un quinto di quella del 2013-2014; il minimo sulla mediana dei 16 anni la alza.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
1. Va bene misurare la differenza come larghezza senza segno? Se sì, si corregge lo strumento comune `scarica.differenze` o solo il programma di questa prova?

## Non verificato
Nessuna condizione, nessuna spesa applicata a un'operazione, nessun controllo a mano. I conteggi sulle ore in cui la spesa va per 3 e sulle notti, promessi in `AMBIGUITA.md`, si fanno nel calcolo.

## Fatti per la scheda
* Negli archivi degli scambi di HistData (dollaro-yen) fino all'inizio di aprile 2009 le colonne di acquisto e di vendita sono invertite (in parte del marzo 2004 no): `scarica.differenze` lì dà valori negativi.
* Marzo e aprile 2002 di HistData (dollaro-yen) non hanno i giovedì né i venerdì.
