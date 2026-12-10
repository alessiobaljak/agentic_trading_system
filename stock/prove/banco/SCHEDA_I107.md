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
* **Precisazione prima del calcolo (8 dicembre 2026, decisa dalla sessione principale dopo la revisione separata del lotto 5b): vince
  la regola scritta, non l'elenco.** La regola è quella del primo punto qui sopra: «ogni coppia ProShares a 2 volte del 2016 con un fondo
  non a leva sullo stesso sottostante», con il metro «vicino, non uguale» che la scheda già usa (USO per UCO e SCO, gli SPDR per i
  settori del Dow Jones). L'elenco di 23 ne lasciava fuori nove, che quindi **entrano**:
  * con lo stesso indice: IEF (UST, PST), EWZ (UBR, BZQ), VGK (UPV, EPV), IBB (BIB, BIS);
  * con il metro «vicino»: UNG (BOIL, KOLD), XLI (UXI, SIJ), XLP (UGE, SZK), XLY (UCC, SCC), SOXX (USD, SSG).

  I sottostanti diventano **32** (64 fondi di ProShares). **La condizione «del 2016» è stata controllata l'8 dicembre 2026** sui file
  storici di ProShares (lo stesso indirizzo del caricatore; chieste solo le ultime righe di ogni file, le più vecchie, e la data della
  riga più recente, senza usare né salvare i valori): la prima riga di ogni file è prima del 1° gennaio 2016, quindi tutte e due le
  metà di ogni coppia erano quotate quel giorno: UXI, SIJ, UGE, SZK, UCC, SCC, USD e SSG dal 29 gennaio 2007; PST dal 28 aprile 2008;
  BZQ ed EPV dal 16 giugno 2009; UST dal 19 gennaio 2010; BIB e BIS dal 7 aprile 2010; UBR e UPV dal 27 aprile 2010; BOIL e KOLD dal 4
  ottobre 2011. La riga più recente di tutti i 18 file è del 7 dicembre 2026: nessuno dei 18 fondi ha chiuso prima della fine del
  periodo. I nomi nei file sono «ProShares Ultra …» per il fondo al rialzo e «ProShares UltraShort …» per quello al ribasso; il caricatore
  ora lo controlla su ogni riga e si ferma se non è così (revisione del lotto 5b).
  **Due domande aperte per la sessione principale, prima del calcolo** (qui non decise):
  * **k:** la sezione 2 dice «k = 5 (un quinto dei 23 sottostanti, arrotondato)». Il programma tiene k = 5, come scritto; con 32
    sottostanti un quinto, arrotondato, sarebbe 6.
  * **Altre coppie trovate nello stesso controllo**, quotate il 1° gennaio 2016 ma chiuse dopo: UMX/SMK (MSCI Messico, il fondo non a
    leva sarebbe EWW; ultima riga del file il 13 settembre 2017), UXJ/JPX (MSCI Pacifico senza il Giappone, EPP; ultima riga il 31 agosto
    2016), UCD/CMD (Bloomberg Commodity; ultima riga il 31 agosto 2016; un fondo non a leva sullo stesso indice non è noto: DJP è una
    nota, non un fondo). Con la regola, le prime due entrerebbero fino alla chiusura (la sezione 4: «quei sottostanti escono dalla data
    di chiusura»). LTL/TLL no: l'ultima riga di TLL è del 29 settembre 2015. Oggi non sono nel programma.
* **Decise dalla sessione principale il 10 dicembre 2026, prima del calcolo («vince la regola», come sopra):**
  * **k = 6**: un quinto dei sottostanti, arrotondato, come dice la sezione 2 per i 23 di allora; con le coppie della regola sono 34, un
    quinto 6,8: si tiene **6** (un quinto dei 32 con i dati quasi tutto il periodo; le due coppie chiuse contano solo fino alla
    chiusura). Se in un mese i sottostanti con il segnale sono meno di 6, il mese sta in contanti, come già per k = 5, e si conta.
  * **Entrano anche le due coppie chiuse dopo il 2016**, fino alla chiusura (tenerle fuori vorrebbe dire scegliere i sopravvissuti):
    EWW (UMX, SMK) e EPP (UXJ, JPX). I file storici di ProShares ci sono ancora (controllati il 10 dicembre 2026, solo date e nomi):
    UMX dal 27 aprile 2010 e SMK dal 16 giugno 2009 al 13 settembre 2017; UXJ dal 27 aprile 2010 e JPX dal 16 giugno 2009 al 31
    agosto 2016; i nomi sono «ProShares Ultra …» e «ProShares UltraShort …». Dopo la chiusura quel sottostante esce dalla scelta.
    UCD/CMD resta fuori (nessun fondo non a leva sullo stesso indice), LTL/TLL anche (chiusa prima del 2016).
