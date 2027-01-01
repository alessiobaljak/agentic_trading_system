# Prova 321: comprare chi è appena finito sotto il divieto di vendita allo scoperto, vendere chi l'ha sfiorato

Scritta il 1° gennaio 2027 da strategy-scout-azioni, prima di ogni calcolo di rendimento.

## Perché dovrebbe funzionare
Quando un titolo scende del 10% sulla chiusura del giorno prima, per il resto di quella seduta e per tutta la seguente chi vende allo scoperto non può più vendere al prezzo di chi compra: deve mettersi in fila e aspettare (regola SEC 201). Un pezzo della pressione in vendita sparisce d'un colpo, per legge. Il titolo che è sceso fin quasi lì, senza arrivarci, quella protezione non ce l'ha. Chi paga: chi vende il titolo protetto pensando che si muova come gli altri, e chi vende allo scoperto, costretto a rinunciare agli ordini immediati.

Fonte: Barardehi, Bird, Karolyi, Ruchti, «Are Short-selling Restrictions Effective?», OFR Working Paper 23-08, 11 ottobre 2023 (https://www.financialresearch.gov/working-papers/files/OFRwp-23-08-are-short-selling-restrictions-effective.pdf). Dal riassunto: confrontando i titoli dalle due parti della soglia nella stessa ora, con il divieto le vendite allo scoperto calano dell'8% e il rendimento giornaliero è più alto di 0,35 punti; l'effetto non torna indietro quando il divieto finisce.

Quello che **non** è verificato: gli anni del campione dello studio (la regola esiste dal 2011, quindi una parte del 2016-2024 può essere già stata vista dagli autori); quanta parte dell'effetto arriva il giorno dello scatto e quanta il giorno dopo. Altri lavori non trovano effetto sui rendimenti (per esempio gli atti del convegno EFMA 2018, Milano, documento 0026): è una prova con esito molto incerto.

Parenti per nome: le prove sulla ripresa dopo una pausa delle contrattazioni (282, 305). Domanda diversa: qui non c'è nessuna pausa, c'è un divieto che colpisce solo chi vende allo scoperto, e si confrontano titoli di qua e di là dalla soglia.

## Dati
1. **Elenco ufficiale dei divieti di Nasdaq** (dato mai usato), un file al giorno: `https://www.nasdaqtrader.com/dynamic/symdir/shorthalts/shorthaltsAAAAMMGG.txt`, colonne simbolo, nome, categoria di mercato, ora dello scatto. Gratuito, senza registrazione. Controllato il 1° gennaio 2027: risponde per gennaio 2016, gennaio 2017, febbraio 2018, marzo 2020, dicembre 2024. Contiene solo i titoli quotati al Nasdaq. Il file di un giorno contiene anche i divieti ereditati dal giorno prima (si riconoscono dalla data dello scatto).
2. Barre giornaliere e al minuto di Alpaca (prezzi grezzi), con minimo, dal 2016, anche per titoli usciti dalla borsa (richiesta con la data, `asof`). Fondo IWM per la versione C.
3. `barre_tutte.parquet` per il controvalore scambiato (non ha il minimo del giorno).
4. I file scaricati vanno in `stock/ricerca/dati/p321/` (c'è già `conta_casi.csv`).

## Universo
* Azioni ordinarie quotate al Nasdaq. Fuori: fondi quotati, diritti, unità, azioni privilegiate, titoli con diritto d'acquisto (dal nome nell'elenco e, per sicurezza, con un elenco proprio dei fondi).
* Un titolo conta come «del Nasdaq» il giorno t solo se è comparso in un file dell'elenco **prima** di t (nessuno sguardo in avanti). La stessa regola vale per i due gruppi.
* Chiusura del giorno prima di almeno 5 dollari; mediana del controvalore scambiato nei 20 giorni prima di almeno 5 milioni di dollari.
* Fuori chi ha un frazionamento o un raggruppamento quel giorno.

## Casi contati (senza guardare rendimenti)
41 giorni presi a passo fisso fra marzo 2016 e dicembre 2024: i divieti nuovi di azioni che passano i filtri, scattati entro le 10:55, sono in media 6 al giorno (mediana 5; almeno 3 in 73 giorni su 100). La fascia di profondità scritta sotto ne toglie una parte: dai soli file di prezzi già in casa (mancano molti titoli, quindi è un minimo) restano in media almeno 2, con almeno 2 casi in 59 giorni su 100. Il ricercatore riconta con i minimi veri prima di ogni rendimento, per anno e per i due gruppi.

## Segnale
Per la versione fissata, l'ora della decisione è le **11:00 di New York**; si usa solo quello che è noto alle 10:55.
* **Protetti**: nell'elenco con scatto di oggi entro le 10:55, e minimo fino alle 10:55 non più giù del 13% dalla chiusura di ieri.
* **Sfiorati**: non nell'elenco (né nuovo né ereditato), minimo fino alle 10:55 sceso almeno del 7% e meno del 10% dalla chiusura di ieri.
* Se in uno dei due gruppi ci sono meno di 2 titoli, quel giorno non si fa niente. Se sono più di 10, si tengono i 10 con la mediana del controvalore più alta.

## Entrata, uscita, quote, spese
* Alle 11:00 si comprano i protetti e si vendono allo scoperto gli sfiorati, a mercato (prezzo di apertura della barra delle 11:00).
* Uscita all'asta di chiusura dello stesso giorno (ordini inviati entro le 15:50).
* Dentro ogni gruppo quote uguali: 100% del conto diviso il numero dei titoli, al massimo 20% per titolo. Comprato più venduto al massimo 200% del conto. I due lati non hanno per forza la stessa somma (gruppi di grandezza diversa con il tetto del 20%): si riporta l'esposizione netta media; **se un lato vale meno dell'altro, il più grande si riduce alla somma del più piccolo** (conto sempre pari).
* Vendite allo scoperto solo in quote intere; conto di partenza 10.000 dollari; si dice quante posizioni non si aprono. Se alle 11:00 uno «sfiorato» è già a meno 10% o sotto, la sua vendita si salta (il divieto è appena scattato).
* Spese (`stock/README.md`): 0,05% per lato all'entrata a mercato su tutti e due i lati; all'asta nessuno scarto, ma 0,0043 dollari per azione per lato; tasse sulle vendite; prestito del 3% l'anno sul valore vero dei titoli venduti, contato un giorno per ogni operazione (prudente); accanto, solo come informazione, prestito zero, prestito cinque volte più caro e la versione senza i titoli che oggi Alpaca non segna come facili da prestare; interessi sui contanti come nell'esame.

## Le versioni (tre, fissata la A)
* **A (fissata)**: come sopra, dalle 11:00 alla chiusura dello stesso giorno.
* **B**: stessa coppia di gruppi decisa alle 15:45 (scatti e minimi fino alle 15:45), entrata all'asta di chiusura di t, uscita all'asta di chiusura di t+1 (il giorno in cui il divieto vale per tutta la seduta). Vendita saltata se alle 15:50 lo sfiorato è già a meno 10%.
* **C**: come A, ma al posto degli sfiorati si vende il fondo IWM per la stessa somma dei protetti.

Nessun altro valore di soglie, ore, quote o filtri si prova.

## Il conto a mente (versione A)
Se lo studio ha ragione e tutto l'effetto arrivasse dopo le 11:00: 0,35 punti meno 0,10 di spese = 0,25 punti per operazione; circa 180 giorni con operazioni l'anno, per circa il 70% del conto per lato: circa 30 punti l'anno. Se ne resta solo metà, circa 9 punti, sotto lo SPY di un anno medio. Arriva al traguardo solo se la parte dell'effetto dopo l'entrata è grande.

**Anno in cui la borsa scende forte**: il conto è pari (comprato e venduto per la stessa somma, di notte niente) e può chiudere in guadagno.

## La lettura, scritta prima
Periodo di sviluppo: dal 1° gennaio 2016 al 31 dicembre 2024. La versione A passa solo se **tutte** queste cose sono vere:
1. **Criterio del proprietario**: rende più dello SPY (rendimento totale) degli stessi giorni, con una discesa peggiore non superiore.
2. Le **due** probabilità di battere lo SPY almeno 0,80 (`stock/README.md`): lo Sharpe sopra quello dello SPY, e la serie differenza con lo sconto per le versioni di questa prova (`stock/ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. **L'esame intero** (`stock/ricerca/giudizio.py`): probabilità almeno 0,80, t robusto da 3, **nessun anno del 2016-2024 in perdita** contando il guadagno oltre gli interessi sui contanti.
4. **Segnale rimescolato**: ogni giorno le etichette «protetto» e «sfiorato» si ridistribuiscono a caso fra i titoli dei due gruppi di quel giorno, tenendo i numeri; 1.000 giri; il criterio del punto 1 passa al massimo in 5 giri su 100.

Accanto, solo come informazione: la differenza di rendimento fra i due gruppi prima delle spese, per anno; la stessa differenza nelle ore prima dello scatto (non deve essere spiegata solo dalla diversa profondità del calo: si riporta il calo medio alle 10:55 dei due gruppi).

Il segnale non viene da un modello stimato.

## Il periodo chiuso
Si apre solo se la A passa tutto e il revisore dice PASS. Stesso codice. Per passare la A deve rendere più dello SPY degli stessi giorni con una discesa non superiore; in più, rendimento netto positivo, Sharpe almeno la metà di quello del periodo di sviluppo e discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
* L'effetto non c'è, o avviene nei primi minuti dopo lo scatto, prima delle 11:00.
* La differenza è più piccola delle spese (0,10 punti per coppia di ordini a mercato).
* I protetti, caduti più in basso, continuano a scendere più degli sfiorati (cattive notizie più grosse).
* Troppo pochi giorni con almeno 2 titoli per gruppo.
* Un guadagno concentrato solo nel marzo 2020.

## Controlli dei dati prima di ogni rendimento
* Quanti giorni di borsa non hanno il file dell'elenco (se più di 3 su 100, fermarsi).
* Per 100 casi a caso: il minimo al minuto di Alpaca è davvero almeno il 10% sotto la chiusura di ieri prima dell'ora dello scatto scritta nell'elenco (se meno di 90 tornano, fermarsi e scriverlo).
* Quanti simboli dell'elenco non si legano a una serie di prezzi, per anno.

## Nota della sessione (1° gennaio 2027, prima di ogni rendimento; non cambia segnale, versioni né lettura)
* **Ritmo verso il sito di Nasdaq**: un file ogni 6 secondi, nome di programma generico, un solo scarico alla volta. Se il sito rifiuta (403 o una pagina al posto dell'elenco) si aspetta 10 minuti; dopo tre rifiuti di fila ci si ferma e lo si scrive nel rapporto. Non si usano altri nomi, indirizzi o
  trucchi per passare. Lo scarico si fa in un processo staccato che riprende da dove era.
* **Simboli**: quelli dell'elenco sono i simboli di quel giorno, quindi verso Alpaca si chiede con `asof` alla data; quelli di `barre_tutte.parquet` sono di oggi, quindi senza `asof` (vedi `stock/README.md`). Il legame fra i due si controlla su prezzo di chiusura e scambi del giorno.
* **Scarto**: nel conto che decide resta quello scritto; accanto, solo come informazione, 0,15% per lato, perché si entra poche ore dopo un crollo del titolo.
* **Ordine dei passi**: prima l'elenco e i controlli dei dati, poi i conteggi per anno, poi i rendimenti.
