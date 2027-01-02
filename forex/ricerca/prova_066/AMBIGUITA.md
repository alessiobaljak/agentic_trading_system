# Prova 066: ambiguità chiuse prima di ogni rendimento

Scritte il 2 gennaio 2027 alle 09:56 UTC. Regole: `forex/ricerca/prova_066/REGOLE.md` (salvate in git, ultimo salvataggio del file b76926a4). Nessuna di queste cambia la domanda: è la lettura più ovvia e più prudente.

## Stati ed eventi
1. Compratore e venditore di ogni soglia hanno ciascuno il proprio stato (verso, estremo, riferimento), perché le soglie storte dipendono dai pezzi di ciascuno.
2. Partenza: primo minuto del 2015, verso «su», estremo e riferimento = prima chiusura. Gli ordini cominciano dal giorno di scambio del 1° gennaio 2016 (dalle 17:00 di New York del 31 dicembre 2015).
3. Dentro il minuto lo stato si aggiorna seguendo la candela: se chiude sopra l'apertura prima il minimo e poi il massimo, altrimenti il contrario. Al massimo un evento al rialzo e uno al ribasso. Dopo un cambio di verso l'estremo è il livello e segue subito il resto dello stesso minuto.
4. Le soglie storte e la quota si calcolano sui pezzi aperti alla chiusura del minuto prima. I = somma delle quote (pezzo intero = 1), fattore dell'indicatore compreso.
5. Ordini di chiusura: si confronta il livello del prossimo evento con il prezzo pagato (o incassato) del pezzo e con la soglia storta di quel momento, con una tolleranza di un miliardesimo.
6. Indicatore L: una serie per coppia e per soglia, comune a compratore e venditore, con la stessa regola dentro il minuto; si usa il valore alla chiusura del minuto prima. H1 e H2 ricalcolati con tutte le cifre. Gli eventi del 2015 contano per riempire i 50.

## Riempimento e spese (dove sta ogni spesa del README)
7. Riempimento: acquisto se minimo × (1 + s) <= livello × (1 − s); vendita se massimo >= livello × (1 + s); s = `spese.differenza` del minuto, con le ore per 3. Si paga o incassa il livello.
8. Differenza e commissione: dentro i prezzi (il livello di chi compra è un prezzo d'acquisto), una volta per giro, all'ora in cui si compra. Per il conto «prima delle spese» il costo è quantità × livello × s/(1+s) di ogni acquisto. Nel motore `motore.py`.
9. Ore per 3: 5 minuti da 8:30, 10:00, 14:00 di New York; 7:00 di Londra (dal 2020), 9:30 di Londra (prima), 12:00 di Londra; 13:45 (fino a giugno 2022) o 14:15 di Francoforte; e 5 minuti dall'annuncio di ogni riunione di `banche_centrali.csv` per le coppie con quella valuta. La commissione non si moltiplica (`spese.differenza`). In `dati066.py`.
10. Allargamento fra le 16:55 e le 17:00: già dentro `spese.differenza`.
11. Scarto di prezzo: nessuno sugli ordini a limite (regole); si paga solo nella chiusura a mercato del 31 dicembre 2024 (`spese.scarto`). In `motore.py`.
12. Acquisti in attesa fra le 16:55 e le 18:00 di New York: non eseguiti, né per aprire né per richiudere un venduto; l'evento avanza lo stesso. Le vendite restano.
13. Interessi e margine: `spese.notte` sul valore netto di ogni coppia alle 17:00, notte tripla compresa; solo nei giorni di `calendario()` (25 dicembre e 1° gennaio non si contano, come gli strumenti comuni). Parte dei tassi e margine tenuti separati. In `motore.py`.
14. Lira (solo le 48 e le coppie da sole): conto in più con 20 punti l'anno in più sul netto venduto di lire (USDTRY, EURTRY comprate), accanto.
15. Guadagno in dollari: al cambio del momento in cui si conta (minuto dell'uscita, o le 17:00). La quantità di un pezzo è 20 $ × quota al cambio del momento dell'entrata.
16. Valutazione dei pezzi aperti: i comprati al prezzo di vendita, i venduti al prezzo d'acquisto (vendita × (1 + s) del minuto).
17. Contanti fermi: nessun interesse. Protezioni: la regola non ne ha. Prezzo mancante: niente eventi; si usa l'ultimo prezzo per valutare.

## Leva, serie, gruppi
18. Leva: tutte le coppie insieme, minuto per minuto, in una sola simulazione. Prima di aprire un pezzo: somma dei valori netti per coppia (prezzi del minuto, più le aperture già accettate nello stesso minuto) diviso il conto alla chiusura del minuto prima; se il pezzo aumenta la somma e la porta oltre 5, l'ordine è saltato e contato. Le chiusure non si fermano mai. A parità di minuto, le coppie in ordine alfabetico.
19. Serie: conto di oggi / conto di ieri − 1, conto = 10.000 $ + guadagni chiusi e aperti − interessi, alle 17:00 di New York di ogni giorno di `calendario()`.
20. Ogni coppia da sola: conto proprio di 10.000 $, stesse unità da 20 $ e stesso limite di 5 volte (le regole fissano l'unità, quindi non si usa la posizione pari a 1 volta il conto del README). `sharpe_versioni` = i 48 Sharpe.
21. Le 48 accanto: solo la versione fissata, con le spese normali; anche B e C sul gruppo delle 48 non si calcolano.
22. Spese doppie: versione fissata rifatta con la differenza doppia (anche nella condizione di riempimento). Non è una versione in più; si scrive nel registro come controllo.
23. 15 gennaio 2015: conto a parte su EURCHF e USDCHF, stati avviati sul 2013, pezzi aperti dal 2014, senza interessi, differenza di gennaio 2016 (`spese.differenza` non ha anni prima).
24. Netto per valuta: somma, con segno, del valore delle coppie che la contengono, massimo guardato ogni minuto.

## Aggiunte
* 2 gennaio, 10:05 UTC: la sessione principale ha corretto le ore delle riunioni giapponesi in `forex/ricerca/banche_centrali.csv`. Il calcolo intero era a metà (2015-2020), senza rendimenti letti: interrotto e rifatto da capo con il file nuovo (punto 9).
* Precisazione al punto 18: la somma controllata usa il netto della coppia prima delle chiusure dello stesso minuto; verificato che dopo ogni apertura che aumenta il netto la leva è al massimo 5,000.
