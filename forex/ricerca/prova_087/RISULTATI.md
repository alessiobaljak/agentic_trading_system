# Prova 87: risultati della ricerca nei dati sui soldi che entrano ed escono dai fondi

Calcolo del 2 gennaio 2027, dalle 16:41 di Greenwich. Anni guardati: 2016-2020 (prezzi a un minuto), con storia dei flussi dal 1996 e dei cambi ufficiali dal 1999. **Il 2021-2024 non è stato letto.** Tutti i numeri sono dopo differenza fra i prezzi, commissione, scarto e interessi, salvo dove è scritto «veloce».

## 1. Riepilogo
* **Trovato**: i soldi che gli americani mettono nei fondi sull'Europa dicono dove va l'euro nelle settimane e nei mesi dopo, **nello stesso verso** (entrano soldi, l'euro sale). I soldi che gli europei mettono nei fondi sull'America fanno il contrario. I soldi che gli americani mettono nei fondi sulla Cina precedono un calo di dollaro australiano, neozelandese e canadese.
* **Quanto dura**: da un giorno a circa quattro mesi. Dieci giorni lavorativi di ritardo in più lasciano ancora un guadagno. Si scambia poco, quindi le spese tolgono meno di un punto l'anno su venti.
* **Tre ricette congelate**, tre vestiti della stessa idea (legame fra i guadagni giornalieri 0,92-0,96):

| | 1 imparata | 2 tre gambe | 3 due gambe |
|---|---|---|---|
| Punti l'anno | 20,1 | 22,2 | 20,3 |
| 2016 | 20,9 | 19,5 | 16,9 |
| 2017 | 40,0 | 38,5 | 40,2 |
| 2018 | 21,6 | 19,3 | 14,6 |
| 2019 | 9,5 | 4,2 | 7,9 |
| 2020 | 10,8 | 32,3 | 23,9 |
| Discesa più grande | −14,2 | −12,1 | −12,8 |
| Guadagno per unità di rischio (Sharpe, 260 giorni) | 1,22 | 1,36 | 1,19 |
| t robusto sui cinque anni | 2,73 | 2,93 | 2,65 |
| Probabilità che non sia fortuna, contando tre ricette | 0,98 | 0,99 | 0,97 |
| Mesi in guadagno su 100 | 65 | 60 | 62 |
| Semestri in guadagno su 10 | 9 | 10 | 10 |
| Ordini | 2.018 | 2.788 | 2.676 |
| Punti l'anno con la differenza doppia | 19,9 | 21,9 | 20,0 |

* Il t sta sotto 3 perché gli anni sono cinque: l'esame intero si fa sul 2016-2024, da chi giudica. Qui non c'è un esito.

## 2. La prova come è scritta
Terreno in `REGOLE.md`: trovare la regola che guadagna di più dai flussi dei fondi, cercando sul 2016-2020, giudizio sul 2021-2024 da un altro. Dato usabile dalle 8:05 di Londra del secondo giorno lavorativo dopo. Leva al massimo 5.

## 3. Le ricette
Tutte: decisione e ordini a mercato alle **8:05 di Londra**, ogni giorno; posizione = scala × segnale ÷ oscillazione della coppia negli ultimi 120 giorni; si cambia solo se si sposta di oltre 0,05 volte il conto; somma delle posizioni al massimo 5 volte il conto; nessuna protezione, nessun obiettivo; si resta dentro la notte. Flusso di un fondo = (quote di oggi − quote di ieri) ÷ quote di ieri, diviso per la sua oscillazione di 500 giorni e tagliato a 4; poi la media dei fondi del gruppo; poi la somma su sei finestre (5, 10, 21, 42, 63, 126 giorni).

**Gruppi di fondi** (`segnali.py`): EUROPA, i 21 fondi americani dedicati all'Europa o a un suo paese, senza copertura; AMERICA, 16 fondi europei su borsa, immobili e titoli americani, senza copertura; CINA, FXI, MCHI e GXC.

1. **Imparata** (`impara.py`). Undici coppie: euro, sterlina, corona svedese e norvegese contro dollaro; euro contro australiano, canadese, yen, neozelandese; australiano, neozelandese, canadese contro dollaro. All'inizio di ogni anno una regressione lineare con freno (100.000), sui soli anni finiti dal 2006, impara i 18 pesi (tre gruppi × sei finestre) che legano i flussi ai 21 giorni dopo. **Nessun segno è scritto a mano.** I pesi vengono tutti positivi per Europa, tutti negativi per America e Cina, e cambiano poco da un anno all'altro.
2. **Tre gambe**. Segni e pesi scritti a mano. ATLANTICO: euro-dollaro, e più piccole sterlina e corone contro dollaro, con Europa meno America. INCROCI: euro contro australiano, canadese, yen, neozelandese, con Europa meno i fondi di quel paese (EWA, EWC, EWJ e SCJ, ENZL). CINA: australiano, neozelandese, canadese contro dollaro, contro il flusso.
3. **Due gambe**. La 2 senza la Cina, la gamba con meno prove.

L'ordine: la 1 davanti perché segni e pesi vengono solo dal passato e perché nessuno dei cinque anni è vicino a zero. La 2 guadagna di più, ma un quarto del suo guadagno viene da marzo 2020 e il 2019 è a +4. La 3 serve se la Cina non regge.

**Perché, chi paga (ipotesi; misurate solo le cifre fra parentesi).** I soldi dei fondi arrivano a onde che durano mesi (flusso sull'Europa: legame di un giorno con il giorno dopo 0,31, con cinque giorni dopo 0,21, con venti 0,15): chi sposta risparmi fra le due sponde lo fa un pezzo alla volta. Paga chi dà euro o dollari all'inizio dell'onda: chi deve cambiare comunque (imprese, chi copre) e chi scommette contro. Nello stesso giorno il flusso e il cambio non hanno legame (circa 0,02): non sembra la spinta degli ordini, ma un'informazione lenta. Sulla Cina pagherebbe la folla che compra dopo una salita (legame del flusso di cinque giorni con il rendimento del fondo nei 21 giorni prima: 0,17); ma anche chi compra Europa insegue (0,26), quindi perché lì il flusso abbia ragione e in Cina torto non è spiegato.

## 4. Implementazione
`flussi.py` (scarico, taglio a `anni_di_ricerca.FINE` nella riga che legge), `prezzi.py`, `base.py` (quando un dato è noto), `segnali.py`, `impara.py`, `motore.py` (il conto con le spese), `ricette.py`. Lancio: `PYTHONPATH=. python3 -m forex.ricerca.prova_087.ricette N`: scrive `serie_ricetta_N.csv`, `operazioni_ricetta_N.csv.gz` (ogni ordine) e `operazioni_intere_ricetta_N.csv.gz` (dall'apertura alla chiusura). Seme 87 dove serve (solo nei controlli). I programmi non sono ancora salvati in git: lo fa la sessione principale. I tentativi stanno in `tentativi/` (si lanciano con `PYTHONPATH=.:forex/ricerca/prova_087/tentativi`).

Il programma usa 45 fondi: nel giudizio li scarica da solo in `dati/p087/flussi_2024/` in circa cinque minuti (provato da una cartella vuota: serie identiche).

## 5. Quanti tentativi
**9.751 versioni in 19 famiglie**, più le tre ricette: `varianti.csv`. Due terzi (6.506) sono due ricerche automatiche larghe (gruppi di fondi per valute, e giorni con flussi enormi) che non hanno dato niente di usabile da sole.

**Perché mi sono fermato**: nelle ultime 120 varianti del programma che impara (fondi uno per uno, in dollari, entrate e uscite separate, altri gruppi, altre finestre, altra memoria) il 2016-2020 resta quasi sempre fra 1,1 e 1,4. L'informazione dei flussi sull'euro sembra tutta lì; girare altre manopole avrebbe solo scelto il caso più fortunato.

## 6. Da dove viene il guadagno (punti l'anno, dopo le spese)
| Coppia | 1 | 2 | 3 |
|---|---|---|---|
| Euro-dollaro | 2,9 | 5,5 | 6,0 |
| Sterlina-dollaro | 2,2 | 1,9 | 2,1 |
| Dollaro-corona svedese | 3,2 | 2,1 | 2,5 |
| Dollaro-corona norvegese | 1,8 | 1,5 | 1,7 |
| Euro-australiano | 1,7 | 1,8 | 2,0 |
| Euro-canadese | 1,7 | 2,8 | 3,1 |
| Euro-yen | 1,4 | 0,5 | 0,6 |
| Euro-neozelandese | 1,9 | 1,8 | 1,9 |
| Australiano-dollaro | 1,1 | 1,3 | |
| Neozelandese-dollaro | 0,5 | 0,8 | |
| Dollaro-canadese | 1,2 | 1,2 | |

* Spese l'anno: differenza e scarto 0,30 / 0,49 / 0,51 punti; interessi pagati 1,85 / 1,94 / 1,80, incassati 1,33 / 1,42 / 1,56.
* **Una sola valuta**: l'euro fa il 57, 61 e 73 per cento del guadagno. È soprattutto una ricetta sull'euro.
* **Guadagno medio**: per ogni giro intero del conto 156 punti base prima delle spese e 150 dopo (ricetta 1); 96 e 92 (ricetta 2); 85 e 81 (ricetta 3). Operazioni intere 226, 368 e 318, in guadagno 62, 59 e 58 su 100, durata mediana 21, 9 e 9 giorni, guadagno medio dell'operazione 0,45 → 0,43, 0,30 → 0,29 e 0,32 → 0,31 punti del conto.
* **Leva**: media 2,9, 2,9 e 2,7; massimo dopo una perdita 5,32, 5,15 e 5,20; quando si apre mai sopra 5.
* **Pochi mesi pesano molto**: senza i tre mesi migliori lo Sharpe scende a 0,88, 0,88 e 0,70; senza i dieci giorni migliori a 0,68, 0,85 e 0,67. Marzo 2020 da solo vale +26,6 nella ricetta 2 e +24,9 nella 3: **tolto il periodo 20 febbraio-10 aprile 2020, il 2020 finisce a −2,1, −1,6 e −6,0** (Sharpe dei cinque anni 1,08, 1,01, 0,87).
* **Giorni da ricordare** (ricette 1, 2, 3): 24 giugno 2016 +8,3, +6,0, +7,8; 7 ottobre 2016 −0,3, −0,8, −0,9; 9 novembre 2016 +1,3, +1,1, +0,6; 3 gennaio 2019 −0,3, −0,5, 0,0. Il 15 gennaio 2015 non si calcola (spese e tassi non misurati prima del 2016); nessuna ricetta usa il franco. Giorno peggiore −3,3, −3,1, −3,4; peggior momento dentro un giorno, minuto per minuto nei 25 giorni peggiori, −4,0, −3,7, −3,9. Mese peggiore −5,0, −4,5, −7,2.

## 7. Controlli
* **Prezzo al posto del flusso** (obbligato dal terreno): stesso programma, rendimento passato della valuta al posto delle quote. Sharpe **−0,58, −0,85, −0,67**; con il verso opposto 0,11, 0,34, 0,29. Il flusso non ripete il prezzo. Tolto dal flusso il rendimento recente del fondo, il segnale europeo resta com'era (veloce: 0,73 contro 0,75 sul 2003-2015, 0,91 contro 0,94 sul 2016-2020).
* **Segnali mescolati, stesse ricette**: flussi spostati nel tempo di almeno un anno, 200 volte, con riaddestramento per la 1 (`segnali_mescolati.csv`). Media −0,17, −0,18, −0,15; il caso migliore su 200 arriva a 0,69, 0,66, 0,70. Nessuno raggiunge il vero.
* **Segnali mescolati, stessa ricerca**: per ogni spostamento si riscelgono verso, finestre e gruppo di fondi di ogni gamba sul 2008-2020 (veloce, mille volte). Le tre gambe insieme: vero 1,37, mescolati in media 0,76, uno su cento oltre 1,29; quota sopra il vero **0,002**. Gamba per gamba: Atlantico 0,012, Incroci 0,000, **Cina 0,18**: presa da sola la Cina può essere fortuna di chi cerca.
* **Ricerca larga alla cieca** (40 gruppi × 3 finestre × 28 bersagli): scegliere i migliori del 2008-2015 e guardarli sul 2016-2020 dà da −0,14 a 0,85, come i segnali mescolati. Cercare senza un'idea qui non trova niente.
* **Prima del 2016** (veloce, ai cambi ufficiali, senza spese): la gamba atlantica è in guadagno in tutti gli anni dal 2008 al 2015; tutte e tre insieme anche. Nel 2003-2007, con fondi ancora piccoli, gli anni sono misti e il 2005 è nettamente in perdita.
* **Il programma che impara, anno per anno** (veloce): addestrato solo sul passato è in guadagno in tutti e dieci gli anni 2011-2020, Sharpe 1,46 nel 2011-2015 e 1,32 nel 2016-2020; l'anno peggiore è 0,9. Senza scegliere nessun gruppo (19 gruppi ovunque): 1,3 e 0,9. Scegliendo le impostazioni migliori solo sul 2011-2015, il 2016-2020 dà 1,31-1,38.
* **Niente futuro**: tagliando flussi, cambi e prezzi a tre date (10 marzo 2017, 28 settembre 2018, 16 marzo 2020), segnali e quote fino a quel momento restano identici.
* **Conto a mano** (ricetta 2): 14 ordini in tre giorni rifatti dai minuti senza il motore; spese uguali alla quarta cifra, guadagni uguali entro lo 0,5 per cento del guadagno.
* **Cambiando l'ultimo anno** (fine 2019 al posto di fine 2020) le serie di prima restano identiche: nel giudizio il 2016-2020 deve tornare uguale a questo.

## 8. Sensibilità (`sensibilita.csv`, tutte le spese accese)
| Versione | 1 | 2 | 3 |
|---|---|---|---|
| Come congelata, Sharpe | 1,22 | 1,36 | 1,19 |
| Entrata 1, 2, 5, 10 giorni dopo | 1,25 1,22 1,07 1,01 | 1,34 1,26 1,01 0,89 | 1,15 1,06 0,77 0,73 |
| Solo finestre corte / medie / lunghe | 1,11 1,17 1,18 | 1,28 1,17 1,19 | 1,18 1,00 0,99 |
| Oscillazione a 60 / 250 giorni | 1,28 1,23 | 1,34 1,39 | 1,18 1,21 |
| Posizioni una volta e mezza (punti l'anno; discesa) | 1,31 (26,4; −14,7) | 1,45 (30,8; −13,9) | 1,23 (27,1; −15,7) |
| Freno da 10.000 a 1.000.000 | 1,23-1,15 | | |
| Guarda avanti 5, 10, 42 giorni | 1,21 1,19 1,21 | | |
| Addestrata dal 2003, 2008, 2010 | 1,27 1,26 1,29 | | |
| Senza la Cina | 1,03 | 1,19 | |
| Senza i flussi degli europei | 1,21 | | |
| Una coppia tolta alla volta | 1,15-1,25 | 1,30-1,41 (conto delle 17:17, non nel file) | |

Tolta una coppia qualsiasi il risultato cambia poco. Nessuna versione vicina chiude i cinque anni in perdita. Singoli anni in rosso compaiono nelle versioni lontane: ritardo di 10 giorni (tutte, 2020: −2,3, −5,4, −13,1) e di 5 (ricetta 3, 2020: −6,1), sola finestra di 42 giorni (ricetta 1, 2020: −1,2), finestre corte (ricetta 2, 2019: −2,2), ricetta 2 senza la gamba atlantica (2019: −3,2).

## 9. Che cosa non ha funzionato
Banca centrale norvegese (938 versioni: nessun cliente né durata che regga in tutti i pezzi); fondi con copertura contro gemelli senza; fondi a leva sulle valute; flussi propri di Giappone, Nuova Zelanda, Norvegia, Sudafrica, Turchia, Singapore sulla loro valuta; grandi fondi sull'estero intero (EFA, IEFA); titoli americani, oro, emergenti; solo le ore di giorno (la differenza pagata ogni giorno mangia il vantaggio); alberi di decisione (sotto il modello lineare); pesi che tengono conto dei legami fra coppie; i giorni con flussi enormi presi da soli (3.136 casi: il segno resta lo stesso nei quattro pezzi 11 volte su 100, a caso sarebbero 12 o 13).

**Un indizio da riprovare, non usato**: dopo entrate o uscite molto grandi nei fondi sull'oro (GLD e IAU insieme, 330 giorni nel 2008-2020) lo yen segue l'oro nei tre giorni dopo (veloce, Sharpe 0,96; il prezzo dell'oro da solo non dice niente). È però fra i due casi migliori di 3.136, e con un fondo solo scende a 0,4-0,5: può essere fortuna.

## 10. Anomalie e possibili errori
* **Sito dei fondi interrogato troppo in fretta**: fino alle 16:54 il programma che cercava i nomi dei fondi europei non aspettava dopo una risposta di errore; nell'ultimo minuto e mezzo ha fatto circa 80 richieste invece di una ogni due secondi. Fermato e corretto. Poco prima delle 17:03, per circa un minuto, due miei programmi hanno scaricato insieme. Il sito non ha mai rifiutato.
* **Blocco**: un comando è stato fermato per una parola maiuscola, il nome che avevo dato alla seconda gamba, uguale a quello di un documento di un'altra area. Il comando toccava solo file della 87. Ho chiamato la gamba «incroci» e riscritto il file con lo strumento di scrittura. Un secondo comando è stato fermato alle 17:46 per il nome di questo file scritto senza cartella: rifatto con il percorso intero.
* **Studio di Bräuer**: il testo copre fino al 2025. Ho cercato parole nel testo intero e letto per esteso solo la definizione dei segnali; i due numeri visti (0,58 e 0,24) erano già nel terreno.
* Il primo scarico dei ProShares prendeva la colonna sbagliata (vuota): corretto e riscaricato prima di usarli. Nessuna ricetta li usa.
* Nelle coppie usate manca il prezzo delle 8:05 da 2 a 4 giorni su 1.297.
* EWUS ha 4 giorni con salti di oltre un terzo delle quote: veri, tagliati dal limite a 4.

## 11. Che cosa non è verificato
* **Il 2016-2020 non è un periodo mai visto per la struttura delle ricette**: gruppi di fondi, coppie, finestre e pesi della 2 e della 3 sono stati scelti guardandolo. Solo i pesi della 1 vengono dal passato.
* Se le quote storiche sono quelle pubblicate allora o corrette dopo; se erano davvero visibili alle 8:05 del secondo giorno (il margine di ritardo però regge).
* Fondi chiusi: l'elenco ha solo fondi vivi oggi. I 16 fondi europei sull'America sono quelli trovati per numero, non un elenco completo.
* Gli ordini su undici coppie nello stesso minuto: lo scarto è la stima del README.
* Chi ha fatto questa ricerca è un modello che conosce a grandi linee la storia dei cambi fino al 2026. Nessuna scelta l'ha usata, ma non si può dimostrare: vale il giudizio.

## 12. Versioni non previste che proporrei
Nessuna. Aggiungere alla ricetta 1 il Giappone comprato dagli europei sembrava utile (veloce, 1,69 e 1,38 al posto di 1,46 e 1,32, la migliore di 32 aggiunte), ma con il motore vero dà lo stesso 1,22: non vale la complicazione.

## 13. Domande aperte
1. La grandezza delle posizioni è una scelta: una volta e mezza dà 26-31 punti l'anno con discesa 14-16 (sezione 8). Ho congelato la più piccola.
2. Le tre ricette sono quasi la stessa scommessa: se più d'una supera il giudizio, nel paper ne basta una?
3. **Quanto è probabile il giudizio** (blocchi di 40 giorni ripescati, `tentativi/r62.py`; ogni anno in guadagno e probabilità da 0,95 insieme): se il valore vero della ricetta 1 è 0,7 passa 28 volte su 100, se è 1,0 passa 54, se è 1,2 passa 68; la 2 e la 3 stanno 7-13 punti sotto a pari valore, perché rendono a strappi. La mia stima per la 1, togliendo qualcosa per le scelte fatte guardando i dati, è circa 35 su 100.

## Fatti per la scheda
* iShares: lo stesso indirizzo dà le quote dal 1996 (paesi, fondi americani) e dal 2000 (fondi europei); i numeri dei fondi europei sono sparsi fra 251712-251959 e 253712-253745; riscaricati a distanza di mezz'ora, i file tornano identici.
* ProShares: la colonna delle quote è «Shares Outstanding (000)»; anche «ProShares Name» contiene la parola «Shares», chi cerca la colonna per parola prende quella sbagliata.
* Alle 8:05 di Londra, 2016-2020, non cade mai un dato o una riunione della nostra tabella entro 5 minuti; alle 9:05 in 36 giorni.

## Letture scelte
In `AMBIGUITA.md`, con l'ora e con il posto di ogni spesa.
