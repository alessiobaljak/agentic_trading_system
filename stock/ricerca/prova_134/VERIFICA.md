# Prova 134: verifica (22 dicembre 2026)
Fatta da chi ha calcolato la prova: non è la revisione.

## Dati
* Barre giornaliere Alpaca 2016-2024, rettificate e non: 6.373 tratti dopo la pulizia; 2.323 titoli usabili almeno un giorno; universo di
  1.000 titoli ogni giorno dal 2017.
* Società uscite con le barre, fra quelle dell'universo (`risultati/copertura_uscite.csv`): 68-83 l'anno su circa 2.000 (3,2-4,1%). Dal 2020 la
  maggior parte è un'acquisizione nota in Alpaca; prima del 2020 Alpaca ne registra pochissime. Dei 45 usciti o rinominati noti controllati
  manca solo LLL. Non c'è un elenco ufficiale di confronto: la completezza non è provata.
* Errori corretti, uno per riga, in `risultati/correzioni.csv` (scorpori, rettifiche oltre il 50% con prezzo vero fermo, frazionamenti non
  applicati, serie che passano a un'altra società, barre finte, simboli di collaudo). **Nessuna correzione cade dentro una posizione tenuta da
  V1-V6**: toccano solo segnali e classifica.
* Movimenti oltre il 60% rimasti: `risultati/da_guardare.csv`. Dentro posizioni tenute: CODX 11/3/2020, NVAX 2020-2021, CAR 2/11/2021, GME
  29/1/2021: movimenti veri.
* Uscite per titolo sparito in V1: 25, tutte acquisizioni (CA, AET, ESRX, MON, SGEN, PXD...) [Probabile: controllate a memoria].

## Conti (`verifiche_prova134.py`: 21 su 21)
* Motore su un mercato finto a mano: scarto zero (ingresso all'apertura dopo, stop che sale, uscita, costi, interessi, pesi).
* 8 operazioni vere rifatte con barre Alpaca riscaricate e codice separato: stesso giorno di uscita e stessa resa
  (`risultati/quadratura_a_mano.csv`): MRNA +738%, LLY +423%, NFLX +147%, BA +100%, SIGA -65%, EHTH -53%, MOS -47%, SHOP -38%.
* Nessuno sguardo avanti: con i dati tagliati al 30/6/2020, V1 e V4 sono identiche fino a quel giorno (scarto 1e-15). La pulizia usa invece
  informazioni sul giorno stesso e sulla serie intera (doppioni, tagli a mano): non è parte di questa prova sul futuro.
* Nessuna data dopo il 31/12/2024 nei dati salvati.
