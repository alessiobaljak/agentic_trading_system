# Prova 217: il regista delle 12 strategie del paper (quando usare una e quando un'altra)

Idea del proprietario: «voglio che per le strategie in paper, anche quelle con anno in perdita, tu cerchi di capire come poterle usare tutte insieme (vuol dire fare in modo di
decidere quando usare una e quando un'altra)». Scritte il 29 dicembre 2026, prima di ogni calcolo.

**Avvertenza di chi scrive**: il blocco della regola di pietra ha impedito di leggere `STRATEGIE.md` di questa cartella. Le regole non dipendono dal contenuto delle 12 strategie:
quello che serve dalla scheda e dal codice è elencato nella sezione 2 e si scrive in `AMBIGUITA.md`, con l'ora, **prima di ogni rendimento**. La sessione principale controlla,
prima di salvare, che nulla qui contraddica la scheda.

## 1. Perché dovrebbe funzionare
* Il rendimento recente di una strategia sistematica ha avuto un legame con quello successivo: Gupta e Kelly, «Factor Momentum Everywhere», Journal of Portfolio Management, 2019
  (65 fattori, ognuno acceso o spento in base al proprio passato); Ehsani e Linnainmaa, «Factor Momentum and the Momentum Factor», Journal of Finance, 2022.
* Le quote uguali sono un confronto difficile da battere: DeMiguel, Garlappi e Uppal, «Optimal Versus Naive Diversification», Review of Financial Studies, 2009. Per questo il regista
  si misura contro le 12 sempre accese.
* Portare il rischio a un livello scelto con la volatilità recente: Moreira e Muir, «Volatility-Managed Portfolios», Journal of Finance, 2017.
* Gli studi riguardano fattori e periodi lunghi, non queste 12 strategie su pochi anni: l'effetto può non esserci.

Parenti, solo per nome: prova 48, azioni 120, azioni 203. Domanda diversa: con le 12 strategie del paper, fisse, decidere ogni mese quali usare fa meglio che usarle tutte sempre e
meglio dello SPY?

**Limite da scrivere in cima ai risultati**: le 12 sono state scelte per il paper da chi conosceva il loro passato. Il confronto con lo SPY sul 2016-2024 è quindi gonfiato; il
confronto più pulito è regista contro 12 sempre accese, che partono dallo stesso insieme.

**Regola di pietra**: questa prova usa per sua natura le serie delle altre strategie, su richiesta del proprietario. Chi ha scritto le regole non le ha viste; le legge solo chi
calcola, dopo il salvataggio delle regole. Niente si cambia dopo averle aperte, salvo le chiusure della sezione 2 fatte prima di ogni rendimento.

## 2. Le serie
Le 12 serie giornaliere nette indicate in `STRATEGIE.md`, tutte e sole, una versione per strategia (quella che la scheda indica; se ne indica più di una, ci si ferma).
Solo date fino al 31/12/2024, tagliate al caricamento.

Per ogni strategia, dalla scheda e dal codice, in `AMBIGUITA.md` prima di ogni rendimento:
1. `L` = esposizione lorda massima che può avere sul proprio capitale, di giorno o di notte (lunghi più corti, in valore assoluto): il più alto dei due. Se non è scritta né si
   ricava dal codice, ci si ferma;
2. la convenzione della data (da quale momento a quale momento va il rendimento datato t). Il rendimento datato t deve finire entro l'apertura di t+1: se finisce dopo, ci si ferma;
3. se la serie accredita gli interessi sui contanti fermi (sì o no);
4. quali costi ha dentro (spese e scarto, prestito dei corti, debito). Devono essere quelli di `stock/README.md` (debito 6,75% l'anno su 360 giorni, prestito dei corti 3%). Se
   sono diversi e il codice ha il costo come parametro, la serie si rigenera in `stock/ricerca/dati/p217/` con i costi giusti ed è quella che si usa; se il codice non lo permette,
   si usa com'è e la differenza va fra i problemi Alti del rapporto. Se la serie è senza costi, ci si ferma.

**Calendario**: i giorni di borsa di SPY. Prima del suo primo giorno una strategia non esiste. Dopo il primo giorno, una data mancante vale 0; si riporta quante sono, e se una
serie ne ha più del 2% ci si ferma.
**Disponibile**: al giorno della decisione ha almeno 252 rendimenti. Vale per tutte le versioni, anche quella a 63 giorni. Così le serie che cominciano più tardi (per esempio la
176, nel 2018, e la 13, a fine 2016) entrano solo quando hanno un anno di storia; prima non stanno nel regista né nel confronto in parti uguali.
**Inizio del periodo giudicato**: la prima decisione di fine mese in cui almeno 8 strategie su 12 sono disponibili; uguale per tutte le versioni e i confronti; fine 31/12/2024.
I rendimenti prima servono solo ai segnali.

## 3. La regola del regista
**Quando decide**: alla chiusura dell'ultimo giorno di borsa del mese (D). Usa solo rendimenti datati fino a D-1. Le quote nuove valgono per i rendimenti datati dal secondo giorno
di borsa del mese nuovo (D+2); il rendimento di D+1 ha ancora le quote vecchie. Una volta al mese, non di più.

**Accesa o spenta**: la strategia disponibile è **accesa** se il suo rendimento composto degli ultimi N giorni (fino a D-1) supera quello dei contanti negli stessi giorni
(`stock/ricerca/contanti.py`); per le serie che non accreditano interessi (punto 3 della sezione 2) se supera zero. Altrimenti è spenta: quota zero.

**Quote** `w`: in parti uguali fra le accese, `w = 1/numero di accese`, ma **al massimo 25% a strategia**. Quello che avanza resta in contanti e prende il tasso dei contanti.
Nessuna accesa: tutto in contanti. Ogni strategia usa la sua fetta di capitale con la sua leva interna, esattamente come nella sua serie. Posizioni opposte di due strategie non
si compensano (lettura prudente).

**Moltiplicatore del conto** `m` (versioni con rischio dello SPY): `m` = volatilità di SPY degli ultimi 63 giorni fino a D-1, divisa per la volatilità negli stessi giorni del
paniere con le quote `w` appena decise (contanti compresi). Se una strategia del paniere non ha 63 giorni non può succedere (ne ha almeno 252). Se la volatilità del paniere è
zero, `m = 1`. Poi il tetto qui sotto. Versioni senza: `m = 1`, poi il tetto.

**Tetto di leva 2, giorno e notte**: `m` effettivo = il minore fra `m` e `1,9 / somma(w_i × L_i)` (margine di 0,1). Si usa sempre la `L` massima, quindi vale anche di notte. Ogni
giorno, alla chiusura, con le fette scivolate coi prezzi: se `somma(fetta_i × L_i) / patrimonio > 2`, tutte le fette si riducono in proporzione fino a 1,9 dal giorno di borsa dopo,
pagando le spese di cambio.

**Prestito**: se la somma delle fette `m × w_i` supera il patrimonio, sull'eccesso si paga il 6,75% l'anno su 360 giorni di calendario (notti e feste comprese). Se sta sotto, il
resto prende il tasso dei contanti. Si aggiunge ai costi già dentro le serie.

**Spese di ogni cambio**: `0,05% × somma su i di |fetta nuova_i − fetta vecchia scivolata_i| × L_i`, sul patrimonio, nel giorno in cui il cambio prende effetto. Vale per regista e
confronti, anche per il solo ribilanciamento mensile. Il conto non va mai sotto zero: se un giorno il patrimonio arriva a zero la versione è bocciata.

## 4. Le versioni (4, nessun'altra)
| Versione | N (giorni) | Moltiplicatore |
|---|---|---|
| **A (fissata)** | 252 | rischio dello SPY |
| B | 252 | nessuno (`m = 1`) |
| C | 63 | rischio dello SPY |
| D | 252, ma quote fra le accese in proporzione a 1/volatilità a 63 giorni (tetto 25% per strategia, l'eccedenza ridistribuita fra le altre accese, il resto in contanti) | rischio dello SPY |

## 5. I confronti
1. **SPY comprato e tenuto**, dividendi compresi, da chiusura a chiusura, stessi giorni.
2. **Le 12 sempre accese in parti uguali**: tutte le disponibili, `w = 1/numero di disponibili`, senza scegliere mai; stesso moltiplicatore, tetto, spese, prestito e date della
   versione con cui si confronta (A, C, D contro quello con rischio dello SPY, parti uguali; B contro quello con `m = 1`).

## 6. La lettura (scritta prima)
La versione A passa se sono vere **tutte**, sul periodo giudicato 2016-2024:
1. **criterio del proprietario**: rendimento annuo composto (totale) sopra lo SPY e discesa massima non peggiore;
2. **meglio delle 12 sempre accese**: rendimento annuo composto più alto, Sharpe oltre i contanti più alto e discesa massima non peggiore;
3. **le due probabilità di battere lo SPY almeno 0,80**, con `stock/ricerca/prova_001/esame.py`:
   a. `esame(x, confronto=spy, contanti=c, sharpe_versioni=S, n_versioni=4)` → `confronto_spy.probabilita_di_battere_lo_spy`; `S` = gli Sharpe oltre i contanti di A, B, C, D;
   b. `d = x − spy` (serie differenza), `esame(d, sharpe_versioni=Sd, n_versioni=4)` → `esame.sconto.probabilita`; `Sd` = gli Sharpe delle quattro differenze;
4. **esame intero**: il risultato della chiamata 3a dato a `stock/ricerca/giudizio.py` `giudizio()` deve dire «passa» (al massimo un anno in perdita oltre gli interessi, t robusto
   da 3, probabilità con lo sconto da 0,80, netto positivo). Gli anni parziali contano come anni;
5. **decisioni rimescolate**: 100 giri, seme 217. In ogni giro si permutano a caso fra i mesi decisionali le righe intere «accese/spente» della versione A; una strategia non ancora
   disponibile nel mese di arrivo resta spenta; poi quote, moltiplicatore, tetto e spese come sopra. Le condizioni 1, 2 e 3 (con `Sd` e `S` in cui solo A è sostituita dal giro)
   devono risultare tutte vere in **al massimo 5 giri su 100**. Si riporta anche in quanti giri lo Sharpe rimescolato supera quello vero (informazione, non condizione).

B, C e D si riportano tutte, con le condizioni 1-4, ma non possono prendere il posto di A.

## 7. Il 2025-2026
Si apre solo se A passa tutta la sezione 6 e il revisore scrive PASS, con lo stesso codice (i segnali usano i dati del 2024 come storia), dal 1° gennaio 2025 all'ultimo mese
intero disponibile. Passa se: rende più dello SPY con discesa non peggiore; rende più delle 12 sempre accese; Sharpe oltre i contanti almeno la metà di quello del periodo
giudicato.
**Per queste 12 strategie il 2025-2026 è già stato visto**: un esito buono non è una conferma indipendente. La conferma vera è in avanti, nel paper, dopo.

## 8. Cosa la fa fallire
Una sola condizione della sezione 6 falsa. In particolare: se A non fa meglio delle 12 sempre accese, il regista non serve, anche se batte lo SPY. Nessuna finestra, soglia, quota o
tetto si ritocca dopo i risultati: ogni modifica è una prova nuova.

## 9. Si riporta accanto (non cambia il verdetto)
* per ogni strategia: in quanti mesi è disponibile, in quanti accesa, quota media e contributo al rendimento; contanti medi;
* per anno: rendimento di A, B, C, D, dei due confronti a parti uguali e dello SPY; anni in perdita oltre gli interessi;
* cambi l'anno (accensioni più spegnimenti), capitale scambiato l'anno, spese e prestito in punti l'anno; `m` medio e massimo, giorni in cui il tetto ha agito;
* **A senza ciascuna delle 12** (12 ricalcoli con 11 strategie, stesso inizio del periodo, soglia di disponibilità invariata a 8): rendimento, discesa, Sharpe, e lo stesso per le
  parti uguali. Sono controlli, non versioni: non si possono scegliere. Se togliendone una A smette di battere lo SPY, va fra i problemi Alti;
* la correlazione fra le 12 serie nel periodo giudicato.

## 10. Consegna
In questa cartella: codice, `AMBIGUITA.md`, `varianti.csv` (A, B, C, D), risultati e rapporto di al massimo 25 righe con ogni condizione e il suo numero e «esame intero: passa» o
«esame intero: no». Per il paper o il demo servirebbe poi una regola scritta sugli ordini (orari di ogni strategia, ordini che si sommano): non fa parte di questa prova.

## 11. Controllo della sessione principale prima di salvare (29 dicembre 2026, nessun rendimento guardato)
Confrontate con `STRATEGIE.md`: nessuna contraddizione, nessuna regola cambiata. La scheda dà già una serie per strategia, la convenzione della data della 176 (giorno della chiusura d'entrata, finisce all'apertura
dopo: ammessa) e dove i contanti sono dentro. Restano da ricavare dal codice e da scrivere in `AMBIGUITA.md`: la data della 13, la leva `L` della 61, e i costi di 60, 61 e 116, che la scheda non riporta.
