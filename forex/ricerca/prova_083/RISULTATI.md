# Prova 83, ricerca nei dati: valute emergenti e scandinave

2 gennaio 2027, dalle 14:09 alle 15:40 di Greenwich. Tutti i numeri sono degli **anni di ricerca 2016-2020**, gli stessi su cui le ricette sono state scelte: non dicono ancora se funzionano. Il 2021-2024 non è stato letto.

## Riepilogo
Tre ricette congelate in `/home/user/agentic_trading_system/forex/ricerca/prova_083/ricette.py`. Comprano e vendono sette valute contro dollaro per motivi che hanno una data o un dato nuovo, non per la forma del prezzo.

| | 1 | 2 | 3 |
|---|---|---|---|
| Motivi | A, B, D, E | A, B, D | tutti e cinque, rischio un terzo in più |
| Punti l'anno | 49,4 | 37,1 | 62,0 |
| 2016 / 2017 / 2018 / 2019 / 2020 | 21 / 29 / 74 / 72 / 58 | 18 / 26 / 56 / 48 / 41 | 25 / 43 / 78 / 73 / 101 |
| Discesa più grande | 16,5% | 14,9% | 19,4% |
| t robusto | 5,1 | 4,2 | 5,1 |
| Sharpe su 260 giorni | 2,28 | 1,88 | 2,27 |
| Probabilità che non sia fortuna, contando solo le tre ricette | 1,00 | 1,00 | 1,00 |
| Mesi in guadagno su 100 | 72 | 67 | 67 |
| Operazioni (ordini) | 668 (1.827) | 547 (1.569) | 699 (1.947) |
| Medio per operazione prima e dopo le spese, % del conto | 0,34 / 0,32 | 0,33 / 0,31 | 0,39 / 0,37 |
| Lo stesso in punti base del valore aperto | 78 / 72 | 76 / 71 | 76 / 71 |
| Differenza e scarto, punti l'anno | 3,2 | 2,7 | 4,0 |
| Interessi incassati / pagati, punti l'anno | 1,8 / 1,6 | 1,7 / 1,4 | 2,3 / 1,9 |
| Differenza doppia: punti l'anno (anno peggiore) | 47,2 (20,0) | 35,1 (16,6) | 58,3 (22,4) |
| Leva media / massima | 2,1 / 5,0 | 1,9 / 5,4 | 2,6 / 5,2 |
| Perdita peggiore dentro il giorno | 10,4% (9 marzo 2020) | 9,2% (26 marzo 2020) | 10,5% (9 marzo 2020) |
| Giorno peggiore alle 17:00 | 7,0% | 6,9% | 6,3% |
| 7 ottobre 2016 / 3 gennaio 2019 | −0,1 / +1,3 | −0,1 / +0,1 | −0,1 / +1,3 |
| Quota di guadagno dalla valuta migliore | 26% (corona svedese) | 25% (corona svedese) | 25% (corona svedese) |

La probabilità di 1,00 conta solo le tre ricette, come vuole l'esame: **non conta le migliaia di tentativi fatti per trovarle**. Per questo ci sono i segnali mescolati più sotto e gli anni di giudizio.

## La prova come è scritta
Terreno: `/home/user/agentic_trading_system/forex/ricerca/prova_083/REGOLE.md`. Valute emergenti e scandinave, prezzo e interessi insieme, tenute da tre giorni a sei mesi, discesa fino al 30%, al massimo 5 volte il conto.

## Le ricette in parole
Ordini alle 9:00 di New York, con quello che si sapeva la sera prima.

**Paniere delle sei** (corona svedese e norvegese, zloty, rand, peso messicano, dollaro di Singapore), tutte nello stesso verso contro dollaro:
* **A, dopo la Federal Reserve.** Dal giorno dopo ogni riunione programmata si compra dollaro per sette giorni di scambio. Nel resto del tempo si tiene una quota piccola nel verso opposto, così in media non si scommette sul dollaro.
* **B, sorprese di crescita.** Si sommano le sorprese dei dati di crescita fuori dagli Stati Uniti (uscito meno previsto) con una memoria di qualche mese. Se sono buone si comprano le valute, se sono cattive si vendono. Il peso è doppio se il prezzo è d'accordo, zero se è contrario.
* **C, gestori contro fondi a leva** (solo ricetta 3). Si segue chi gestisce denaro per altri quando si sposta verso le valute rischiose, contro i fondi a leva.

