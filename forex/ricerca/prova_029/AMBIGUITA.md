# Prova 029: letture delle regole, chiuse prima di ogni rendimento

Ora di Greenwich, 1° gennaio 2027. Scritte alle 14:32, prima di aprire un prezzo del 2000-2012.

1. **Ora dell'annuncio.** Le pagine storiche e i comunicati fino al 2012 non scrivono l'ora. Uso 14:15 di New York; 12:30 nei giorni con conferenza stampa (comunicato della banca del 24 marzo 2011, e pagine della conferenza per 2011 e 2012: 8 riunioni). L'ora non cambia entrata e uscita: serve al controllo dell'orologio e alla divisione prima e dopo.
2. **15 settembre 2003**: riunione di un giorno aggiunta per discutere la comunicazione; conta il 16. Le conferenze telefoniche restano fuori. Totale: 104 riunioni, 8 l'anno.
3. **Controllo dell'orologio, soglia fissata prima.** Per ogni coppia e anno: (a) `scarica.controlla_ora` non si ferma; (b) la candela di un minuto più ampia fra le 12:00 e le 16:00 di New York cade fra 2 minuti prima e 10 minuti dopo l'ora dell'annuncio in almeno metà delle riunioni che hanno prezzi. Se manca una delle due, la coppia in quell'anno resta fuori (quota ferma). Se restasse fuori tanto da cambiare la domanda mi fermo.
4. **Giorno di scambio prima**: il giorno precedente del calendario (lunedì-venerdì senza 25 dicembre e 1° gennaio), come nella prova 28.
5. **Prezzi**: entrata all'apertura del primo minuto dalle 16:00, entro 5 minuti; uscita al primo prezzo dalle 16:00 del giorno della decisione, anche in ritardo (le notti in più si contano).
6. **Differenza**: due volte la media di `spese.differenza` alle 16:00 di New York su tutti i giorni di scambio 2016-2024 (un numero per coppia; il ricarico è dentro e si raddoppia anche lui). Messa sul prezzo di chi compra, una volta per giro.
7. **Scarto**: due volte `spese.scarto` su ogni ordine (entrata e uscita).
8. **Ore per tre**: le ore fisse della scheda valgono; nessuna cade alle 16:00 di New York, quindi toccano solo ordini in ritardo. Il calendario delle altre banche centrali non c'è per questi anni. Fra le 16:55 e le 17:00 si aggiunge il doppio dell'allargamento di chiusura.
9. **Spese triple**: tre volte la misura di differenza e scarto al posto di due volte. Per prudenza riporto anche tre volte quelle già raddoppiate (sei volte la misura). Interessi invariati. Informa soltanto.
10. **Interessi**: (tasso della valuta comprata meno venduta, meno 0,75%) su 360, tripla il mercoledì, giovedì per USDCAD, per ogni notte fra il giorno di scambio dell'entrata e quello dell'uscita. Tasso noto il giorno prima.
11. **Euro**: tasso principale (minimo di partecipazione dal giugno 2000, fisso prima) fino al 31 ottobre 2008 compreso, poi tasso sui depositi. **Yen**: dove la fonte non ha un tasso (aprile 2001 - febbraio 2006) 0%.
12. **Versione B**: tasso della valuta strettamente più alto di quello americano, quello noto il giorno dell'entrata; se nessuna, l'evento vale zero.
13. **Dollari**: guadagno nella seconda valuta riportato in dollari con le chiusure del giorno di scambio precedente, come nella prova 28.
14. **Criterio 2**: "per unità di conto investita" = guadagno dell'evento diviso la somma delle quote presenti; media sugli eventi. "Prima delle spese" = solo movimento del prezzo (senza differenza, scarto e interessi). Gli altri giorni: tutti i giorni del calendario che non sono di decisione programmata, stesse ore, stesse coppie disponibili; t semplice di Welch fra le due medie.
15. **Anno in perdita**: somma dei giorni o conto composto non positivo.
16. **Coppia da sola**: 1 volta il conto (scelta fissa dell'area).

## Fermata alle 14:35 (chiusa dalla sessione principale: vedi l’aggiunta in fondo a `REGOLE.md`)
Il controllo dell'orologio, preso alla lettera (lettura 3), toglie gran parte del 2000-2005 per motivi che non sono un orologio sbagliato. La scelta cambia gli anni giudicati: nessun rendimento calcolato. Dettagli in `RISULTATI.md`.

## Dopo l'aggiunta alle regole (scritte dopo il controllo a mano di tre operazioni, prima del calcolo intero)
La fermata è chiusa dall'aggiunta in fondo a `REGOLE.md`: la lettura 3 non decide più (resta per il confronto accanto sulle 62 coppie-anno).
17. Riunioni senza prezzi (2000): contano zero, anche nella media per evento (lettura alla parola, la più prudente). Per simmetria contano zero anche gli altri giorni senza prezzi. Accanto, le medie sui soli giorni con prezzi.
18. Confronto sulle 62 coppie-anno: le riunioni senza nessuna coppia non entrano nelle medie; un anno senza operazioni si scrive a parte e non conta fra quelli in perdita.
19. Prima e dopo l'annuncio: si divide al primo prezzo dall'ora dell'annuncio; le due parti sommate danno il guadagno prima delle spese.
20. Ore per tre: valgono anche i 5 minuti attorno agli annunci del calendario (tocca solo ordini in ritardo).

## Dove sta ogni spesa
Differenza, scarto, ore per tre, chiusura: `motore.operazione`. Interessi: `motore.notte`. Margine 0,75%: `spese.MARGINE_BASE`. Ricarico: dentro `spese.differenza`.
