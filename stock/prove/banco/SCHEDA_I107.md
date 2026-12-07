# Scheda I107 — i flussi dei fondi a leva, contro corrente, su tutte le classi

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I107 di
`REGISTRO.md`, lotto 5 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

La stessa idea della I106 su tutti i sottostanti che hanno una coppia di fondi a leva (al rialzo e al ribasso): indici, settori, paesi,
obbligazioni, materie prime e valute. Si compra quello su cui gli scommettitori sono stati più pessimisti.

* Brown, Davies e Ringgenberg, *Review of Finance* 25 (2021), versione accettata (http://hdl.handle.net/10150/661294): fra i fondi, quelli
  con i flussi più bassi battono quelli con i flussi più alti, di più fra i fondi a leva.
* Davies, «Speculation Sentiment», *JFQA* 57 (2022), versione di lavoro del 2020, equazioni 1-4 (la stessa misura della I106).

## 2. La forma

**D** (rotazione fra fondi), **k = 5** (un quinto dei 23 sottostanti, arrotondato).

## 3. Il segnale esatto

* **I sottostanti, i loro fondi e le coppie ProShares a 2 volte** (al rialzo, al ribasso), esistenti nel 2016:
  * indici: SPY (SSO, SDS), QQQ (QLD, QID), DIA (DDM, DXD), IWM (UWM, TWM), MDY (MVV, MZZ), IJR (SAA, SDD);
  * esteri: EFA (EFO, EFU), EEM (EET, EEV), EWJ (EZJ, EWV), FXI (XPP, FXP);
  * settori: XLF (UYG, SKF), XLE (DIG, DUG), XLK (ROM, REW), XLB (UYM, SMN), XLU (UPW, SDP), XLV (RXL, RXD), IYR (URE, SRS);
  * obbligazioni: TLT (UBT, TBT); materie prime: GLD (UGL, GLL), SLV (AGQ, ZSL), USO (UCO, SCO); valute: FXE (ULE, EUO), FXY (YCL, YCS).
* **Il segnale**, uguale alla I106: azioni in circolazione del penultimo giorno di borsa del mese, corrette per i frazionamenti; netto = Δ
  rialzo − Δ ribasso; segnale = netto − (a + γ · netto del mese prima), con a e γ stimati sui soli mesi fino alla decisione.
* Un sottostante entra solo nei mesi in cui **tutti e due** i suoi fondi hanno i dati (un fondo chiuso lo toglie da lì in poi).
* Si comprano i **5 sottostanti con il segnale più basso**, pesi uguali, 98% del conto; si tiene un mese.

## 4. I dati

* I file storici di ProShares (azioni in circolazione giorno per giorno), gratis; **caricatore nuovo** (`dati/proshares.py`, lo stesso
  della I106). **Dato che può mancare:** i fondi ProShares chiusi negli anni potrebbero non avere più il file sul sito; lo storico si
  compra da Bloomberg o ETF Global (prezzo non verificato). Senza i file, quei sottostanti escono dalla data di chiusura (si conta).
* Chiusure rettificate di Alpaca dei 23 fondi; DTB3 di FRED. Decisioni da fine gennaio 2016 a fine novembre 2024.

## 5. La famiglia

**Nuova: «flussi dei fondi a leva»** (con la I106 e la I105).

## 6. La previsione scritta prima (non decide)

Nessun t stimato. Il revisore del 6 dicembre l'aveva scartata così: lo studio usa un segnale solo per tutto il mercato americano; quello
che resta non copre i costi.

## 7. I punti che la forma lascia aperti, chiusi prima

* **L'elenco dei «21 sottostanti» del 6 dicembre non è stato salvato:** si rifà qui con una regola (ogni coppia ProShares a 2 volte del
  2016 con un fondo non a leva sullo stesso sottostante): 23.
* **I fondi di settore** di ProShares seguono gli indici Dow Jones dei settori, quelli SPDR gli indici S&P: vicini, non uguali.
* **Il segnale grezzo, non standardizzato** fra le classi (come le classifiche dello studio): i fondi piccoli hanno variazioni grandi e
  finiranno più spesso agli estremi.
* **Solo il lato comprato** (la forma D).
