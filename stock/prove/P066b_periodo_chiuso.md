# Prova 66b — le obbligazioni del Tesoro a fine mese sul periodo chiuso (scritto prima; si apre solo dopo una revisione separata PASS)

Scritto il 5 dicembre 2026, **prima di guardare qualsiasi dato del periodo chiuso** (2 gennaio 2025 → 30 settembre 2026) per questa
regola, mentre la revisione separata della prova 66 è in corso (`REVISIONE_P066.md`). La prova 66 è bocciata da sola e passa l'esame della
miscela (`P066_risultati.md`); le sue regole dicono: «se passa uno dei due esami: revisore separato, poi il periodo chiuso una volta».
**Non si calcola** se la revisione separata non dà PASS. Conta come **1 prova** (ogni apertura del periodo chiuso conta una prova,
decisione del 24 ottobre): 159 nel conto.

## Perché

Il periodo chiuso è indipendente: (1) la famiglia «obbligazioni del Tesoro a fine mese» non lo ha mai usato (regole della prova 66,
sezione «La famiglia e il periodo chiuso»); (2) è dopo la fine del campione dello studio (2018) e dopo il periodo di ricerca. **Si sa**
che nel 2025 i tassi lunghi americani si sono mossi molto (aprile 2025, i dazi); **non si sa** come si è mosso IEF negli ultimi giorni di
ogni mese.

**Sospetti scritti prima:** 21 mesi sono pochi: il t sarà basso anche se l'effetto c'è (nel 2016-2024 circa +0,22% al mese con
un'oscillazione di circa 0,6% al mese per finestra: su 21 mesi il t atteso è circa 1,6). Per questo l'esame chiede il segno giusto e la
tenuta, non un t.

## La regola, i dati e i costi

**Identici alla prova 66** (`P066_obbligazioni_a_fine_mese.md`, con le ambiguità chiuse): IEF comprato al 98% del conto alla chiusura di
T−3 e venduto alla chiusura di T, contanti al tasso dei buoni del Tesoro, stessi costi, stesse funzioni di `p066.py`. Chiusure di Yahoo
(in locale o sul lavoro di GitHub, mai nel repository) dal 1° dicembre 2024 al 30 settembre 2026; il conto parte in contanti alla
chiusura del 31 dicembre 2024. Solo le date cambiano: **dal 2 gennaio 2025 al 30 settembre 2026** (21 finestre, da gennaio 2025 a
settembre 2026). Nessun parametro si tocca.

## L'esame (tutte e quattro le condizioni)

1. **Il segnale c'è ancora:** IEF nei 3 giorni, prima dei costi, oltre i contanti: la media dei mesi è **sopra zero**, e la media al
   giorno nei 3 giorni è **più alta** di quella negli altri giorni del mese.
2. **Il guadagno c'è:** con i costi la strategia chiude il periodo **sopra i contanti** (rendimento composto oltre i contanti sopra zero),
   **anche con i costi doppi**.
3. **Non un solo mese:** togliendo la finestra con il guadagno più alto, la strategia con i costi resta **sopra i contanti**.
4. **Serve accanto a chi tiene le azioni:** la correlazione giornaliera con lo SPY è sotto 0,3, e un conto per tre quarti di SPY e per un
   quarto di questa parte ha lo Sharpe oltre i contanti più alto del tenere solo lo SPY sugli stessi giorni (come le prove 37b e 45b: il
   confronto è con lo SPY, perché la miscela non ha le serie del periodo chiuso per tutte le sue parti).

**Se passa:** la proposta di metterla sul demo come parte nuova della miscela (un quarto) va al proprietario, con la revisione del
percorso degli ordini prima di ogni modifica al demo. **Se non passa:** la prova 66 è bocciata definitivamente e il periodo chiuso della
famiglia è usato.

## Da leggere accanto (non cambiano l'esito)

Il rendimento di ogni finestra, della strategia e dello SPY; IEF nei 3 giorni mese per mese; aprile 2025 a parte; TLT con la stessa
regola; la quota del guadagno che viene dalla finestra migliore.

## Cosa ci si aspetta (scritto il 5 dicembre 2026 dopo la revisione separata PASS, prima di aprire i dati)

La revisione (`REVISIONE_P066.md`) ha misurato sul 2016-2024, **senza guardare il periodo chiuso**, quanto è severo questo esame:
applicate le quattro condizioni a ogni blocco di 21 mesi del 2016-2024, **passano nel 74% dei blocchi** (79% dal 2021): anche con
l'effetto intatto l'esame boccia circa una volta su quattro, soprattutto per i costi doppi e per la finestra migliore tolta. Senza alcun
effetto passerebbe circa il 15% delle volte (stima grezza del revisore). Dal 14 gennaio 2021 la parte, al netto dei costi, è più debole
(Sharpe 0,43, t 0,86 sul 2021-2024), e il periodo chiuso cade in quel tratto. Quindi: un PASS è un indizio forte ma non una prova; un FAIL
**non** vuol dire per forza «l'effetto è sparito», ma per le regole chiude la prova (nessun ritocco dell'esame dopo averlo visto). L'esame
resta quello scritto sopra.

## Ambiguità chiuse il 5 dicembre 2026, prima di aprire i dati (dalla revisione del programma)

* **Oltre i contanti** si toglie il rendimento dei contanti anche dal primo giorno (il 2 gennaio 2025): la cassa del conto lo copre.
* **La finestra migliore tolta** (condizione 3) sono i giorni da T−3 (che porta il costo d'acquisto) a T: si toglie l'operazione intera.
* **Lo SPY della condizione 4** sono i rendimenti delle sue chiusure rettificate sugli stessi giorni del conto.
* **I dati**: come la prova 66 (fermata per un buco di più di 10 giorni e per un giorno dello SPY che manca a IEF negli ultimi 4 giorni di
  un mese; gli altri si contano), ma un prezzo vuoto o non positivo ferma il programma invece di togliere la riga: si apre una volta sola.
