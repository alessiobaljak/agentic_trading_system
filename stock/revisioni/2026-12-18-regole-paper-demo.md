# Revisione: le regole delle prove contro il paper e i due conti demo (18 dicembre 2026)

Area: azioni americane (sessione «trading stock»). Richiesta del proprietario: le strategie nel paper e nei demo devono seguire le regole
scritte prima, in particolare **quando si esce**. Qui si confronta, riga per riga, regola scritta e codice che la esegue. Nessun codice
modificato; solo letture, test e calcoli in memoria (su date, segnali e dati di sviluppo 2016-2024).

Nota sull'indipendenza: il brief conteneva esempi di scelte «motivate» (ordine a mercato alle 15:40 perché l'ordine d'asta scade sul demo,
cassa da 10.000 $ decisa dal proprietario). Non li ho presi per buoni: li ho ritrovati nei file (`stock/servizio/servizio_azioni.py:102-106`,
`stock/servizio/strategia_vix.py:34-36`, `stock/demo2/README.md:3-4`). Nessun giudizio sul risultato nel brief.

## Riepilogo e verdetto

**Cosa regge.** In 15 casi su 17 (11 linee del paper, 5 strategie del secondo demo, la regola sul VIX del primo demo) segnale, giorno della
decisione, entrata e **uscita** sono quelli delle regole, oppure differiscono per una scelta scritta e motivata (ordine a mercato alle 15:40
invece dell'asta, perché sul demo l'asta scade). Le funzioni del segnale si importano dalle prove senza modifiche e il secondo demo importa
quelle del paper: paper e demo calcolano le stesse finestre e gli stessi pesi. I 132 test passano. Ho rimisurato le due differenze di tempo
scritte: la 56 eseguita 1 giorno dopo costa poco (Sharpe oltre i contanti sul 2016-2024 da 0,737 a 0,696); la 96 eseguita alle 15:40 invece
che all'apertura non peggiora (da 0,910 a 0,938, 17 cambi).

**Cosa non regge.** Una differenza da correggere: la **20 (feste di borsa)** nel paper e nel secondo demo tiene come prima finestra quella di
Capodanno (entrata 23/12/2026, **uscita 8/1/2027**), che la regola non tiene mai: la regola tiene quella di Natale (entrata 17/12, **uscita
4/1/2027**) e salta Capodanno perché si sovrappone. Nel 2016-2024 è successo così in 7 anni su 7; in quegli anni le due finestre hanno reso
fra −1,2 e +8,1 punti di differenza. Si corregge prima della chiusura di oggi (18/12). Poi differenze minori con un numero accanto: una fonte giù ferma gli ordini di
tutte e cinque le strategie del secondo demo (le uscite a calendario slittano di un giorno); le quote intere lasciano fuori fino al 6,5% di
una parte; i contanti del demo non rendono interessi (88 e 96); tre testi sbagliati.

