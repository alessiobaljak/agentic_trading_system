# Prova 275 (TM): la tendenza di ogni moneta per confermare gli acquisti e le vendite di G1

Regole della sessione principale del 19 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
Il proprietario (19 dicembre 2026): «prova anche a capire se per quelle monete che vorresti comprare e vendere non riesci ad analizzare il
trend [...] da capire se confermare l'acquisto o la vendita in quel giorno». Nel 2021 i giorni in perdita di G1 vengono soprattutto dalle
monete vendute che salgono (366 delle 504 peggiori dei giorni in perdita erano vendute, `analisi_2021/riassunto_2021.json`). G1 sceglie le
monete solo dal funding: non guarda dove va il prezzo. La prova 45 ha messo un filtro di tendenza a 20 giorni su F5 (settimanale) e ha
peggiorato (Sharpe 1,02 contro 1,93, per i lati con 0-2 monete); su G1, che decide ogni giorno, non è mai stato provato.

## La strategia e il motore
G1 **al 300%** con lo stop del conto vero, dal motore orario della prova 257 (`research/programma7/duecentocinquantasettesima.py`, punti 1-15
della sua sezione «Chiuso prima del calcolo»), senza le regole di uscita della 257. Il motore si copia nel file della prova. Senza il filtro,
deve ridare `risultati_duecentocinquantasettesima/base_G1.csv.gz` (capitale finale entro lo 0,1%).

## Le tendenze (note alle 00:00 UTC del giorno k: solo righe del pannello prima del giorno k)
Con `C` le chiusure del pannello e `i` l'indice del giorno k, per ogni moneta:
* **T1** la media dei 20 giorni: segno di `C[i-1] − media(C[i-20..i-1])` (come la prova 45);
* **T2** i 7 giorni: segno di `C[i-1]/C[i-8] − 1`;
* **T3** la media dei 50 giorni: segno di `C[i-1] − media(C[i-50..i-1])`;
* **T4** la candela del giorno prima: segno di `C[i-1]/C[i-2] − 1`.
Una tendenza che non si può calcolare (moneta troppo giovane, dati mancanti) vale «d'accordo» (la moneta non si filtra).

## I modi
* **e, solo le entrate** (come la 45, `research/programma6/quarantacinquesima.py`, `pesi_banda_tendenza`): una moneta **entra** nel lato comprato
  solo con la tendenza su, nel venduto solo con la tendenza giù; chi è già dentro resta con la banda di sempre;
* **s, sempre**: ogni giorno si tolgono dal lato comprato le monete con la tendenza giù e dal venduto quelle con la tendenza su, anche se
  erano già dentro (la banda decide chi è candidato, la tendenza chi resta);
* **m, a metà**: come **s**, ma la moneta contro la tendenza tiene metà del suo peso invece di uscire.
Dopo il filtro i pesi di ogni lato si rifanno come in G1 (inverso della volatilità dei 30 giorni, somma 1 per lato). **Se un lato resta con
meno di 5 monete, quel giorno il filtro su quel lato non si applica** (il difetto della 45: lati di 0-2 monete con tutto il peso).

4 tendenze × 3 modi = **12 varianti**.

## Come si sceglie (solo sul 2021) e come si prova (sul 2022-2024)
Come la prova 274 (`DUECENTOSETTANTAQUATTRESIMA.md`): si sceglie la variante con il rendimento composto più alto sul 2021 (a parità entro 0,1
punti quella che toglie meno monete), si scrive la scelta, poi sul 2022-2024 contro G1 senza il filtro, stesso motore e stessi costi, passa
se:
1. il rendimento composto del 2022-2024 è più alto di G1, e più alto in almeno 2 dei 3 anni;
2. lo Sharpe dei giorni del 2022-2024 non è più basso di quello di G1;
3. la somma delle perdite dei giorni in perdita del 2022-2024 è più piccola di quella di G1;
4. la discesa più grande (chiusure orarie) sul 2021-2024 non è più profonda di quella di G1 di oltre 3 punti;
5. l'esame in vigore sul 2021-2024, con le 12 varianti nel conto, e nessun anno negativo.
Si scrivono anche per tutte le 12: il rendimento di ogni anno, le monete tolte in media per lato e per giorno, quanto pesano le monete
contro la tendenza nelle perdite di G1 (lato venduto e lato comprato separati) e la differenza settimana per settimana contro G1.

## Il periodo chiuso
Solo il periodo di sviluppo, fino al 31 dicembre 2024 (`research/VAULT.md`). Una variante che passa i punti 1-5 va dal revisore; il periodo
chiuso si apre una volta sola, con lo stesso codice.

