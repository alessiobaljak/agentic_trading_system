# Prova 027: letture chiuse prima di ogni rendimento

Scritto il 1° gennaio 2027 alle 14:23 UTC, prima di ogni rendimento calcolato.

## Dati controllati
* Prezzi al consumo (Banca dei regolamenti internazionali, indice 2010=100, serie mensile 1996-2024): 19 paesi tutti presenti, nessun mese mancante. Sono quelli **di oggi** (rivisti), non quelli pubblicati allora.
* Australia e Nuova Zelanda sono trimestrali, ripetute nei tre mesi del trimestre: si usa il trimestre finito almeno 4 mesi prima, mai il mese preso da solo (darebbe un trimestre non ancora finito).
* Cambi della Banca centrale europea dal 4 gennaio 1999 al 31/12/2024; peso messicano dal 2008 e lira turca dal 2005: bastano per le finestre del 2016-2024 (da metà 2010). Il controllo 2005-2015 usa solo le 10 valute.
* Tassi: per il 2016-2024 `spese.tassi()`; prima del 28 dicembre 2015 la stessa fonte (Banca dei regolamenti internazionali, euro = depositi della Banca centrale europea), spostata di un giorno. Lo yen manca nella fonte da aprile 2001 a febbraio 2006 (si mette 0) e da maggio 2013 al 2015 (si mette 0,05, come `prepara_tabelle.tassi`).
* Tutti i file sono stati tagliati al 31/12/2024 appena letti.

## Segnale
1. Giorno del segnale: l'ultima data del mese nel file dei cambi europei. Cambio = dollari per unità.
2. Forza: prodotto degli 11 mesi dalla fine di m-12 alla fine di m-1 di (1 + variazione del cambio del mese + (tasso valuta - tasso americano alla fine del mese prima)/12), meno 1. Dollaro 0.
3. Valore: media dei cambi giornalieri con data dopo t-66 mesi e fino a t-54 mesi; inflazione a 5 anni = log(indice p / indice p-60 mesi), p = ultimo mese (o trimestre) finito e non successivo a m-4; quella americana con il suo p mensile. Dollaro 0.
4. Interessi: `spese.tassi()` nel giorno del segnale (già spostato di un giorno).
5. Posti in ordine crescente (il punteggio più alto ha il posto più alto), pari merito con la media (punteggi arrotondati alla dodicesima cifra). Peso = posto meno media, comprati che sommano 1 e venduti 1. Tre stili con un terzo (B: due stili con un mezzo), via il dollaro, somma dei valori assoluti = 3.

## Esecuzione e conto
6. Primo giorno di `calendario()` del mese, prima candela a un minuto dalle 10:00 di Londra (apertura del minuto); se quel giorno non ce n'è, la prima dopo.
7. "Si scambia solo la variazione": si porta ogni posizione dal suo valore di quel momento al nuovo valore voluto (peso x conto di quel momento). Fra un mese e l'altro la quantità resta ferma.
8. Chiusura finale il 31/12/2024 all'ultimo minuto prima delle 17:00 di New York; la notte del 31 non si conta.
9. Valutazione ogni giorno di `calendario()` alla chiusura delle 17:00 di New York (`dati.giorni`); se manca il prezzo si tiene l'ultimo. Rendimento del giorno = guadagno / conto della chiusura prima. Conto 10.000 $.

## Dove sta ogni spesa di forex/README.md
* Differenza fra acquisto e vendita: `spese.differenza` al momento dell'ordine, su ogni quantità di coppia **comprata** (comprese le chiusure di chi è venduto). Il ricarico 0,01% e l'allargamento 16:55-17:00 sono dentro la funzione.
* Scarto: `spese.scarto` su ogni ordine, comprato o venduto.
* Notizie forti: differenza e scarto per 3 se l'ordine cade entro 5 minuti dalle ore fisse del README o da una riunione di `banche_centrali.csv`.
* Interessi della notte e margine dell'intermediario (0,75%, 2%, 4%): `spese.notte` per ogni notte, sul valore in dollari della posizione alla chiusura; tripla mercoledì (giovedì per USDCAD e USDTRY).
* Lira venduta: nelle coppie da sole anche il conto con 20 punti in più l'anno sulle notti in cui si è venduti in lire.
* Cambio legato, interessi sui contanti fermi: non si contano. Singapore: tasso stimato in `tassi.csv`.
* Ordini a limite, stop, protezioni, candele di ore: non ce ne sono.

## Altre letture
10. Gli stili da soli: stessa ricetta con un solo stile, scalato a 3; informano, non entrano nel conteggio delle versioni.
11. Coppie da sole: posti fra le 17 valute (dollaro e lira compresi), punteggio = media dei tre posti; ogni mese la posizione è riportata a 1 volta il conto (niente se pari). Senza regola le coppie con corona danese o dollaro di Hong Kong: EURDKK, USDDKK, USDHKD (3); restano 45. `sharpe_versioni` = gli Sharpe delle 45. Incroci: guadagno nella seconda valuta portato in dollari con il cambio del giorno prima.
12. Differenza doppia: solo `differenza` per 2.
13. Controllo 2005-2015: prezzo di mezzo europeo; ordine al cambio del primo giorno europeo del mese; differenza = 2 x la media per coppia di `spese.differenza` alle 10:00 di Londra dei primi del mese 2016-2024; scarto x 2; margine dell'intermediario x 2 (la differenza fra i tassi resta quella vera); giorni lun-ven senza Natale e Capodanno, cambio dell'ultimo giorno pubblicato; si parte col segnale di dicembre 2004 e si chiude a fine 2015. Il 15 gennaio 2015 si guarda qui.
