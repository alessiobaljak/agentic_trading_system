# Prova 029: contro il dollaro nel giorno della decisione americana, verificata sul 2000-2012

Scritta il 1° gennaio 2027 dalla sessione principale, prima di ogni calcolo su quegli anni. **Detto subito**: la regola è quella della prova 28, identica, e si è deciso di verificarla dopo averne visto il 2016-2024 e il 2013-2015. Qui la si prova su tredici anni che nessuna prova del forex ha guardato. Attenzione: sono anni che l'articolo da cui viene l'idea ha studiato (1994-2013), quindi passare qui è il **minimo**, non una prova nuova; non passare la chiude.

## Perché dovrebbe funzionare
Chi il giorno di una decisione incerta tiene valute estere invece di dollari si prende un rischio e viene pagato. Fonte: Mueller, Tahbaz-Salehi, Vedolin, «Exchange rates and monetary policy uncertainty», Journal of Finance, 2017.

## Dati
* **Riunioni programmate** della banca centrale americana 2000-2012, data e ora dell'annuncio, dal sito della banca (`federalreserve.gov/monetarypolicy/fomc_historical.htm` e pagine degli anni). Quelle d'emergenza (per esempio gennaio e ottobre 2008, 2001) restano fuori. Per le riunioni di due giorni conta il secondo. Si salva in `calendario.csv` con l'indirizzo, prima di ogni prezzo.
* **Prezzi a un minuto** HistData 2000-2012 delle nove coppie, già scaricati dove la fonte li ha (`dati.minuti(coppia, [anni])`); alcune coppie cominciano dopo. Prima di tutto si controlla l'orologio di ogni coppia e anno con `scarica.controlla_ora` e con gli annunci stessi (la candela più grande del pomeriggio deve cadere al minuto dell'annuncio): se un anno non torna, quell'anno resta fuori e si scrive.
* **Tassi ufficiali** 2000-2012 dalla stessa fonte di `prepara_tabelle.tassi`, usati dal giorno dopo; euro: tasso principale fino a ottobre 2008, poi tasso sui depositi; yen senza tasso obiettivo: 0%.

## La regola (identica alla prova 28)
Euro, sterlina, yen, franco, dollaro canadese, australiano, neozelandese, corona svedese e norvegese contro dollaro. Si vendono dollari alle **16:00 di New York del giorno di scambio prima** della decisione, si esce alle **16:00 del giorno della decisione**. Entrata entro 5 minuti, altrimenti quella coppia si salta; uscita al primo prezzo dopo. Somma 3 volte il conto in parti uguali: **un terzo del conto per coppia**, anche se qualcuna manca (le quote delle mancanti restano ferme). Nessuna protezione.
* **A (decide)**: tutte le coppie presenti.
* **B (accanto)**: solo le valute con tasso ufficiale più alto di quello americano il giorno dell'entrata; 3 volte il conto in parti uguali fra loro, al massimo 1 volta per coppia.

## Spese (prudenti: in quegli anni non sono misurate)
Differenza: **due volte** la media 2016-2024 di `spese.differenza` della coppia alle 16:00 di New York; scarto: due volte `spese.scarto`; interessi: differenza dei tassi meno 0,75% l'anno, su 360, tripla il mercoledì (giovedì per USDCAD). Accanto: lo stesso conto con spese triple.

## Cosa deve succedere (scritto prima)
È **confermata** solo se, per la versione A sul 2000-2012, tutte e tre:
1. guadagno netto positivo dopo tutte le spese;
2. guadagno medio **prima** delle spese almeno **0,07%** per evento e per unità di conto investita, e più alto di quello degli altri giorni alle stesse ore con un t semplice della differenza da **1,65** in su;
3. al massimo **4 anni in perdita su 13**.
Se ne manca anche una sola: **non confermata**, l'idea si chiude, niente ritocchi.
Se è confermata va dal revisore, insieme alla prova 28. Poi la sessione mette tutti gli anni uno accanto all'altro e chiede al proprietario.

## Accanto, senza decidere
Ogni anno, per A e B; per evento prima e dopo le spese; le due metà 2000-2006 e 2007-2012; le nove coppie da sole; gli altri giorni; la parte prima dell'annuncio e quella dopo; la perdita peggiore dentro il giorno; gli eventi migliori e peggiori (quanto pesano i cinque migliori).

## Cosa la fa fallire
Una riunione d'emergenza contata per sbaglio; l'orologio sbagliato di un anno; il guadagno tutto da cinque eventi o da una valuta.

## Aggiunta del 1° gennaio 2027, prima di ogni rendimento: come si legge il controllo dell'orologio
Chi calcola si è fermato perché il controllo, preso alla lettera, toglieva 34 coppie-anno su 96 senza che l'ora fosse sbagliata (la fonte nel 2000-2002 apre la domenica alle 19:00, nel 2004-2005 ha prezzi sparsi di sabato). Nessun rendimento era stato calcolato. La sessione principale ha misurato l'ora in un modo indipendente, `forex/ricerca/orologio_bce.py`: il prezzo contro il cambio ufficiale della Banca centrale europea delle 14:15 di Francoforte. In tutti gli anni 2000-2012 e in tutte le nove coppie lo spostamento migliore è fra 0 e 10 minuti, d'estate e d'inverno (`orologio_bce.csv`).
* **Decide questo controllo**: entrano tutti i tredici anni e tutte le coppie-anno che hanno prezzi. I prezzi isolati a mercato chiuso li toglie `dati.pulisci`. Le tre condizioni restano quelle scritte sopra, parola per parola.
* Il 2000 comincia quando comincia la fonte (30 maggio): le riunioni senza prezzi contano zero, l'anno conta come anno.
* **Accanto, senza decidere**: le stesse tre condizioni sulle sole 62 coppie-anno della lettura alla lettera (`orologio.csv`, colonna `dentro`).