## Cosa si consegna
`research/programma7/duecentosettantacinquesima.py`, `RISULTATI_DUECENTOSETTANTACINQUESIMA.md`, `risultati_duecentosettantacinquesima/` con le
serie dei giorni (`giorni_<tendenza>_<modo>.csv.gz`, colonne `rendimento` e `capitale_fine_giorno`) e
`research/trials/duecentosettantacinquesima.csv` (una riga per variante). A schermo al massimo 20 righe.

## Conto delle prove
12 varianti, una famiglia: «la tendenza del prezzo come filtro delle scelte del funding», accanto alla prova 45 (F5).

## Chiuso prima del calcolo (verifica di strategy-researcher, 19 dicembre 2026; letture della sessione principale)
Si accettano **tutte le 14 proposte** di `verifica_duecentosettantacinquesima.md`, così come sono scritte lì (quel file fa parte delle
regole). Le principali:
1. Nei modi **s** e **m** lo stato della banda è quello di G1 puro (`pesi_banda` della 257): il filtro tocca solo i pesi del giorno. Nel
   modo **e** lo stato porta il filtro, come nella 45 (chi non entra non è nello stato).
2. Regola dei 5: in **e** si conta lo stato del lato dopo le entrate filtrate (sotto 5, quel giorno le entrate di quel lato non si
   filtrano); in **s** le monete che restano; in **m** le monete d'accordo con la tendenza. I due lati sono indipendenti.
3. In **m**: coefficiente 1 per le d'accordo e 0,5 per le contro, per l'inverso della volatilità, poi somma 1 per lato.
4. Tendenza non calcolabile (un valore mancante nella finestra) o segno 0: vale «d'accordo». È una scelta voluta, diversa dalla 45.
5. Base: `regola=None, stop=True, restart="giusto"`, 1.456 giorni, capitale finale entro lo 0,1% di `base_G1` (×17,096).
6. Misure con `metriche` della 257; il 2022-2024 dalla stessa corsa continua del 2021-2024; perdite = somma dei rendimenti negativi dei
   giorni; parità del 2021 entro 0,1 punti percentuali, poi chi toglie meno monete, poi l'ordine T1-T4 ed e, s, m.
7. Esame: `asticella.esame` con le 12 serie settimanali (lunedì-lunedì) e la sola variante scelta come candidata.

## Il periodo chiuso, aperto per decisione del proprietario (19 dicembre 2026, prima di aprirlo)
Dopo i risultati e la revisione (`audits/reports/2026-12-19-PROVA275.md`, PASS tecnico con due problemi Alti), alla domanda «Apro il periodo chiuso
2025-2026 per il filtro della tendenza su G1?»: «Apri periodo chiuso». Il periodo chiuso si apre **una volta sola** per la prova 275, per sua scelta,
anche se la variante non passa il punto 3. Cosa si calcola, scritto prima:
* **T1_s** (la variante scelta sul 2021) e **G1 com'è**, con il codice della prova (`duecentosettantacinquesima.py`) senza cambiare niente: motore
  orario della 257, 300%, stop del conto vero, ripartenza giusta. Il motore parte dal 4 gennaio 2021 (stato del conto, banda e tendenze dipendono dal
  passato); le serie si leggono dal 30 dicembre 2024 (giorno 20087) con il capitale riportato a 1. Ultimo giorno: il più piccolo fra l'ultimo giorno del
  pannello e l'ultimo lunedì delle settimane intere più 6 (come la 273). Le monete senza candele a 1 ora in un giorno hanno il rendimento del giorno, come
  nel motore (`rapporti_giorno`).
* **Le esecuzioni della revisione**, accanto, per T1_s e per G1, con il codice di `audits/repro/prova275_2026-12-19.py` (`corri`, `parte_orario`):
  ordini limite riempiti al tocco (la prova), 27% a mercato, tutto a mercato; e l'entrata all'apertura delle 01:00 invece delle 00:00 (tutto a mercato,
  senza stop, come nella revisione).
* **Solo da mostrare**: T1_m (la stessa tendenza a metà peso).
Per ognuna: composto e guadagno l'anno, 2025 e 2026 separati, Sharpe dei giorni, discesa più grande (chiusure orarie), somma dei giorni in perdita, spese
l'anno, differenza settimana per settimana contro G1 (media e t con le settimane efficaci). **Nessuna decisione**: i numeri al proprietario prima di ogni
passo (paper o demo li decide lui dopo). Il programma `duecentosettantacinquesima_chiuso.py` si controlla prima dell'apertura: sullo sviluppo deve ridare
T1_s ×63,0 (+6.196,8%) e G1 ×17,096 con il motore della prova, e i numeri della revisione per tutto a mercato; legge il pannello e le ore del 2025-2026
solo dopo che l'apertura è scritta (`vault._deve_essere_aperto(275)`, `vault.pannello_aperto(275)`, `vault.ore_aperte(275, simbolo)`).
