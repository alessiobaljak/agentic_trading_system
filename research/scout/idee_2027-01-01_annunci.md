# Giro del 1° gennaio 2027, sera: le idee che aspettavano gli annunci di Binance

## Esito
Nessun file di regole scritto e nessuna delle prove 358-361 usata: nessuna delle idee ha insieme un perché forte e almeno 30 casi dimostrati in ogni anno 2021-2024.
Nessun rendimento guardato. Nessun risultato di altre strategie aperto. Nessun commit.

## Due comandi fermati dal blocco (`prove_indipendenti`)
Il blocco ha fermato tre comandi in tutto: uno di sola lettura dei file di metodo, che elencava anche le cartelle `research/programma7` e `research/scout`, e i due qui sotto. Non li ho riproposti in altra forma.
1. Conteggio per moneta dei tagli di garanzia (299 e 396) e delle nuove garanzie (413): leggeva solo gli annunci.
2. Conteggio delle operazioni per le monete sorelle (355), insieme a un elenco dei file di `research/programma7` e a una richiesta di prova sui dati al minuto.

Mi sembra un falso allarme (la causa non la conosco). Da controllare dalla sessione principale. La prova della disponibilità dei dati al minuto non è quindi fatta.

## Come sono stati contati i casi
Dai titoli e dai testi di `lettori.testi_annunci()` e `lettori.annunci()`, fino al 2024, con ricerche di parole: conteggi provvisori, non verificati a mano.
Un "caso" è, salvo dove scritto, una coppia moneta-annuncio con il perpetuo già quotato. Gli anni sono 2021 / 2022 / 2023 / 2024.

## Le idee, dalla stima più alta (stime mie, a giudizio)
| idea | casi per anno | se riesce, punti l'anno | probabilità | perché non ho scritto le regole |
|---|---|---|---|---|
| 355 monete sorelle | annunci di quotazione a pronti 79 / 19 / 18 / 23; con una sola categoria riconoscibile nel testo 40 / 9 / 8 / 13 | 3-8 | 5-8% | gli annunci sono meno di 30 dal 2022; le operazioni (più sorelle per annuncio) non sono contate |
| 383 moneta vendibile allo scoperto a pronti | 29 / 29 / 24 / 29 (perpetuo quotato da 7 giorni); 29 / 33 / 48 / 34 (senza giorni richiesti) | 2-6 | 5% | un anno sotto 30 in tutti e due i modi; con il perpetuo già quotato si poteva già vendere, quindi il perché è debole |
| 299 e 396 tagli del valore in garanzia | per moneta non contati; i testi che citano il rapporto di garanzia nel 2021 sono 3 | 2-5 | 5% | quasi certamente sotto 30 nel 2021 |
| 358 dopo la fotografia del regalo | fotografie annunciate almeno un'ora prima: 7 / 1 / 0 / 1 | 2-5 | 8% | troppo pochi; nel 2023 i titoli su regali, fotografie e distribuzioni sono in tutto 7 |
| 347 leva massima abbassata | coppie con cambio annunciato almeno un'ora prima e posizioni aperte toccate: 4 / 89 / 55 / 38 (anche aumenti: sono un massimo) | 2-5 | 3% | 2021 sotto 30; gli istanti distinti sono 2 / 22 / 23 / 9 |
| 406 coppie a margine tolte | 0 / 13 / 160 / 28 | 1-3 | 3% | tre anni sotto 30 |
| 408 passo di prezzo ridotto | 0 / 14 / 8 / 65 (richiesti 30 giorni di storia; nel 2021 i testi citano pochissimi perpetui) | 1-3 | 2% | sotto 30; nessuna direzione chiara |
| 413 nuove garanzie accettate | non contati | 1-2 | 2% | conteggio fermato dal blocco; spinta troppo debole per pagare le spese |
| 414 rinomine dei gettoni | 1 / 1 / 5 / 6 (solo sigle fra parentesi nel titolo); titoli in tutto 23 / 16 / 19 / 15 | 1-2 | 2% | troppo pochi |

## La sola che può valere un altro passo: 355
Perché: fra l'annuncio e l'apertura degli scambi la moneta nuova non si può comprare; chi ha fretta compra le simili e paga di più. È un ragionamento mio: non ho trovato studi che misurino il contagio alle monete simili, solo l'effetto sulla moneta quotata.
Che cosa serve per scrivere le regole: decidere se 30 casi si contano sugli annunci (allora non passa) o sulle monete sorelle comprate (allora va contato).
Bozza del disegno, da non calcolare: categoria presa dalle parole dell'annuncio (elenco fisso), sorelle = monete con la stessa categoria nel proprio annuncio precedente, al massimo 5 per volume, coperte con Bitcoin, entrata 5 minuti dopo l'annuncio, uscita all'apertura degli scambi della nuova (al massimo 24 ore). Dati al minuto da `data.binance.vision`.

## Note
- La 347 ha già regole pronte in `research/scout/regole_idea_347_leva_massima.md` (lette), senza numero di prova: i testi ora in casa non cambiano il motivo del rinvio per il 2021.
- Nessuna ricerca di video: il giro chiedeva solo regole di idee già in coda. Due ricerche sul web per i perché di 355 e 408.

## Fonti
- [Rockaway X, cosa succede alle monete quotate](https://rockawayx.com/insights/bullish-or-bearish-what-really-happens-when-tokens-list-on-a-cex)
- [The Tie, effetto di una quotazione](https://www.thetie.io/insights/what-does-an-exchange-listing-actually-deliver-in-2026)
- [Studio sul passo di prezzo](https://acfr.aut.ac.nz/__data/assets/pdf_file/0008/926567/Tick-size-paper.pdf)
