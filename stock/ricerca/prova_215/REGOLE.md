# Prova 215: il premio dell'attesa dei conti, sopra lo SPY

Scritta il 29 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare
* Nei giorni in cui una società deve pubblicare i conti il titolo in media sale: chi lo tiene si prende un rischio concentrato in pochi giorni e
  i piccoli compratori, attirati dalla notizia in arrivo, comprano. La parte opposta è chi vende prima dei conti per non correre quel rischio.
* Frazzini e Lamont, «The Earnings Announcement Premium and Trading Volume», 2007 (NBER, documento 13090): premio più forte nei titoli che agli
  annunci precedenti hanno avuto più volume del solito. Barber, De George, Lehavy e Trueman, «The earnings announcement premium around the globe», 2013.
* Contro: «The Disappearing Earnings Announcement Premium» (iimb.ac.in/ARC2020): il premio può essersi ridotto. I numeri degli studi sono coppie
  lunga e corta, qui si tiene solo il lato lungo.
* Parente: 195 (sceglie in base al livello atteso degli utili del trimestre). Domanda diversa: conta solo che l'annuncio sia atteso e quanto volume
  ha attirato in passato, non quanto la società guadagnerà. La 22 usa le stesse date degli annunci.

## Dati
* Date degli annunci: 8-K voce 2.02 da `data.sec.gov/submissions/CIK##########.json` (anche i file più vecchi elencati), con l'ora di accettazione.
  Controllo fatto: per Apple 37 annunci fra 2016 e 2024. Per il 2015 servono gli stessi moduli.
* Prezzi e volumi: barre giornaliere di Alpaca dal 2016 (copia in `stock/ricerca/dati/`), corrette con `rettifiche.correggi()`, barre a volume zero
  buttate, società legata con `legame.attacca()`, società uscite dalla borsa comprese. SPY con i dividendi.
* Solo dati fino al 31 dicembre 2024.

## Universo
Le 500 società americane con lo scambio mediano in dollari più alto nelle 63 sedute precedenti, rifatte ogni primo giorno del mese. Esclusi i
fondi quotati. Un solo titolo per società (il più scambiato).

## Segnale (noto quasi un anno prima)
* Giorno dell'annuncio: la prima seduta che può reagire (8-K accettato dopo le 16:00 di New York: seduta dopo). Per società si tiene il primo
  8-K 2.02 di ogni finestra di 45 giorni.
* Seduta attesa E: la prima seduta non prima di «giorno dell'annuncio di un anno fa + 364 giorni».
* Volume agli annunci: per ognuno degli ultimi annunci (fino a 8, almeno 3, ognuno con le sue 60 sedute prima), volume medio delle 3 sedute intorno diviso il volume medio delle 60
  sedute prima; si fa la media. Nel 2017 bastano i dati dal 2016.
* Si salta l'evento se la società ha già depositato un 8-K 2.02 fra E meno 45 giorni e le 15:45 del giorno di entrata.

## Entrata, uscita, quote
* Entrata all'asta di chiusura della seduta E−5, uscita all'asta di chiusura della seduta E+3. Date fisse, qualunque cosa succeda.
* I soldi vengono dallo SPY (venduto e ricomprato nella stessa asta). Niente debito, niente corti. Quota decisa all'entrata, senza ribilanci.
* **V1 (fissata)**: solo i titoli attesi nel terzo più alto del volume agli annunci (soglia calcolata quel giorno su tutte le 500); 2,5% del conto
  ciascuno. Se non basta la quota ancora in SPY, si divide quella rimasta fra le entrate del giorno.
* **V2**: tutti i titoli attesi, 1% ciascuno, stessa regola.

## Spese
Aste: scarto 0; 0,0043 $ per azione per lato; tassa SEC 20,60 $ per milione venduto; tassa FINRA 0,000166 $ per azione venduta (massimo 8,30 $);
commissione 0. Conto di 100.000 $. Accanto, solo come informazione: 0,02% per lato sulle prime 100 e 0,05% sulle altre, se l'asta non riuscisse.

## Lettura, scritta prima (periodo: 3 gennaio 2017 - 31 dicembre 2024)
La versione fissata V1 passa solo se:
1. rende più dello SPY degli stessi giorni e la discesa peggiore non è superiore;
2. le due probabilità di battere lo SPY sono tutte e due almeno 0,80 (`stock/README.md`; `ricerca/prova_001/esame.py` con `contanti=`,
   `sharpe_versioni=`, `n_versioni=2`);
3. segnale rimescolato: in 100 giri ogni evento si sostituisce con un titolo a caso delle 500 che quel giorno non è atteso, stessi giorni e
   quote; il punto 1 passa al massimo in 5 giri.
Accanto si riportano l'esame intero con gli anni e il t, V2, il numero di eventi per anno e la quota media fuori dallo SPY.

## 2025-2026 (solo dopo esame e revisione)
Stesso codice. Passa se rende più dello SPY con discesa non superiore; inoltre il guadagno sopra lo SPY è positivo e il suo Sharpe almeno la metà
di quello del 2017-2024.

## Cosa la farebbe fallire
Premio sparito o troppo piccolo rispetto al rischio di singolo titolo; guadagno che viene solo da un anno o da pochi titoli; rimescolato che
passa spesso (vuol dire che basta tenere titoli molto scambiati); annunci attesi male per cambi di calendario.

## Si consegna
`prova.py`, `varianti.csv`, `RISULTATI.md`, `risultati/`, `AMBIGUITA.md` con l'ora.

## Stima (non è un risultato)
Se riesce: da 1 a 4 punti l'anno sopra lo SPY. Probabilità di passare la lettura: circa 0,10 (studi vecchi, solo lato lungo).
