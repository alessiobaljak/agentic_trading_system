# Prova 345: il tono dei dirigenti nelle telefonate sui conti, quando cambia

Regole scritte il 1° gennaio 2027 prima di ogni calcolo. Nessun rendimento guardato: i dati sono stati usati solo per contare i casi.

## Posto nella fila: IN FONDO
Il conto a mente (sotto) dice che questa idea, anche se lo studio ha ragione, non arriva a rendere più dello SPY. Si scrive perché usa un dato mai usato (il testo delle telefonate sui conti).

## Perché dovrebbe funzionare, e la fonte
Quando i dirigenti parlano in modo più cupo del trimestre prima, sanno qualcosa che gli utili appena pubblicati non dicono ancora; chi guarda solo i numeri reagisce poco e con ritardo. Dall'altra parte c'è chi compra o tiene senza leggere il testo.

* M. Druz, I. Petzev, A. Wagner, R. Zeckhauser, «When Managers Change Their Tone, Analysts and Investors Change Their Tune», Financial Analysts Journal, 2020 (circa 100.000 telefonate, 2003-2016). Riassunto: https://rpc.cfainstitute.org/research/financial-analysts-journal/2020/ip-when-managers-change-their-tone . Circa 0,3% al mese corretto per il rischio, di più nelle società poco seguite (cioè non in quelle grandi di questa prova).
* S. M. Price, J. Doran, D. Peterson, B. Bliss, «Earnings conference calls and stock returns: The incremental informativeness of textual tone», Journal of Banking and Finance, 2012 (il tono delle risposte alle domande e la deriva dei 60 giorni dopo).

Parente nel registro: azioni 25 e 286 (testo dei bilanci depositati). Domanda diversa: il parlato dei dirigenti nella telefonata, non il documento scritto.

## Dati
* Telefonate: insieme pubblico `zcyeee/sp500-earnings-call-turns` su Hugging Face (licenza dichiarata MIT; 33.362 telefonate 2005 - 15 maggio 2025; turni di parola con ruolo `management`, `analyst`, `operator`; numero SEC della società alla data). Quattro file, 1,1 GB. La provenienza del testo è un insieme precedente su Hugging Face; ruoli in parte decisi da un modello linguistico (solo etichette, non il segnale). Serve solo per `date <= 2024-12-31` nel primo periodo.
* Composizione dell'S&P 500 alla data: pagina di Wikipedia «List of S&P 500 companies», tabella di oggi e tabella dei cambi, ricostruita all'indietro (copia già in `stock/ricerca/dati/p345/sp500_cambi_wikipedia.csv`).
* Prezzi: `barre_tutte.parquet` e `legame_tutte.parquet`, agganciati per numero SEC (`cik`) e data, **mai per simbolo** (il simbolo del file delle telefonate è quello di oggi); `correggi()` di `rettifiche.py`.
* Conteggio fatto (senza prezzi): telefonate di società allora nell'indice, con domande e risposte, della società giusta: 2016 1.326, 2017 1.400, 2018 1.440, 2019 1.512, 2020 1.676, 2021 1.730, 2022 1.769, 2023 1.779, 2024 1.808. Il confronto per simbolo con Wikipedia perde chi ha cambiato simbolo: il ricercatore scrive quante sono.

## Universo
Telefonata di una società che il giorno della telefonata è nell'S&P 500; `company_check` diverso da `not_this_company`; nessuna delle segnalazioni `tiny_content`, `no_speaker_labels`, `no_qa_detected`; telefonata precedente della stessa società fra 60 e 120 giorni prima; serie di prezzo presente, prezzo grezzo della vigilia almeno 5 $. Una sola classe di azioni per società (la più scambiata).

## Segnale
Cupezza di una telefonata = (parole negative − parole positive) diviso tutte le parole dette dai turni `management`. Cambio = cupezza di oggi meno cupezza della telefonata precedente della stessa società.