**Paniere dell'Europa** (corona danese, svedese e norvegese, zloty):
* **D, coperture di fine mese.** Se nel mese la borsa americana è salita, dal quartultimo all'ultimo giorno di scambio si comprano le valute europee; se è scesa si vendono.
* **E, ritorno** (ricette 1 e 3). Dall'ultimo giorno del mese al sesto del mese dopo si fa il contrario.

I pesi, le quote e i giorni di decisione sono scritti in testa al programma. Non c'è niente che impari dai rendimenti, quindi niente da riallenare.

## Anno per anno, prima e dopo le spese (somma dei giorni, punti)
| Ricetta 1 | 2016 | 2017 | 2018 | 2019 | 2020 |
|---|---|---|---|---|---|
| Prezzo | 24,6 | 28,4 | 60,1 | 58,3 | 52,6 |
| Differenza e scarto | −2,7 | −2,9 | −3,1 | −3,9 | −3,6 |
| Interessi incassati | 0,7 | 2,8 | 1,8 | 2,5 | 1,2 |
| Interessi pagati | −1,5 | −1,5 | −1,4 | −1,6 | −1,8 |
| Netto | 21,1 | 26,8 | 57,4 | 55,3 | 48,4 |

Ricetta 2, netto: 18,5 / 24,6 / 46,0 / 40,1 / 36,0. Ricetta 3, netto: 25,5 / 38,3 / 59,9 / 56,3 / 73,3.
Per pezzi, Sharpe 2016-2018 e 2019-2020: ricetta 1 1,90 e 2,84; ricetta 2 1,58 e 2,43; ricetta 3 1,83 e 2,93. Senza marzo e aprile 2020: 2,49, 1,99, 2,34. Il guadagno viene dai due versi: nella ricetta 1, 325 operazioni comprando dollaro e 343 vendendolo, tutte e due in guadagno.

**Motivo per motivo** (con la grandezza della ricetta 3, netto, somma dei giorni):
| Motivo | 2016 | 2017 | 2018 | 2019 | 2020 | Sharpe |
|---|---|---|---|---|---|---|
| A, sette giorni dopo la Fed | 19,4 | 4,2 | 30,3 | 21,9 | 18,0 | 1,20 |
| A, quota opposta nel resto del tempo | −5,6 | 8,7 | −6,3 | 3,6 | −11,9 | −0,20 |
| B, sorprese di crescita | −18,1 | 7,2 | 19,9 | −4,6 | 26,9 | 0,54 |
| C, gestori contro fondi | 9,4 | −2,2 | 8,1 | −7,1 | 19,3 | 0,68 |
| D, coperture di fine mese | 12,2 | 4,4 | 2,7 | 17,4 | 12,5 | 1,09 |
| E, ritorno dopo la fine del mese | 4,1 | 3,0 | 25,3 | 33,0 | 19,9 | 1,51 |

Fra loro i motivi sono quasi slegati: legami fra −0,20 e +0,19, tranne le due parti di A, −0,43. Per valuta: `/home/user/agentic_trading_system/forex/ricerca/prova_083/per_coppia.csv`. Nella ricetta 1 le sette coppie chiudono tutte in guadagno sul periodo; in un solo caso su 35 una coppia perde in un anno (peso messicano nel 2016, −0,6).

## Chi paga
* **A.** Chi compra valute rischiose nel sollievo del giorno della riunione: nel 2013-2020 il prezzo sale di circa 10 punti base il giorno stesso e ne perde circa 65 nei sette giorni dopo. Si conosce dagli studi sul ciclo delle riunioni nelle borse; perché duri sette giorni non è chiaro.
* **B.** Chi cambia le proprie coperture e i propri investimenti lentamente: la sorpresa si vede ancora nel cambio dopo 40-160 giorni.
* **C.** I fondi a leva che stanno dalla parte opposta dei gestori. È la spiegazione degli studi sui flussi; qui non è dimostrata.
* **D.** I fondi esteri che possiedono azioni americane e coprono il cambio: se le azioni salgono devono vendere altro dollaro entro il cambio di riferimento delle 16:00 di Londra dell'ultimo giorno. La spinta cresce proprio fino a quell'ora.
* **E.** Un terzo circa è quella spinta che torna indietro. Sul resto del guadagno (fino al sesto giorno del mese dopo) **non si capisce** chi paga.

