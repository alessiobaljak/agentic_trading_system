# Prova 66 — la revisione separata (5 dicembre 2026, prima del periodo chiuso)

**Chi ha fatto cosa.** Regole, programma e risultati: la sessione «trading stock» (commit `ce3dc3a8` regole 13:10:42 UTC;
`2cd826b5` programma, test e ambiguità chiuse in fondo alle regole 13:40:45; `272e4888` risultati e serie scritti dal lavoro di GitHub
13:41:48; poi `9a23939c` la riga del registro 13:43:37 e `6793c459` l'esame del periodo chiuso `P066b_periodo_chiuso.md` 13:44:10,
scritto prima di guardare quei dati). Questa revisione: **tre revisori separati e una sintesi**, agenti che non hanno scritto né le regole
né il codice, in sola lettura sul repository (unico file scritto: questo; nessun commit). Gli angoli: «riproduzione e sguardo nel
futuro», «tenuta, concentrazione e sensibilità» (con il piano dei controlli scritto prima di aprire i risultati), «esecuzione, costi,
esame e conto delle prove»; la sintesi ha rifatto da sé l'esame della miscela e ha verificato i numeri che decidono. **Nessun dato dopo
il 31 dicembre 2024**: Yahoo (IEF, TLT, SPY e, per le letture, SHY, LQD, HYG), il DTB3 di FRED e le chiusure ufficiali del Nasdaq sono
stati chiesti fino al 2024-12-31 e ogni script si ferma con un errore se una serie va oltre; le serie `*_chiuso` non sono state aperte
(escluse per nome; non sono stati lanciati i due test che le leggono). Dei risultati della prova 37b sul periodo chiuso è stata letta
solo la struttura, con le cifre coperte (restavano visibili alcuni segni: sono della strategia a coppia SPY contro IEF, non di IEF da
solo). Le chiavi di Alpaca non sono in questo ambiente: lo scarto di IEF sulle quotazioni e il demo non si sono potuti controllare.

## Esito: **PASS** per il criterio «entrare nella miscela»; confermata la bocciatura da sola

* **Da sola: bocciata**, confermato. Sharpe oltre i contanti con i costi 0,772 contro 0,732 del tenere lo SPY (passa), costi doppi 0,413
  (passa), trimestri 22 su 32 (passa), ma **Sharpe corretto 0,16** contro la soglia 0,80 (non passa). Anche con i costi veri di un
  ordine all'asta di chiusura lo Sharpe corretto resta 0,44.
* **Il calcolo è giusto e si riproduce** con codice indipendente (due revisori e la sintesi): stessi 2264 giorni, stesse 108 finestre,
  differenza al giorno al massimo 1,4·10⁻⁶ (la rettificata di Yahoo cambia di poco fra due richieste uguali), Sharpe uguali alla terza
  cifra, costi pagati uguali al dollaro.
* **L'esame della miscela rifatto passa**: correlazione 0,019, miscela nuova 0,922 contro 0,873 della miscela e 0,749 dello SPY, t della
  parte 2,31 (2,17 senza marzo 2020), campionamenti 98,0% (96,8-98,3% con tutti i semi provati dai revisori).
* **Il criterio della prova 45 non scatta**: togliendo un mese alla volta (tutti i 98 mesi del periodo della miscela) o un anno alla
  volta (tutti e 9) l'esame passa sempre. Il caso peggiore è senza giugno 2022: t 2,11, t senza marzo 2020 1,96, costi doppi 0,28.
* Nessun problema Bloccante o Alto. Restano sei problemi **Medi**, da leggere prima del periodo chiuso. Il più importante: **dal 14
  gennaio 2021 la parte, al netto dei costi, è debole** (t 0,86), e il periodo chiuso cade in quegli anni.

Con questo PASS le regole (prova 66, sezione «La famiglia e il periodo chiuso», e `P066b_periodo_chiuso.md`) dicono di aprire il periodo
chiuso una volta, con l'esame già scritto e senza toccare niente.