**Le parole** (lista scritta qui e mai ritoccata; non si usa il dizionario di Loughran e McDonald perché per l'uso commerciale chiede una licenza). Si contano parole intere, minuscole, con le forme in -s, -ed, -ing; una parola negativa preceduta entro 3 parole da «no», «not», «without» non si conta.
* Negative: adverse, adversely, against, bad, breach, challenge, challenging, charge, claim, closure, concern, constraint, critical, cut, cutback, damage, decline, decrease, defer, deficit, delay, delayed, deteriorate, deterioration, difficult, difficulty, disappoint, disappointing, disappointment, disrupt, disruption, downturn, downward, drag, drop, erosion, fail, failure, fall, fell, headwind, hurt, impair, impairment, inability, investigation, lag, lawsuit, layoff, litigation, lose, loss, lost, low, lower, miss, negative, negatively, obsolete, penalty, poor, pressure, problem, recall, recession, restructuring, shortage, shortfall, shrink, slow, slowdown, slower, slowing, sluggish, soft, soften, softness, struggle, suffer, terminate, termination, threat, uncertain, uncertainty, underperform, unfavorable, volatile, volatility, weak, weaken, weaker, weakness, worse, worsen, write-down, write-off.
* Positive: accelerate, achieve, advantage, attractive, beat, benefit, best, better, boost, confident, confidence, delighted, enhance, excellent, exceed, excited, exciting, favorable, gain, good, great, grew, grow, growth, improve, improvement, momentum, opportunity, outperform, outstanding, pleased, positive, profitable, progress, rebound, record, robust, solid, strength, strong, stronger, succeed, success, successful, tailwind, upside, win.

**Quando è noto**: il fuso dell'ora non è documentato, quindi la telefonata del giorno t si usa solo dalla chiusura della **prima seduta dopo t**.

**Soglie, solo sul passato**: il cambio di una telefonata si confronta con i cambi di tutte le telefonate dell'universo nei 90 giorni di calendario precedenti (esclusa quella). Nel 10% più basso (tono migliorato): si compra. Nel 10% più alto (tono peggiorato): si vende allo scoperto.

## Entrata, uscita, quote, spese
* Entrata all'asta di chiusura della prima seduta dopo la telefonata; uscita all'asta di chiusura 60 sedute dopo. Uscita forzata all'ultima chiusura se il titolo sparisce.
* Al massimo 20 posti comprati e 20 venduti, ciascuno il 5% del conto. Se i posti sono pieni il caso si salta; a parità di giorno entra prima chi ha il cambio più estremo. Quello che avanza sta in contanti. Il primo giorno di ogni mese tutte le posizioni tornano al 5%.
* La differenza fra lato comprato e lato venduto si copre con lo SPY, così il conto non tiene la borsa. Comprato più venduto mai oltre il 200%.
* Spese di `stock/README.md`: tasse sulle vendite; 0 di scarto nelle aste (SPY compreso se in asta); 0,0043 $ per azione per lato per le aste; prestito 3% l'anno sui corti sul valore vero; dividendi pagati dai corti; margini e regola SEC 201 (se il titolo è sceso del 10% quel giorno o il precedente, la vendita si salta).
* Conto da 10.000 $: allo scoperto solo quote intere (500 $ per posto): i titoli sopra 500 $ si saltano; si riporta quante posizioni non si aprono e quanto è venduta davvero la gamba. In asta anche chi compra ha quote intere.

## Versioni (tre, la prima è quella fissata)
1. **Fissata**: tutto il parlato dei dirigenti (introduzione e risposte).
2. Solo le risposte (turni `management` con `section == "qa"`), Price e altri 2012.
3. Solo l'introduzione (`section == "prepared"`), dove Druz e altri misurano la reazione più forte.

## Conto a mente
Lo studio: circa 0,3% al mese, cioè circa 3,6% l'anno sulla differenza fra comprati e venduti, con conto 100% comprato e 100% venduto. Meno prestito (3% sul venduto), meno spese (circa 0,3%): resta circa 0,3% l'anno oltre gli interessi sui contanti. **Non arriva allo SPY.** Per passare, nelle società grandi l'effetto dovrebbe essere diverse volte quello dello studio.

**Anno in cui la borsa scende**: la versione fissata non tiene la borsa (comprato pari a venduto, o coperto con lo SPY), quindi può chiudere in guadagno anche allora.

## Lettura ed esame sul 2016-2024 (scritti prima)
La versione fissata passa solo se **tutte** queste sono vere:
1. rende più dello SPY (rendimento totale, Yahoo) degli stessi giorni, con una discesa peggiore non superiore;
2. le due probabilità di battere lo SPY sono almeno 0,80 (`stock/README.md`; `prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`);
3. **esame intero** (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita, contato oltre gli interessi sui contanti; t robusto almeno 3; probabilità almeno 0,80;
4. segnale rimescolato: i cambi di tono scambiati a caso fra le telefonate dello stesso mese, 200 giri con seme 345; il criterio del punto 1 passa al massimo in 5 giri su 100.

## Il secondo periodo (solo dopo esame e revisione)
Stesso codice e stesse soglie dal 1° gennaio 2025. Il file usato oggi finisce il 15 maggio 2025: prima di aprire si cerca un aggiornamento dello stesso insieme; senza, il periodo va dal 1° gennaio all'ultima uscita possibile (circa agosto 2025) e lo si dice al proprietario come limite. Passa se rende più dello SPY degli stessi giorni con discesa non superiore.

## Cosa la fa fallire
Un anno in perdita; il prestito che mangia il guadagno; effetto assente nelle società grandi; il segnale rimescolato che fa altrettanto. Da dichiarare nel rapporto: la copertura del file non è completa e può dipendere da chi è rimasto quotato; lo studio è su dati che si sovrappongono al primo periodo fino al 2016.