## Le prove che non è solo caso, e quelle che mancano
| Motivo | Quanto è visto fuori dal 2016-2020 |
|---|---|
| A | 172 riunioni dal 1999: dollaro in media più forte, t 4,1. Nel 1999-2006, non guardato quando la finestra è stata scelta, stesso segno, t 1,9 (misurato contro la media dei mesi prima). In perdita nel 2002-2004 |
| B | 2008-2020: Sharpe prima delle spese 1,14, 1,21 e 0,93 in tre pezzi. Su 500 spostamenti a caso delle sorprese nessuno arriva al vero (1,07; il massimo è 0,93) |
| A e B insieme, conto approssimato con le spese, senza differenza dei tassi | 2008-2015: 14 punti l'anno, un anno in perdita su otto (2012, −3). 2000-2007, quasi tutto solo A: 10 punti l'anno, in perdita 2000 e 2004, discesa 23% |
| D | Solo 2015, in guadagno. La borsa di prima non è fra i dati; con il cambio australiano-yen al suo posto lo stesso segno c'è dal 2005, debole |
| E | Solo 2015, in guadagno. Con lo stesso sostituto **c'è dal 2011 e non nel 1999-2010, dove il segno è contrario**: è il motivo meno sicuro, trovato per ultimo |
| C | Niente prima del 2016. Applicato valuta per valuta alle principali non dà quasi niente |

**Segnali mescolati** (`ricerca_55`):
* Le tre ricette con le date della Fed spostate, le sorprese e i fondi fatti scorrere e la borsa dei mesi scambiata, 200 volte: Sharpe medio −0,27, −0,23, −0,26; il massimo è 0,92, 1,10, 0,80 contro 2,28, 1,88, 2,26 veri. Perdono in media 5-7 punti l'anno per le spese e chiudono cinque anni su cinque in guadagno una volta su cento.
* Una **ricerca uguale** che sceglie il meglio fra 192 finestre della Fed, 60 forme delle sorprese e 16 dei fondi: su segnali mescolati trova in media Sharpe 1,23, e in 95 casi su 100 meno di 1,59. Sui segnali veri 1,74: la batte una volta su cento.
* **Uno per uno, sul solo 2016-2020, i motivi non sono così chiari**: la ricerca sui mescolati pareggia quella vera nel 5% dei casi per la Fed, nel 16% per le sorprese, nel 30% per i fondi, nell'11% per le coperture, mai per il ritorno.

## Implementazione
| File in `/home/user/agentic_trading_system/forex/ricerca/prova_083/` | Cosa fa |
|---|---|
| `ricette.py` | le tre ricette, da solo (impronta md5 `e8fde582219b799d0ba0bb6e3a5ad1ca`; non ancora salvato in git) |
| `serie_ricetta_N.csv`, `operazioni_ricetta_N.csv.gz` | un numero per ogni giorno di calendario; operazioni senza prezzi |
| `misure.py`, `misure.csv`, `per_coppia.csv`, `motivi_legami.csv` | tutte le misure |
| `controlli.py`, `controllo_fine.py` | i controlli qui sotto |
| `ricerca_01` - `ricerca_78`, `base.py`, `lab.py`, `comune.py`, `modello.py`, `sorprese.py`, `segnali.py`, `lungo.py` | la ricerca |
| `varianti.csv`, `vicine.csv` | registro; 74 versioni vicine alla ricetta 1 |

**Controlli passati**: (1) tagliando tutti i dati alla sera prima, il peso di 40 giorni a caso non cambia; (2) fermando tutti i dati al 15 novembre 2017 e al 20 marzo 2020 la serie è identica fino a quel giorno; (3) cinque operazioni a caso rifatte dai minuti: interessi entro 1 centesimo, prezzo e spese entro 10 centesimi (il programma converte la spesa al cambio dell'ordine, il conto a mente a quello dell'uscita); (4) la somma delle operazioni è il guadagno del conto.