## I problemi

**Bloccanti: nessuno. Alti: nessuno** (nessuno dei tre revisori ne ha trovati; la sintesi non ne ha trovati di nuovi).

**Medio 1 — dal 14 gennaio 2021 la parte, al netto dei costi, è molto più debole.** Sui soli giorni dal 14 gennaio 2021 al 2024 (997)
l'esame della miscela non passa: Sharpe della parte 0,43, costi doppi 0,14, t 0,86 (soglia 1,3), campionamenti 78,9% (78,4-80,5% con i
semi). Prima: Sharpe 1,21, t 2,88, 99,4%. Nella seconda metà del periodo (luglio 2020-2024) Sharpe 0,34, t 0,71. L'effetto prima dei
costi cala meno (IEF nei 3 giorni +0,257% al mese prima, +0,173% dopo; la differenza ha un t di 0,66, cioè non è significativa), ma il
rumore sale del 44% e il costo di un giro (0,068% al mese) mangia il 39% del guadagno invece del 26%. Il 2019-2024, il vero «dopo lo
studio», invece tiene (+0,216% contro +0,226% al mese; l'esame della miscela passa con t 1,67). Il periodo chiuso cade nel regime
debole. Verificato dalla sintesi con codice suo: stessi numeri. Script: `tenuta/c1_concentrazione.py`, `tenuta/c3_stabilita.py`,
`sintesi/esame.py`.

**Medio 2 — il guadagno sta in due giorni, e il più forte non è quello del meccanismo dichiarato.** IEF oltre i contanti, giorno per
giorno: T−2 +12,5 punti base (t 3,1), T−1 +1,6, T +7,8 (t 2,2). Il flusso degli indici avviene alla chiusura di T; il giorno più forte è
quello dalla chiusura di T−3 a quella di T−2. Entrare un giorno dopo (alla chiusura di T−2) dimezza il guadagno (+0,095% al mese, t 1,91);
entrare prima tiene (T−4 +0,198%, T−5 +0,205%). Un'altra spiegazione possibile sono le aste dei titoli a 2, 5 e 7 anni dell'ultima
settimana del mese: non verificata (lo studio dice che l'effetto resta togliendo le aste, nel 1990-2018). Non rovescia niente: la regola
è quella dello studio. Script: `tenuta/c2_finestre_placebo.py` (non rifatto dalla sintesi).

**Medio 3 — l'esame scritto del periodo chiuso boccia circa una volta su quattro anche con l'effetto intatto.** Le quattro condizioni di
`P066b_periodo_chiuso.md`, applicate a ogni blocco di 21 mesi del 2016-2024 (88 blocchi), passano tutte nel **74%** dei blocchi (79% nei
28 blocchi che partono dal 2021); cadono la condizione 2 (sopra i contanti anche con i costi doppi: 75%) e la 3 (senza la finestra
migliore: 78%); la condizione del segnale passa sempre. Una stima grezza dell'angolo «esecuzione»: passa circa il 70% delle volte con
l'effetto del 2016-2024 e circa il 15% senza effetto. Quindi un esito negativo non dimostra che l'effetto sia sparito, e uno positivo
conferma, ma non molto. Verificato dalla sintesi con codice suo (74%, condizione 2 75%, condizione 3 78%). Script:
`tenuta/c5_finestre_21_mesi.py`, `esecuzione/e4_fortuna.py`, `sintesi/blocchi_21.py`.

**Medio 4 — il passaggio della miscela, da solo, non regge al conto delle prove.** Nel registro l'esame della miscela è stato tentato 46
volte (39 con l'esame di oggi) e passato 4 volte al programma (prove 31, 37, 45 e 66); le tre prima della 66 sono cadute alla revisione
separata. Per caso una parte senza vantaggio supera il t di 1,3 il 9,7% delle volte: se ne aspettano 4,5 su 46 (3,8 su 39), quanti se ne
vedono. Il t netto della 66 (2,31, probabilità 1,03% per caso) esce almeno una volta per caso nel 38% dei casi su 46 tentativi e
nell'81% su 158. Con i costi veri dell'asta (t 3,23) le stesse probabilità scendono al 2,8% e al 9,3%. A favore: nel 2016-2024 la
finestra della regola è la migliore delle posizioni del mese e nessuna di 20.000 finestre scelte a caso la raggiunge; contro: nel
2002-2015 una finestra a metà mese (da T−11 a T−9) fa quanto lei (t 3,91). Riguarda il metodo (tutte le prove della miscela), non il
calcolo della 66: per questo decide il periodo chiuso. Verificato dalla sintesi solo nell'aritmetica (9,7%, 38%, 81%). Script:
`esecuzione/e4_fortuna.py`, `esecuzione/conto_registro.py`.

**Medio 5 — l'ordine all'asta di chiusura sul demo non è verificato.** Il codice per l'asta c'è (`stock/avanti/gamma.py`, ordine con
`time_in_force: "cls"`), ma non ha mai eseguito niente: la prova 45 non ha ancora fatto operazioni, e gli ordini d'asta d'apertura della
miscela del 12 novembre sono scaduti senza esecuzione. Mancano: un ordine di prova (tocca il demo: serve l'ok del proprietario); un ripiego
scritto prima (a mercato qualche minuto prima delle 16:00, cioè proprio prima del flusso che la prova sfrutta: quanto costa non si misura
senza dati al minuto); il programma in `stock/avanti/`; i giorni che chiudono alle 13 (4 finestre su 108 nel 2016-2024); il fatto che sul
demo i contanti non rendono, mentre nella prova gli interessi sono il 48% del guadagno (19.308 dei 39.915 dollari). A favore: la decisione
usa solo il calendario, quindi l'ordine può partire ore prima del limite. Non riguarda l'esame, riguarda il passo dopo il periodo chiuso.

**Medio 6 — i conti piccoli.** Con Interactive Brokers «fisso» il minimo di 1 dollaro per ordine pesa: con i costi della regola l'esame
della miscela non passa più sotto circa 2.500-5.000 dollari. Con Alpaca (niente commissioni, frazioni di azione) il problema non c'è.
Script: `esecuzione/e2_costi.py` (non rifatto dalla sintesi).

**Bassi.**

1. **La rettificata di Yahoo cambia di poco fra due richieste uguali** (fino a 3,2·10⁻⁶ al giorno): la serie committata si riproduce a
   1,4·10⁻⁶, non al bit; lo Sharpe cambia alla quarta cifra. Utile scriverlo nei risultati delle prove che usano Yahoo.
2. **Il 98% e le azioni delle commissioni usano la chiusura di T−3**, che quando si manda l'ordine all'asta non si conosce ancora: è
   l'approssimazione di sempre; sul demo l'ordine va calcolato con l'ultimo prezzo prima dell'asta.
3. **L'uragano Sandy (ottobre 2012)**: due giorni di sguardo nel futuro, dichiarati nelle regole, +0,27% di IEF in un mese degli anni che
   si leggono e basta; nel 2016-2024 nessuna finestra è toccata.
4. **Il DTB3 è scaricato fino al 2026-12-03**: sono tassi, non prezzi, e nell'esame della 66 entrano solo quelli fino al 2024 (servono
   per le serie `*_chiuso` dell'asticella). Con il DTB3 tagliato al 2024 l'esame è identico (angolo «esecuzione» e sintesi).
5. **L'asticella conta anche le 10 serie `*_chiuso`** (già segnalato nelle revisioni delle prove 37 e 45, ancora aperto): senza, 43
   gruppi invece di 47 e Sharpe corretto 0,17 invece di 0,16. Non cambia niente.
6. **Il registro**: «Totale nel conto: 158» è giusto, ma il numero fra parentesi «147 prove» non torna: con 8 aperture del periodo
   chiuso dovrebbe essere 150.
7. **La famiglia**: il meccanismo è vicino a quello della prova 37 (flussi di fine mese sulle obbligazioni) e chi ha scritto la 66 ha
   visto i risultati della 37b sul periodo chiuso; ma lì c'era solo la strategia a coppia SPY contro IEF, dominata dallo SPY, mai IEF o
   TLT da soli. La serie della 66 ha correlazione al massimo 0,09 con tutte le serie del conto e fa un gruppo da sola. La scelta di una
   famiglia nuova è difendibile.
8. **I mesi che finiscono di Venerdì santo** (marzo 2018 e marzo 2024: la borsa è chiusa, il mercato dei titoli del Tesoro forse aperto
   con chiusura anticipata): la strategia vende il giovedì, la fine del mese degli indici potrebbe essere il venerdì. Le due finestre
   hanno guadagnato (IEF +0,75% e +0,44%); senza tutti e due i mesi l'esame passa (t 2,18, campionamenti 96,5%). Script:
   `sintesi/venerdi_santo.py`, `sintesi/blocchi_21.py`.
9. **Il t della parte** è contato su tutto il 2016-2024 (2,31); sui soli giorni della miscela è 2,02. Tutti e due sopra 1,3; le regole non
   dicono quale (come nelle prove 37 e 45).
10. **La concentrazione**: il mese migliore (giugno 2022) fa il 10,0% del guadagno netto, i 5 migliori il 46,6% (con mesi a caso della
    stessa media e oscillazione la mediana è 43,6%: concentrazione normale). Togliendo i 5 mesi migliori l'esame cade (costi doppi
    −0,02, t senza marzo 2020 1,24), ma togliendo anche i 5 peggiori passa (t 2,37). Togliendo insieme il 2020 e il 2022 cade la
    condizione «miscela nuova più alta dello SPY», perché lo SPY (1,379) supera la miscela della prova 25 da sola (1,269): è un limite
    della miscela di base, non della parte nuova.

## I controlli fatti

1. **Riproduzione** (`riproduzione/script/rifai.py`, `diff.py`, `equivalenza.py`; `tenuta/c0_riproduci.py`; `esecuzione/e1_esame.py`;
   `sintesi/esame.py`). Serie rifatta da zero da due revisori e dalla sintesi: 2264 giorni, 108 finestre (dal 26-29 gennaio 2016 al
   26-31 dicembre 2024), guadagno +39,914% contro +39,915%, Sharpe 0,772 / 0,413 / 1,127 (con i costi / doppi / senza), t 2,314,
   commissioni 1.170 $ e scarto e slittamento 7.377 $. Fuori dalle finestre la differenza è 3·10⁻¹⁶; il `conto` del programma sugli
   stessi dati del revisore coincide a 3,3·10⁻¹⁶. `P066_miscela.csv` è esattamente tre quarti `P025_miscela` più un quarto la parte
   (1,5·10⁻¹⁶). **OK.**
2. **Sguardo nel futuro** (`riproduzione/script/calendario.py`). I 5645 giorni di IEF coincidono con le sedute ufficiali della borsa di
   New York (libreria `exchange_calendars`); le 269 finestre sono uguali a quelle del calendario ufficiale; T e T−3 vengono solo dal
   calendario, mai da un prezzo; l'unica finestra diversa dal calendario «noto prima» è ottobre 2012 (Sandy, dichiarata). Nessun giorno
   fermo con volume zero. **OK.**
3. **Cedole e rettificata** (`riproduzione/script/cedole.py`, `cedole2.py`). Nel 2016-2024 nessuno stacco di IEF o di TLT cade fra T−3
   e T (99 alla prima seduta del mese, 9 a metà dicembre): il guadagno nelle finestre è tutto prezzo. Nel 2002-2015, negli 8 stacchi
   dentro i giorni tenuti, la cedola si conta una volta sola. La cedola nascosta nella rettificata è quella dichiarata entro lo 0,09%.
   **OK.**
4. **I costi e il prezzo** (`esecuzione/e2_costi.py`, `e3_scarto.py`, `e5_seconda_fonte.py`). La chiusura di Yahoo di IEF è uguale alla
   chiusura ufficiale del Nasdaq (il prezzo dell'asta) in tutti i 194 giorni di acquisto e vendita dal dicembre 2016 al 2024. I costi
   della regola (circa 3,5 punti base per lato, 0,82% l'anno) sono circa 7 volte quelli veri di un ordine all'asta con Interactive
   Brokers (0,11% l'anno; con Alpaca 0,03%). L'esame della miscela cade solo a circa 1,5 volte i costi della regola (alla condizione dei
   costi doppi). **OK, prudenti.**
5. **L'esame da sola** (`esecuzione/e1_esame.py`, `sintesi/esame.py`): bocciata alla condizione dello Sharpe corretto (0,16; senza le
   serie `*_chiuso` 0,17). **Bocciatura confermata.**
6. **L'esame della miscela** (`esecuzione/e1_esame.py`, `tenuta/c0_riproduci.py`, `sintesi/esame.py`, quest'ultimo senza importare il
   codice della prova): tutti i numeri del file dei risultati; campionamenti 96,8-98,3% con 20 semi (angolo «esecuzione») e 97,0-98,2% con altri 20 (sintesi). **Passa.**
7. **Un episodio alla volta, il criterio della prova 45** (`sintesi/esame.py`, uscita `sintesi/esame_mesi.txt`; i giorni si tolgono dopo
   il conto oltre i contanti, altrimenti il primo giorno dopo il buco pagherebbe i contanti di tutto il periodo tolto). Tolto ognuno dei
   98 mesi: passa sempre (t minimo 2,11 e costi doppi minimi 0,28 senza giugno 2022; campionamenti minimi 96,4% senza settembre 2022;
   margine minimo della miscela nuova +0,042 senza novembre 2021). Tolto ognuno dei 9 anni: passa sempre (t minimo 1,93 senza il 2016 o
   senza il 2020; campionamenti minimi 94,2%). Anche senza il mese migliore, il 2022 intero, il 2020 intero e marzo 2020
   (`tenuta/c1_concentrazione.py`). **OK.**
8. **Stabilità nel tempo** (`tenuta/c3_stabilita.py`). IEF nei 3 giorni sopra zero in tutti i 22 anni dal 2003 al 2024; 2016-2018
   +0,226% e 2019-2024 +0,216% al mese. **OK, con il Medio 1.**
9. **La finestra e i finti segnali** (`tenuta/c2_finestre_placebo.py`, `riproduzione/script/lettura.py`). A metà mese −0,093% al mese
   (t −1,49); con 5000 finestre a caso la regola fa meglio con probabilità per caso sotto 0,02%; prova dei segni 68 mesi su 108 (0,45%).
   Il guadagno cresce con la durata del fondo (SHY +0,051%, IEF +0,219%, TLT +0,346% al mese); lo SPY in quei giorni non ha niente di
   speciale. LQD (+0,222%, t 3,60) e HYG (+0,177%) hanno l'effetto anche loro. **OK, con il Medio 2.**
10. **L'esame del periodo chiuso provato sul passato** (`tenuta/c5_finestre_21_mesi.py`, `sintesi/blocchi_21.py`): vedi il Medio 3.
11. **Il conto delle prove e la famiglia** (`esecuzione/e4_fortuna.py`, `esecuzione/conto_registro.py`): il registro conta +2 (totale
    158), giusto; vedi il Medio 4 e i Bassi 6 e 7.
12. **I test del programma**: `stock/tests/test_p066.py`, 17 passati; non lanciati i 2 che caricano tutte le serie salvate, comprese le
    `*_chiuso` (lanciati con `python -B -p no:cacheprovider`, il repository resta pulito).
13. **Il demo**: non controllabile da qui (Medio 5).

## Cosa serve prima del periodo chiuso

1. **Niente di bloccante.** Con questo PASS si apre il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una volta, con
   `P066b_periodo_chiuso.md` così com'è: nessuna regola e nessun numero si tocca.
2. **Prima di aprirlo, scrivere cosa ci si aspetta** (Medi 1 e 3), così l'esito non si legge male: l'esame scritto passa circa 3 volte su
   4 con l'effetto intatto e circa 1 su 7 senza effetto; dal 2021 la parte netta è debole. Un esito negativo non prova che l'effetto sia
   sparito; uno positivo conferma, ma non molto (Medio 4).
3. **Correggere il registro** (Basso 6: 150 invece di 147).
4. **Solo se il periodo chiuso passa, e prima di qualsiasi demo**: le cose del Medio 5 (ordine di prova all'asta con l'ok del proprietario,
   ripiego scritto prima, giorni corti, contanti che sul demo non rendono, programma in `stock/avanti/`), la revisione del percorso degli
   ordini e l'ok del proprietario.

## Domande aperte

1. **Il Venerdì santo**: a fine marzo 2018 e marzo 2024 la fine del mese degli indici era il venerdì (mercato del Tesoro aperto) o il
   giovedì? Non cambia l'esame (Basso 8), ma conta per il demo.
2. **Il giorno T−2 dipende dalle aste dei titoli a 2, 5 e 7 anni?** Si può controllare con le date delle aste pubblicate da
   TreasuryDirect fino al 2024.
3. **LQD** ha lo stesso effetto (t 3,60): vale una prova a sé, scritta prima, dopo il periodo chiuso di questa? E sarebbe la stessa
   famiglia o una nuova?
4. **Un'asticella anche per l'esame della miscela?** Passa per caso circa una volta su dieci (Medio 4): è una decisione di metodo per tutte
   le prove, non della 66.
5. **Il ripiego a mercato prima delle 16:00** perde una parte dell'effetto? Senza barre al minuto di IEF (servono le chiavi di Alpaca in
   questo ambiente) non si misura.

## Gli script dei revisori

Tutti fuori dal repository (la cartella si può svuotare), sotto
`/tmp/claude-0/-home-user-agentic-trading-system/55688ced-bd2e-59dc-8673-d3e30f31b49e/scratchpad/rev66/`, ognuno con il suo
`rapporto.md`:

* `riproduzione/script/`: `scarica.py`, `scarica_q1.py`, `rifai.py`, `diff.py`, `equivalenza.py`, `lettura.py`, `calendario.py`,
  `cedole.py`, `cedole2.py`.
* `tenuta/`: `PIANO.md` (scritto prima dei rendimenti), `comune.py`, `scarica.py`, `c0_riproduci.py`, `c1_concentrazione.py`,
  `c2_finestre_placebo.py`, `c3_stabilita.py`, `c5_finestre_21_mesi.py` (con le uscite `c*_out.txt`).
* `esecuzione/`: `comune.py`, `e1_esame.py`, `e2_costi.py`, `e3_scarto.py`, `e4_fortuna.py`, `e5_seconda_fonte.py`,
  `conto_registro.py` (con le uscite `.out`).
* `sintesi/`: `PIANO.md`, `scarica.py` (IEF, SPY e DTB3 fino al 2024-12-31), `esame.py` (serie rifatta ed esame della miscela senza il
  codice della prova, un mese e un anno tolti alla volta; uscita `esame_mesi.txt`), `venerdi_santo.py`, `blocchi_21.py`. Si lanciano con
  `python3 -I <script> <cartella sintesi/dati> <repository>` (`scarica.py` e `venerdi_santo.py` con la sola cartella dei dati).