| Strategia | Paper | Secondo demo / primo demo |
|---|---|---|
| 13-notte (tre linee) | DIFFERENZA SCRITTA E MOTIVATA (costi del 2016-2024 e due linee in più; elenco titoli del 12/12, senza effetto prima di fine 2027) | non è sul demo (scritto e motivato) |
| 20-vigilia | **DIFFERENZA DA CORREGGERE** (prima finestra) | **DIFFERENZA DA CORREGGERE** (la stessa) |
| 35-IBS-QQQ | CONFORME | non è sul demo |
| 50-VIX9D | CONFORME (VIX del Cboe invece che di Yahoo: segnale diverso 5 giorni su 3.521, scritto) | DIFFERENZA SCRITTA E MOTIVATA (15:40 a mercato) |
| 56-incertezza | CONFORME alla regola scritta (che però suppone un dato non ancora pubblicato) | DIFFERENZA SCRITTA E MOTIVATA (1-2 giorni dopo) |
| 60-V1, 60-V5 | CONFORME (partenza del 15/12 = decisione del proprietario) | non sono sul demo |
| 61-V1, 61-V2 | CONFORME (stessa partenza) | non sono sul demo |
| 88-IEF-fine-mese | CONFORME (dicembre 2026 compreso) | DIFFERENZA SCRITTA E MOTIVATA (15:40); contanti senza interessi da scrivere |
| 96-volatilità | DIFFERENZA SCRITTA E MOTIVATA (decisione di partenza il 18/12, fuori calendario, oggi senza effetto) | DIFFERENZA SCRITTA E MOTIVATA (15:40 del giorno dopo invece dell'apertura) |
| Regola sul VIX (prova 34, R=10, lungo o fuori) | non è nel paper | DIFFERENZA SCRITTA E MOTIVATA (primo demo: 15:40-15:48 a mercato, cassa 10.000 $) |

## Cosa regge (ognuno con il numero e la prova)

1. **Test**: `python3 -m pytest stock/paper stock/demo2 stock/servizio -q` → 132 passed in 45 s (18/12, commit a747917, cartelle pulite).
2. **Parità paper-prova**: i test di parità confrontano il paper con le serie salvate delle prove (60: 2.258 righe; 61: 4.238; 35: 6.288 righe
   e 638 operazioni; 20: 2.264 righe e 73 finestre; 50: 3.519; 56; 13 sul 2019-2020; 88 e 96 sul 2016-2024). Per la 56 e la 96 l'ho rifatto
   io con il codice delle prove: scarto massimo 1,0e-16 per tutte e due.
3. **Stesso codice nel paper e nel demo**: `stock/demo2/esegui.py:31-36` importa le funzioni del paper e delle prove; finestre della 20 e
   della 88, segnale della 50, decisioni della 56 e della 96 sono le stesse funzioni (`esegui.py:197`, `:212-214`, `:233-256`, `:276`, `:315-317`).
4. **50, «segnale di ieri»**: alla chiusura del giorno g il demo usa il segnale del giorno di borsa prima (`esegui.py:215-222`), come la regola
   (segnale alla chiusura di t, ordine alla chiusura di t+1, `prova_050/VERIFICA.md:26`). Un dato del Cboe non ancora pubblicato diventa vuoto
   e non si riempie con il giorno prima (`esegui.py:214`, `aggiorna.py:540`). Prova di oggi alle 02:33 di New York: segnale del 17/12 = SPY.
5. **88, dicembre 2026**: paper e demo entrano alla chiusura del 28/12 (T−3) ed escono alla chiusura del 31/12 (T0) (`aggiorna.py:892-895`,
   `esegui.py:270-281`, prova in sola lettura: «prossima finestra 2026-12-28 -> 2026-12-31»). Nel periodo chiuso dicembre non era un evento
   (dati fino all'11/12, `prova_088/chiuso_2025_2026.py:29`): nessun giorno contato due volte.
6. **96, partenza**: la decisione del 18/12 viene dai contanti e la regola dei due giorni chiede il 17/12 e il 18/12 calmi; il 17/12 è agitato
   (volatilità 1,88% al giorno contro soglia 1,03%, `STATO_PAPER.md`), quindi il 18/12 dà contanti. È la stessa posizione che la regola tiene
   dalla decisione del 30/11 (serie del periodo chiuso a soli contanti dal 2/12, `prova_096/risultati/chiuso_2025_2026_giornaliero.csv`).
7. **96, esecuzione alle 15:40**: rifatta sul 2016-2024 con il codice della prova (`repro_ritardi_56_96.py`) (cambio verso la chiusura del giorno dopo invece che
   all'apertura): Sharpe oltre i contanti 0,910 → 0,938, totale 186,5% → 197,2%, 17 cambi; per cambio da −137 a +365 punti base, media +22.
8. **56, esecuzione in ritardo**: rifatta sul 2016-2024 (stesse decisioni, ordine 1 o 2 giorni di borsa dopo il venerdì): Sharpe oltre i
   contanti 0,737 → 0,696 (1 giorno) e 0,695 (2 giorni); totale 183,2% → 171,0% / 172,5% in 9 anni (circa mezzo punto l'anno); 86 cambi.
9. **35, partenza**: la regola alla partenza era fuori (indice IBS del QQQ 0,79 il 16/12 e 0,98 il 17/12): nessuna operazione persa o inventata.
10. **Regola sul VIX (primo demo)**: il segnale è quello della prova 34 (10 rendimenti, deviazione con n−1, ×√252×100, premio > 0 stretto,
    chiusure di ieri, SPY corretto per i dividendi «adjustment=all»): `strategia_vix.py:54-63`, `:220-227`, `servizio_azioni.py:122`;
    si cambia solo quando cambia lo stato, nessun aggiustamento mentre si è dentro (`strategia_vix.py:291-297`), come `prova_034/VERIFICA.md:19`.
11. **13, elenco dei titoli fisso al 12/12**: un titolo quotato dopo non entra, ma per avere un segnale servono almeno 227 notti
    (`aggiorna.py:711`) e 60 giorni di storia: nessun effetto possibile prima di fine 2027.
12. **Periodo chiuso**: nessuna riga prima del 16/12 (60, 61) e del 18/12 (le altre); guardie `aggiorna.py:126-159`, `:697-701`, `:853-857`.

## Oggetto

* Codice: `stock/paper/aggiorna.py` (1.299 righe), `stock/paper/README.md`, `stock/demo2/esegui.py` (790 righe), `stock/demo2/README.md`,
  `stock/servizio/strategia_vix.py` (321 righe), `stock/servizio/servizio_azioni.py` (solo l'ordine e le barre).
* Regole: `stock/ricerca/prova_NNN/REGOLE.md` e `VERIFICA.md` per 13, 20, 34, 35, 50, 56, 60, 61, 88, 96; versioni fissate in
  `stock/ricerca/CHIUSO_TUTTE.md`, `prova_060/APERTURA.md`, `prova_061/APERTURA.md`, `prova_NNN/chiuso_2025_2026.py`.
* Commit: a747917 (cartelle `stock/paper`, `stock/demo2`, `stock/servizio`, `prova_020`, `prova_096` senza modifiche). La storia di git
  dell'area è bloccata (errore noto 8): l'ordine regole → codice non si verifica con git.
* Scala: giornaliera; decisioni dopo la chiusura (paper) o alle 15:40 di New York (secondo demo), 15:40-15:48 (primo demo).
* Comandi: i test; `python3 -m stock.demo2.esegui --prova` (sola lettura, nessun ordine, nessun file); le due riproduzioni salvate qui,
  `python3 stock/revisioni/repro_regole_20.py` e `python3 stock/revisioni/repro_ritardi_56_96.py` (solo date, segnali e dati del 2016-2024;
  nessun rendimento del 2025-2026 calcolato, nessun file scritto); l'indice IBS del QQQ dal 9/12 (solo il segnale).

## Le tabelle per strategia (regola / paper / demo / uguale)

### 20-vigilia (prova 20, «vigilia di festa, entrata −5, uscita +5, SPY lungo»)
| Punto | Regola | Paper | Secondo demo | Uguale |
|---|---|---|---|---|
| Segnale | vigilia = ultimo giorno di borsa prima di un giorno feriale senza borsa (`REGOLE.md` famiglia 5d) | feste dal calendario pubblicato `FESTIVI` (`aggiorna.py:119-122`), scritto | lo stesso | sì (chiusure fuori programma solo quando avvengono, scritto) |
| Entrata / uscita | chiusura di E−5 / chiusura di E+5; una finestra che si sovrappone non si apre (`REGOLE.md:48`, `VERIFICA.md:25`) | finestre calcolate da 18/12 in avanti (`aggiorna.py:504-508`) | le stesse (`esegui.py:197`) | **no** per la prima finestra (sotto) |
| Prima finestra | Natale: 17/12/2026 → 4/1/2027; Capodanno saltata; poi 8/1 → 25/1 | Capodanno: 23/12 → 8/1; poi 8/1 → 25/1 | lo stesso del paper | **no** |
| Prezzo | chiusura | chiusura | mercato alle 15:40 | demo no, scritto e motivato |
| Quota | 1 (tutto) | 1 | 10.000 $ + guadagni, quote intere | demo quasi (quote intere) |
| Costi | 0,02% per lato + tassa sulle vendite (motore della 18) | gli stessi (`simula_gambe` importata) | esecuzione vera del demo | sì / misurato nel giornale |
| Dati mancanti | — | la riga aspetta | una fonte giù ferma tutto il giro | vedi Medio 2 |

### 50-VIX9D (prova 50, B3)
| Punto | Regola | Paper | Secondo demo | Uguale |
|---|---|---|---|---|
| Segnale | fuori se VIX9D > VIX alla chiusura di t (`VERIFICA.md:23`) | stesso, VIX del Cboe (la prova: VIX di Yahoo, `prova_050/prova.py:74`) | stesso del paper | quasi: 5 giorni su 3.521 diversi (scritto, `stock/paper/README.md`) |
| Decisione / ordine | chiusura di t / chiusura di t+1, peso dal rendimento di t+2 | `aggiorna.py:541-558` | ordine alle 15:40 di t+1 con il segnale di t | sì; demo prezzo diverso, scritto |
| Uscita | il giorno dopo il segnale «fuori» | sì | sì | sì |
| Costi | 1,5 punti base per lato + tassa | importati | esecuzione vera | sì |
| Dati in ritardo | — | la riga aspetta il Cboe | senza segnale di ieri: nessun ordine per nessuna strategia | vedi Medio 2 |

### 56-incertezza (prova 56, V4 «DZ4 sopra 1 fuori»)
| Punto | Regola | Paper | Secondo demo | Uguale |
|---|---|---|---|---|
| Segnale | E5, z a 156 settimane, DZ4 > +1 → fuori (`REGOLE.md:17-30`) | funzioni importate (`aggiorna.py:641-648`) | le stesse (`esegui.py:254-256`) | sì |
| Decisione | venerdì (o giorno aperto prima) con il dato fino al giovedì, ordine all'asta di chiusura del venerdì (`REGOLE.md:19`) | scrive la decisione del venerdì quando FRED pubblica il giovedì (`aggiorna.py:632-637`) | la prende ed esegue al primo giro con il dato, di solito lunedì o martedì (`esegui.py:242-250`) | paper sì; demo no, scritto e motivato |
| Uscita | alla decisione dopo (venerdì) | sì | 1-2 giorni dopo | demo −0,04 di Sharpe sul 2016-2024 |
| Costi | 0,01% per lato sul peso derivato + tassa | importati | esecuzione vera | sì |
| Dato in ritardo | la regola lo suppone noto il venerdì (`REGOLE.md:10`) | aspetta; righe scritte dopo | tiene il peso di prima | vedi Medio 3 |

### 88-IEF-fine-mese (prova 88, V3)
| Punto | Regola | Paper | Secondo demo | Uguale |
|---|---|---|---|---|
| Entrata / uscita | chiusura di T−3 / chiusura di T0 (`REGOLE.md` Varianti 3) | `P88.finestre` sul calendario pubblicato (`aggiorna.py:892-897`) | stesse finestre, 15:40 di T−3 e T0 (`esegui.py:270-281`) | sì; demo prezzo, scritto |
| Dicembre 2026 | — | 28/12 → 31/12, prima finestra, tutta dopo la partenza | lo stesso | sì |
| Contanti fuori | DTB3 sul conto (`VERIFICA.md` punto 4) | DTB3 (`aggiorna.py:860-865`) | zero interessi | demo no, **non scritto** (Basso 5) |
| Costi | 0,01% per lato + tassa | importati | esecuzione vera | sì |

### 96-volatilità (prova 96, V4)
| Punto | Regola | Paper | Secondo demo | Uguale |
|---|---|---|---|---|
| Segnale | volatilità a 21 giorni sopra l'80° percentile dei 1.000 giorni prima; due giorni di fila (`VERIFICA.md:16`) | importato (`aggiorna.py:931-933`) | importato (`esegui.py:315-317`) | sì |
| Decisione | ultimo giorno di borsa del mese, dopo la chiusura (`REGOLE.md:10`) | in più una decisione il 18/12 (`aggiorna.py:930`) | la stessa | paper no, scritto; oggi senza effetto |
| Ordine | apertura del giorno dopo (`VERIFICA.md:17`) | apertura | 15:40 del giorno dopo | demo no, scritto («da confermare», `demo2/README.md:69-71`); misurato: non peggiora |
| Contanti | DTB3 | DTB3 | zero interessi | demo no, non scritto |
| Dati in ritardo | — | aspetta | SPY di Yahoo senza ieri → nessun ordine (`esegui.py:289-298`) | sì (blocco) |

### 13-notte (prova 13, variante 1), solo paper
| Punto | Regola | Paper | Uguale |
|---|---|---|---|
| Segnale e posizioni | prova 6 variante 3, 252 notti (almeno 227), 50 + 50, 0,01 ciascuna | `P6.prepara`, `P13.serie_notte`, `posizioni_di` importate (`aggiorna.py:714-734`) | sì |
| Entrata / uscita | asta di chiusura di t / asta d'apertura di t+1 | Close e Open della barra giornaliera, come la prova | sì |
| Universo | 500 più scambiate del mese prima | stesso calcolo, elenco titoli del 12/12 (`aggiorna.py:803`) | sì (senza effetto prima di fine 2027) |
| Costi | parte A; **dopo il 2024 si rimisura sul 2025** (`REGOLE.md:62`) | parte A del 2016-2024 + linee a +1 e +2 punti base (`aggiorna.py:704-707`) | no per la rimisura (Basso 6, già trovato) |
| Dati in ritardo | — | giorno contato solo con il 90% delle barre (`aggiorna.py:846-848`) | sì |

### 35-IBS-QQQ, 60-V1, 60-V5, 61-V1, 61-V2 (solo paper)
| Strategia | Regola | Paper | Uguale |
|---|---|---|---|
| 35 | IBS < 0,10 alla chiusura di t, compra all'apertura di t+1, vende alla chiusura di t+2, niente nuova entrata se dentro, 0,02% per lato | `P35.simula_ibs` importata (`aggiorna.py:435-464`); uscita oltre i dati pagata il giorno vero | sì |
| 60 | ultimo giorno della settimana, apertura dopo, banda 0,10, 0,01% + tassa, sopra 1 DFF + 1%, sotto 1 DTB3 | `P60.sigma/decisioni/quote` importate (`aggiorna.py:329-376`); partenza 15/12 decisione del proprietario (`README.md:48`) | sì |
| 61 | fine mese, apertura dopo, soglia 0,10, tetto 1,5, 0,05% per lato, lungo DFF + 1%, corto 0,3% | `P61.fine_mese/bersagli/ordini` importate (`aggiorna.py:380-431`); partenza 15/12 come sopra | sì |

### Regola sul VIX (prova 34), primo demo
| Punto | Regola | Primo demo | Uguale |
|---|---|---|---|
| Segnale | premio = VIX² − (dev. 10 giorni × √252 × 100)² > 0, chiusure di t | `strategia_vix.py:54-63`, `:220-227` | sì |
| Ordine | chiusura di t+1 | mercato «day» fra 20 e 12 minuti dalla chiusura (`servizio_azioni.py:102-106`), il servizio gira ogni 5 minuti e segue le chiusure anticipate | no, scritto e motivato (l'ordine d'asta del 14/12 è scaduto) |
| Uscita | quando il premio non è più positivo, chiusura di t+1 | vende tutto il giorno dopo (`strategia_vix.py:296-297`) | sì (prezzo diverso) |
| Quota | 100% del capitale, contanti senza interessi | cassa 10.000 $ + guadagni (decisione del proprietario), 98% e quote intere (`:40`, `:66-69`) | quasi: oggi 13 quote = 93,5% (Basso 4) |
| VIX | Yahoo (`prova_034/REGOLE.md` Dati) | Cboe, Yahoo di riserva (`strategia_vix.py:44-45`) | stesso indice, altra fonte |
| Dati mancanti | — | nessun ordine (`:222-225`), il cambio slitta | scritto |

## Checklist A–F (adattata: è una revisione di parità, non una prova sul passato)

**A. Dati.** A1 buchi, doppioni, ordine: OK, il paper toglie vuoti e prezzi non positivi e usa solo giorni chiusi dalle 16:15
(`aggiorna.py:277-279`, `:189-193`); il demo pretende la chiusura di ieri dello SPY (`esegui.py:289-298`). A2 tassi (al posto del funding):
OK, DFF e DTB3 aspettati (`aggiorna.py:285-288`, `:868-877`). A3 periodi dichiarati: OK, guardie `aggiorna.py:126-159`; PROBLEMA sulla prima
finestra della 20 (Alto 1), che non è un problema di periodo ma di finestra.

**B. Tempi.** B1 segnale a t, esecuzione dopo: OK per 13, 20, 35, 50, 60, 61, 88, 96 e regola sul VIX (tabelle); PROBLEMA Medio per la 56 (la
regola usa alla chiusura del venerdì un dato che si pubblica dopo; Medio 3). B2 indicatori senza futuro: OK, funzioni importate con i loro test.
B3 più scale: non applicabile. B4 stop e obiettivo: non applicabile. B5 solo giorni chiusi: OK (`aggiorna.py:189-193`; demo: chiusure prima
di oggi, `esegui.py:180`, `:238`, `:307`).

**C. Esecuzione e costi.** C1 costi delle regole nel paper: OK (costanti importate). C2 prezzo d'esecuzione nel demo: 15:40 a mercato, scritto
e misurato nel giornale (`esegui.py:473-490`). C3 interessi sui contanti: paper OK; demo zero, non scritto (Basso 5). C4 leva: 60-V5 fino a
2 con DFF + 1% nel paper OK; demo senza leva (`esegui.py:394-424`) OK. C5 quote intere: PROBLEMA Basso 4. C6 capitale: 10.000 $ per parte,
decisione del proprietario (`demo2/README.md:3-4`, `strategia_vix.py:34-36`) OK.

**D. Misure.** Non applicabile (nessuna misura nuova); confronti del paper sulla stessa base OK (`aggiorna.py:1129-1133`).

**E. Conto delle prove.** Non applicabile (nessuna prova nuova). Le due sensibilità misurate (56 e 96) sono solo verifiche di parità.

**F. Riproducibilità e parità.** F1 test: 132 passed. F2 paper-prova: test di parità OK, 56 e 96 rifatte da me (1e-16). F3 paper-demo: stesse
funzioni OK; PROBLEMA Alto 1 sulla prima finestra della 20 (stessa differenza nei due).

## Problemi (dal più grave)

**Alto 1 — 20: la prima finestra del paper e del demo non è una finestra della regola. DIFFERENZA DA CORREGGERE.**
* Regola: SPY dalla chiusura di E−5 alla chiusura di E+5; una finestra che si sovrappone a un'altra non si apre (`prova_020/REGOLE.md:48`,
  `VERIFICA.md:25`). Con il calendario pubblicato, la regola tiene Natale dal 17/12/2026 al **4/1/2027**, salta Capodanno (23/12 → 8/1,
  sovrapposta) e riprende l'8/1 → 25/1 (Martin Luther King).
* Codice: il motore riceve solo i giorni dal 18/12 (`aggiorna.py:504-508`); la finestra di Natale, con l'entrata prima del primo giorno, si
  toglie senza contare come «precedente» (`prova_020/prova.py:286`, `e < 0`); quindi Capodanno non si sovrappone a niente e si apre. Paper
  e demo tengono lo SPY dal 23/12 all'**8/1/2027** (`stock/paper/README.md:77-79`, `demo2/README.md:58-62`, test `test_paper_20_50.py:102-107`,
  `test_esegui.py:283-291`). Riga del paper già scritta: «20-vigilia, partenza, SPY=0.0000» del 18/12.
* È scritta («come la prova salta le finestre prima del suo primo giorno»), ma quella regola della prova serve all'inizio dei dati del 2016, non
  alla partenza di una strategia che sa già, dal calendario, di essere dentro una finestra. La conseguenza non è scritta: **la finestra di
  Capodanno non è mai stata tenuta nel 2016-2024** (7 anni su 7 con le due feste: Natale tenuta, Capodanno saltata; nel 2021 Capodanno cadeva di
  sabato), quindi il primo mese della 20 nel paper e nel demo misura un'altra cosa.
* Quanto pesa: giorni diversi 18, 21, 22, 23 dicembre (regola sì, paper no) e 5, 6, 7, 8 gennaio (paper sì, regola no). Nel 2016-2023 le due
  finestre differiscono di +0,39, +1,52, +8,13, −1,15, +4,23, +2,51, −0,31 punti (Capodanno in media +2,36%, Natale +0,17%): per una strategia
  che rende 10-16% l'anno, una sola finestra può valere metà dell'anno. Non è un vantaggio inventato a favore della regola: è un'altra finestra.
* Correzione suggerita alla sessione principale (prima della chiusura di oggi, 18/12; il demo non ha ancora mandato ordini): calcolare le
  finestre della 20 su un calendario che parte prima (per esempio dal 2/11/2026, solo date), tenere quelle con uscita dopo il 18/12 e portare
  l'entrata di una finestra già cominciata al primo ordine possibile: **entrata alla chiusura del 18/12 (un giorno dopo la regola), uscita
  alla chiusura del 4/1/2027**, Capodanno saltata, poi 8/1 → 25/1. In alternativa, se il proprietario preferisce non entrare in una finestra
  già cominciata: niente fino all'8/1 (si saltano Natale e Capodanno). Tutte e due rispettano le uscite della regola; quella di oggi no. I due
  test citati vanno aggiornati. Riproduzione: `python3 stock/revisioni/repro_regole_20.py` (partenza 2/11 contro 18/12, storia 2016-2024).

**Medio 2 — Secondo demo: una fonte giù ferma gli ordini di tutte e cinque le strategie. DIFFERENZA SCRITTA, conseguenza non scritta.**
* `esegui.py:329` mette fra gli errori ogni fonte non arrivata (FRED, Cboe, VIX e SPY di Yahoo; solo l'IEF di Yahoo è escluso, `:63`), e
  `:666` li mette fra i blocchi di tutto il giro. Scelta della sessione principale del 17/12 (revisione del 17/12, Alto 2 chiuso).
* Conseguenza: un'entrata o un'uscita a calendario di una strategia che quella fonte non la usa slitta al giorno dopo. Esempio: FRED non
  risponde il 31/12 → l'IEF della 88 si vende il 4/1 invece del 31/12; il Cboe non risponde il 4/1 → la 20 (con la correzione sopra) esce il 5/1.
  Il giorno dopo il demo ricalcola e fa l'ordine: niente si perde, ma l'uscita non è quella della regola. Per la 50 un segnale saltato può
  non eseguirsi mai (se il giorno dopo il segnale torna come prima).
* Quanto pesa: un giorno di SPY o IEF per evento (circa ±1% della parte per lo SPY); la frequenza dipende da quante volte cadono le fonti (non
  misurata). Decisione per il proprietario (sotto); se si cambia, il cambio passa dal revisore del percorso degli ordini.

**Medio 3 — 56: la regola usa alla chiusura del venerdì un dato che FRED pubblica dopo. Paper CONFORME, demo DIFFERENZA SCRITTA E MOTIVATA.**
* `prova_056/REGOLE.md:10` e `:19`: «il dato fino al giovedì si usa solo dal venerdì», ordine all'asta del venerdì. Oggi, venerdì 18/12 alle
  02:33 di New York, l'ultimo dato pubblicato è del 16/12 (prova in sola lettura): il dato del giovedì 17/12 di solito arriva dopo la chiusura.
* Il paper segue la regola e scrive a posteriori la decisione del venerdì (`aggiorna.py:632-637`, scritto in `README.md:103-107`): misura la
  prova, non quello che si può fare dal vivo. Il demo esegue al primo giro con il dato, di solito lunedì o martedì (`esegui.py:242-250`).
* Quanto pesa (2016-2024, codice della prova, `repro_ritardi_56_96.py`): Sharpe oltre i contanti 0,737 → 0,696 con un giorno di ritardo, 0,695 con due;
  circa mezzo punto l'anno. Già trovato il 17/12 (Medio 1 della revisione del secondo demo), ora misurato. Proposta: affiancare nel paper una
  linea «56 come il demo» (ordine al primo giorno con il dato), senza toccare quella della regola.

**Basso 4 — Quote intere: una parte sola investe meno della regola.** Secondo demo: somma delle quote per difetto (`esegui.py:407`), ordini
solo interi (`:140`). Oggi la 50 da sola vuole 13,91 quote di SPY e ne compra 13: 93,5% della parte invece del 100%. Primo demo: 98% della
cassa e quote intere (`strategia_vix.py:40`, `:66-69`): 13 quote = 93,5%. Sharpe uguale, guadagni e perdite in dollari fino al 6,5% più piccoli;
con più parti sullo SPY la perdita scende (al massimo una quota in tutto). Scritto («arrotondata per difetto»), non scritto quanto pesa.

**Basso 5 — Contanti senza interessi nel demo (88 e 96).** Prove e paper sono «sul conto» con il DTB3 quando fuori (`aggiorna.py:860-865`);
il demo lascia i contanti fermi (`demo2/README.md:4`). La 88 è fuori dall'IEF circa l'86% dei giorni (69 su 488 dentro nel 2025-2026): nel
demo mancheranno circa 3-4 punti l'anno rispetto al paper (stima con il tasso di dicembre 2026, circa 4,2% l'anno). Non cambia il confronto
oltre i contanti; va scritto nel README del demo, e la 88 del demo va confrontata con il paper oltre i contanti.

**Basso 6 — 13: costi d'asta del 2016-2024 invece della nuova misura che la regola chiede dopo il 2024.** `prova_013/REGOLE.md:62` chiede di
rimisurare la parte A sul 2025; né il periodo chiuso né il paper lo fanno (`aggiorna.py:704-707`; il README lo dichiara a `:139-141` senza
citare la regola). Già trovato il 17/12 (P13-4), effetto stimato circa zero con lo stesso metodo; le due linee +1 e +2 punti base (circa 5
punti l'anno per ogni punto base) coprono il dubbio sul costo vero.

**Basso 7 — 96: una decisione in più il 18/12, fuori dal calendario della regola.** La regola decide solo l'ultimo giorno del mese; paper e
demo aggiungono il 18/12 (`aggiorna.py:930`, `esegui.py:315`; scritto, `README.md:158-160`). Oggi senza effetto (contanti in tutti e due i
modi, «Cosa regge» 6). Per la 60 e la 61 la partenza fuori calendario era del proprietario; per la 96 è una lettura della sessione.

**Basso 8 — Testi sbagliati su quando si esce.**
* `demo2/README.md:62`: «la prova vende e ricompra (paga due volte i costi)» all'8/1. Non è così: il motore della prova paga solo la differenza
  di quote (`prova_018/fabbrica.py:145-146`), cioè riporta la posizione a 1 (costo sul guadagno della finestra, pochi centesimi). Con la
  correzione dell'Alto 1 il caso sparisce.
* `strategia_vix.py:13`: dice ancora «ordine all'asta di chiusura [...] con un ordine «cls»»; dal 16/12 è a mercato «day» (tornato: Basso 6
  della revisione del 18/12).
* `stock/ELENCO_PROVE.md:299`: «SPY fuori per 4 settimane dopo un salto»; la regola: fuori per la settimana, ricontrollato ogni venerdì (il
  4 è la finestra del salto). La scheda della dashboard dice giusto («per una settimana», `strategie_dashboard.py:54-55`). Per la 96 la
  scheda («passa ai contanti quando la volatilità supera la soglia») non dice che decide **solo a fine mese**.

**Basso 9 — Giorni corti (24/12/2026, 26/11/2027).** Il giro fisso delle 15:40 trova la borsa chiusa: i cambi di quel giorno slittano al
giorno dopo. Il 24/12 è il giorno di decisione della 56 (il 25 è festa): nel paper ordine alla chiusura del 24/12, nel demo il 28/12.
Scritto (`demo2/README.md:49-51`); già Medio 2 del 17/12. Il primo demo non ha il problema (gira ogni 5 minuti e legge la chiusura da Alpaca).

**Basso 10 — 50: VIX del Cboe invece di quello di Yahoo usato dalla prova.** Stesso indice, segnale diverso 5 giorni su 3.521 nel 2011-2024
(scritto nel README del paper, senza il motivo). Nessuna correzione.

## Problemi tornati da audit precedenti
* Basso 6 del 18/12 (commento «cls» in `strategia_vix.py:13`): non corretto.
* Medio 1 del 17/12 (56 in ritardo nel demo, prova che suppone il dato del giovedì): resta; ora misurato (Medio 3).
* Medio 2 del 17/12 (giorni corti): resta, scritto (Basso 9).
* P13-4 del 17/12 (costo d'asta non rimisurato): resta nel paper (Basso 6).
* Alto 2 del 17/12 (dati mancanti): chiuso con il blocco di tutto il giro; la conseguenza sulle uscite delle altre è nuova (Medio 2).

## Segnalazioni per il revisore del percorso degli ordini
* La correzione dell'Alto 1 cambia gli ordini del secondo demo (`esegui.py:197` importa `A.linea_20`): va rivista prima del giro delle 15:40
  in cui partirebbe il primo acquisto della 20.
* Se il proprietario sceglie il blocco per strategia (Medio 2) o le quote frazionarie (Basso 4), sono cambi al percorso degli ordini.

## Decisioni per Alessio
1. **20, prima finestra**: (a) entrare alla chiusura del 18/12 e uscire alla chiusura del 4/1/2027, poi 8/1 → 25/1 (la più vicina alla regola);
   oppure (b) niente fino all'8/1. Oggi paper e demo fanno (c), 23/12 → 8/1, che la regola non fa mai.
2. **Secondo demo, fonte giù**: tutte le strategie ferme quel giorno (oggi: uscite e entrate che slittano di un giorno) oppure ferma solo la
   strategia che usa quella fonte.
3. **56**: va bene il demo 1-2 giorni dopo (costo misurato circa 0,04 di Sharpe)? Aggiungere nel paper la linea «come il demo»?
4. **96**: confermare l'ordine alle 15:40 del giorno dopo invece che all'apertura (misurato: non peggiora) e la decisione di partenza del 18/12.
5. **Quote intere o frazionarie** sul demo (fino al 6,5% di una parte fuori dal mercato).

## Domande aperte
1. Il conto demo di Alpaca paga interessi sui contanti? Se sì, il Basso 5 cambia misura (da verificare sul conto).
2. A che ora FRED pubblica il valore del giorno prima dell'indice dell'incertezza? Se arriva prima delle 15:40 del venerdì, il demo esegue la 56
   il venerdì come la regola (oggi alle 02:33 il dato più recente era del 16/12).
3. Il demo di Alpaca accetta quote frazionarie con ordini a mercato «day» su SPY e IEF? Da verificare prima di proporre il cambio.
4. Il secondo demo parte oggi alle 15:40? Se sì, la correzione della 20 (o la decisione 1) serve prima di quell'ora.