## Versioni provate
35 famiglie e circa 66.000 versioni; tolte due scansioni larghe di appuntamenti e date, circa 11.400. Il registro è `varianti.csv`, in sola aggiunta; i conti per famiglia sono arrotondati dove i programmi sono stati rilanciati. Le tre ricette delle 15:09 senza i motivi di fine mese sono state sostituite alle 15:30, prima di ogni consegna.

**Scartate** dopo averle provate: tendenza e ritorno del prezzo su ogni coppia; interessi da soli; profilo dentro il mese (regge prima delle spese, non dopo); modello che impara dai prezzi; lira turca (con l'interesse vero più caro di 20 punti quasi sparisce); altre banche centrali; finestre dell'anno; rendimenti, borse, oro e petrolio come motivi lenti; mosse dei tassi; ore asiatiche (era la differenza che si allarga alle 17:00, non un guadagno).

## Sensibilità alle versioni vicine
Su 74 versioni attorno alla ricetta 1 lo Sharpe va da 1,74 a 2,46 e il guadagno da 28 a 60 punti l'anno. Un anno in perdita compare in tre casi: senza il motivo A (2016, −2,9), uscendo dalla finestra della Fed due giorni prima (2016, −4,7) o due giorni dopo (2016, −3,3). **Il 2016 è quindi l'anno fragile.** Ora dell'ordine (3, 7, 8, 11, 13), panieri, memorie e pesi cambiano poco.

## Anomalie e possibili errori
* Discesa, leva e perdita nel giorno: a 5 volte il conto una giornata come il 9 marzo 2020 costa circa il 10%.
* Alle 9:00 mancava il prezzo in 20 decisioni su 2.163 (26 dicembre 2016, settimana dal 20 febbraio 2017 e pochi altri giorni): quelle entrate sono slittate o saltate. Nessuna uscita è slittata.
* Nel 2023 i buchi dei prezzi cadono proprio fra le 6 e le 20 di New York e queste coppie non hanno la seconda fonte: entrate e uscite slitteranno più spesso. Le uscite slittate vanno contate a parte.
* La quota opposta di A da sola perde un po': sta nelle ricette perché toglie la scommessa sul dollaro.

## Versioni non previste che proporrei (non eseguite)
* Le stesse ricette sulle principali contro dollaro, dove i motivi A, B e D si vedono uguali e le spese sono la metà.
* Il motivo D con uscita alle 11:00 di New York dell'ultimo giorno (cambio di riferimento di Londra) e tenuta di due giorni: fuori da questo terreno, che chiede almeno tre giorni.

## Domande aperte
1. Il lotto minimo di 1.000 dollari è una mia ipotesi: qual è quello vero dell'intermediario?
2. La banca centrale del Sudafrica decide spesso il giovedì alle 15:00 di Pretoria: conviene aggiungere le sue date al file delle banche centrali?

## Che cosa non è verificato
Il 2021-2024. Le date della Fed 1999-2006, scritte a memoria (non entrano nelle ricette). La borsa prima del novembre 2014. Le spese prima del 2016. Il valore vero degli scarti alle 9:00 di New York. Se il previsto del calendario economico era proprio quello noto la sera prima.

## Fatti per la scheda
* Le coppie con emergenti e scandinave hanno il prezzo di vendita più basso dell'ultima ora prima delle 17:00 di New York, perché la differenza si allarga: un rendimento misurato da quella chiusura alla notte contiene una salita che non si può incassare (2 gennaio 2027).
* La borsa americana giornaliera di `anni_di_ricerca.indici()` porta il giorno giusto: legame 0,997 con l'indice a un minuto a ritardo zero; nei giorni di festa americana la casella è vuota e va riempita con l'ultima chiusura (2 gennaio 2027).

## Letture scelte
Tutte in `/home/user/agentic_trading_system/forex/ricerca/prova_083/AMBIGUITA.md`, con l'ora e con il posto di ogni spesa.
