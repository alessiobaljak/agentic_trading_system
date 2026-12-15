# Revisione della prova 223: F5 neutra al mercato al 300% con lo stop del conto vero (N3 contro R = F5 al 300%)

Data: 15 dicembre 2026. Revisore: backtest-auditor (area crypto). Solo periodo di sviluppo (4 gennaio 2021 - 29 dicembre 2024): nessun dato
dal 1° gennaio 2025 letto o stampato (le candele da 1 minuto scaricate sono solo di settimane del 2021-2024; lo script lo controlla).
Riproduzione: `audits/repro/prova223_2026-12-15.py` (parti `rifai base margine minuti2 costi sensi partenze misure esame dati conto tempi
vault soglie taglio anni senzastop`), esiti in `audits/repro/prova223_2026-12-15_esito_<parte>.json`.

### Riepilogo e verdetto

**PASS tecnico dei numeri, e del «no» che le condizioni scritte prima danno.** Nessun problema Bloccante: la prova si rifà identica dal
codice committato (differenza 0 su tutte le serie e le misure), i pesi di un lunedì non cambiano con un pannello tagliato alla domenica
(nove lunedì, differenza 0), costi, funding, margine e liquidazione sono nel conto, i periodi sono quelli dichiarati, e con lo stop
controllato ogni minuto col prezzo mark N3 resta a 0 stop.

Ma come candidata a **sostituire F5 al 300% sul conto vero** i numeri dicono una cosa precisa e più stretta di quella scritta nel registro:

* **Più soldi no.** Senza lo stop N3 e R guadagnano uguale (+2.958% contro +2.972% al tocco, +2.642% contro +2.643% a mercato; differenza
  settimanale +0,011% con t 0,05). Il vantaggio di N3 sul rendimento (+136% contro +128% l'anno) viene tutto dai due stop di R. Nelle 14
  partenze provate dopo l'8 febbraio 2021 (il primo stop di R), R rende di più in 12.
* **Meno discesa e meno stop sì, nello sviluppo.** Senza stop la discesa a fine settimana è −26,5% contro −38,5% e la volatilità 42% contro
  46%; nelle 157 partenze di un anno N3 non tocca mai lo stop (sulle chiusure orarie), R in 53 (34%). Il caso peggiore dentro l'ora
  resta uguale (−51,2% contro −51,8%).
* **Lo «0 stop» è sul filo.** Al minuto N3 passa a 1,4% dal livello dello stop (7 gennaio 2021 alle 01:03, prima settimana della prova). Con
  lo stop a −31,5% (10% più stretto) scatta al minuto e N3 fa +1.770%; a −28% o −42% (±20%) R fa più di N3.
* **Esame 0,67** (soglia 0,80; con la famiglia dentro V 0,65; a mercato 0,63; con il limite oltre lo 0,05% 0,58), e le condizioni 5 e 7
  scritte prima non valgono. Il «no» della prova è giusto; usarla resta una decisione del proprietario.
* **Il codice non può girare sul periodo chiuso senza cambiamenti** (sotto, problema 7): serve un programma per il periodo chiuso, committato
  e rivisto prima dell'apertura, con le regole del periodo chiuso scritte prima.

### Oggetto (strategia, commit, configurazione, periodo, scala di tempo)

* Strategia: N3 = pesi di F5 (prova 24, banda sul funding dei 7 giorni, inverso della volatilità) con i due lati scalati perché la somma dei
  beta sia zero (prova 86: beta sui 90 giorni prima del lunedì, almeno 45; a e b fra 0,5 e 1,5), poi tutto × 1,5 (lorda 300%). Riferimento
  R = F5 al 300% (prova 174 A). Motore orario della 174: stop a −35% dal massimo con pavimento al 65% del capitale della fase, chiusura a
  mercato, liquidazione all'1% e al 2,5%, ripartenza il lunedì dopo (decisione del 12 dicembre), regola della 174 come sensibilità.
* Commit: regole `d44fa50` (15 dicembre 05:53:28) e `d50497b` (titolo, 05:53:36), chiusura prima delle varianti `1aa85c0` (06:03:23);
  codice, verifica e risultati `132820c` (06:06:08). Prima delle regole: la misura della voce 3 `ec39bc2` (05:52:22). Dopo: decisione del
  proprietario `263cd69` (06:09:15). Registro delle varianti: parità fallita alle 05:58:11 (commit `d50497b`), parità rifatta alle
  06:04:20 e varianti alle 06:05:09 (commit scritto `1aa85c0`, codice non ancora committato). Repository locale `62006d0`/`263cd69`;
  nessun modulo usato cambiato dopo `132820c` (`git diff 132820c HEAD -- research/programma6 research/src research/programma7/{duecentoventitreesima,centosettantaquattresima,duecentoquattordicesima,ventiquattresima}.py` vuoto).
* Configurazione: `duecentoventitreesima.py` (M = 1,5, seme 223), `prepara()` di `duecentoquattordicesima.py:37-55` (pannello e ore di
  sviluppo), `centosettantaquattresima.py` (`conta`, `rapporti_orari`, `simula`, `metriche`), `ventiquattresima.py` (`beta_delle_monete`,
  `scala_neutra`).
* Periodo: 208 lunedì dal 4 gennaio 2021 al 23 dicembre 2024 (ultima settimana fino al 29 dicembre), pannello tagliato al 31 dicembre 2024.
* Scala di tempo: decisione settimanale (lunedì 00:00), conto ora per ora dentro la settimana per lo stop.
* Il brief era pulito (nessun giudizio sul risultato). Il messaggio del commit `132820c` e la nota del 15 dicembre contengono un giudizio
  («meglio di F5 al 300%»): non l'ho usato.

### Checklist A–F

#### A. Dati

* **Buchi, doppioni, ordine, orari, valori anomali — OK con note.** Parte `dati`: 254 monete, 10.236 monete-settimana tenute; 50 con giorni
  mancanti nel pannello (peso 2,5 su 416, 0,6%; quasi tutte la settimana del 21 febbraio 2022, il buco dell'archivio del 26-28 febbraio,
  voce 1); 7 monete-settimana «zombi» (BTT gennaio 2022, LUNA maggio 2022, FTT e SRM novembre 2022, WAVES e AGIX giugno 2024, MATIC
  settembre 2024; tutte delisting o migrazioni vere); 24 monete-settimana con il rendimento sopra +100% o sotto −60% (fatti veri: LUNA
  −99,99%, FTT −93%, 1000PEPE +330% il 26 febbraio 2024 con N3 venduta al 3,2%). Candele orarie: nessuna fuori ordine, nessun doppione,
  nessuna oltre il 2024 (`quarta.py:41` toglie i doppioni, l'indice è l'ora UTC dal tempo d'apertura); 77 monete-settimana senza candele
  orarie (0,51% del peso; nel 2024 53, 1,3%), 2.476 ore mancanti dentro le settimane; la settimana del 28 marzo 2022 ha la chiusura
  dell'ora 167 lontana dal rendimento giornaliero fino al 16% (buco dell'1-2 aprile 2022: lo stop lì non vede le ore mancanti). Comando:
  `python3 -I audits/repro/prova223_2026-12-15.py dati`.
* **Funding — OK.** Su 71.652 giorni-moneta tenuti, 236 senza regolamento vero (0,33%, quasi tutti a zero nel pannello) e 27 diversi dal
  vero (monete tolte dal listino, funding azzerato: `seconda.py:133-134`); somma delle differenze 0,0081. Gli orari dei regolamenti sono
  letti dai dati (`seconda.py:91-96`: il regolamento delle 00:00 lo paga chi ha tenuto il giorno prima). Nessun mese «stimato» nel periodo
  (finisce nel 2024). Il pannello ha anche `funding_stimato`.
* **Periodi uguali a quelli scritti — OK.** `DUECENTOVENTITREESIMA.md:32` «dal 4 gennaio 2021 al 31 dicembre 2024 (208 settimane)»;
  `duecentoventitreesima.py:90-91` sceglie i lunedì con lunedì + 6 ≤ 31 dicembre 2024 e controlla 208; serie salvate con
  `vault.controlla_serie` (`:167`). Il beta usa i 90 giorni prima del 4 gennaio 2021 (ottobre-dicembre 2020, sviluppo).
* **Nota (Basso)**: il pannello di sviluppo ha colonne con il nome di un rilancio del periodo chiuso (`LITUSDT_prima_del_2025-12-23`,
  `CTKUSDT_prima_del_2025-04-30`, `CVCUSDT_…2025-05-16`, `CVXUSDT_…2025-07-23`, `MAVIAUSDT_…2025-03-26`, `PUMPUSDT_…2025-07-10`,
  `SLPUSDT_…2025-07-23`, `AIAUSDT_…2026-01-20`): fino al 2024 i valori sono quelli della moneta, quindi nessun effetto sui numeri, ma la
  struttura del pannello porta un'informazione del periodo chiuso.

#### B. Sguardo nel futuro e tempi

* **Segnale alla chiusura, esecuzione dopo — OK.** Pesi decisi con i dati fino alla domenica e l'apertura del lunedì (`terza.py:99-117`
  universo; `ventiquattresima.py:37-40` beta su `r[m-90:m]`, ultimo rendimento quello della domenica); esecuzione all'apertura del lunedì
  00:00 con il limite nella prima ora (`cinquantaseiesima.py:28-53`). **Prova del taglio**: parte `taglio`, nove lunedì (4 gennaio 2021, 8
  febbraio 2021, 17 maggio 2021, 9 maggio 2022, 7 novembre 2022, 18 dicembre 2023, 8 gennaio 2024, 17 giugno 2024, 23 dicembre 2024) con
  il pannello fermo alla domenica più l'apertura del lunedì e sette giorni vuoti: pesi di F5, pesi di N3, beta e universo identici (0,0).
* **Indicatori senza dati futuri — OK.** Nessuna finestra centrata o normalizzazione sull'intera serie nei pesi (taglio pulito).
* **Più scale di tempo — OK.** Il percorso orario parte dall'apertura del lunedì (`centosettantaquattresima.py:104-125`), il rendimento della
  settimana dal pannello giornaliero apertura su apertura (`seconda.py:446-453`, `terza.py:135-138`); nessuna unione fra scale che usi
  una candela non chiusa.
* **Stop e liquidazione nella stessa candela — OK con nota.** Lo stop si controlla sulle chiusure orarie, la liquidazione sul caso peggiore
  dell'ora (lunghi al minimo, corti al massimo: `centosettantaquattresima.py:162-181`). Il bot controlla lo stop al minuto (voce 59):
  parte `minuti2`, nelle 12 settimane di N3 e nelle 9 di R dove il caso peggiore dell'ora passa il livello, valore del conto minuto per
  minuto col prezzo mark da 1 minuto dell'archivio giornaliero di Binance (prezzo scambiato dove manca: 5 monete il 17 maggio 2021, 19
  l'8 febbraio 2021): **N3 0 stop** (minimo 1,014 volte il livello, 7 gennaio 2021 01:03), **R 2 stop** (13 febbraio 2021 03:00 e 31 dicembre
  2023 20:25, invece dell'8 febbraio e dell'8 gennaio 2024 sulle ore), R +2.486% invece di +2.585%.
* **Entrata all'istante della decisione (voce 14) — OK con nota.** Parte `tempi` (senza stop, a mercato): entrando alle 01:00 N3 +2.642% →
  +2.438%, R +2.643% → +2.410%; stesso effetto sulle due, la scelta fra loro non cambia.
* Candele aperte nel bot: niente da segnalare per questa prova (decisione alla mezzanotte del lunedì).

#### C. Esecuzione e costi

* **Commissioni — OK (valori da verificare con Binance).** `motore.py:23` TAKER 0,05%, MAKER 0,02%; scarto 0,01% su BTC, ETH, SOL e 0,02%
  sulle altre (`seconda.py:481-483`); valori confermati dal proprietario il 7 novembre.
* **Ordine limite — PROBLEMA (Alto, tornato; voce 26).** Il limite si conta eseguito se il minimo dell'ora va sotto l'apertura di un niente
  (`cinquantaseiesima.py:30`: `l < o`), mentre il bot manda un ordine al prezzo mark verso le 00:05. Le regole scrivono «esecuzione a
  limite come il bot» (`DUECENTOVENTITREESIMA.md:27`): il codice non lo fa. Parte `costi`, con lo stop: al tocco N3 +2.958% / R +2.585%;
  tutto a mercato +2.642% / +2.303%; limite oltre lo 0,05% +2.300% / +2.023%; oltre lo 0,10% +1.828% (1 stop, 24 giugno 2024) / +1.658%.
  Spese l'anno 4,8 / 7,5 / 10,9 / 15,5 punti. N3 resta sopra R in tutti e quattro i modi.
* **Funding — OK.** Applicato a ogni posizione con il segno giusto (`terza.py:304,307`: il comprato paga se il tasso è positivo), per la
  frazione della settimana nelle settimane con lo stop (`centosettantaquattresima.py:212`).
* **Leva, margine e liquidazione — OK.** Modellati ora per ora sul caso peggiore (1% e 2,5% della posizione): 0 liquidazioni per N3 e R, anche
  senza stop. Nota: dentro la settimana la lorda arriva a 5,2 volte il conto (N3) e 6,7 (R), con 8-9 ore oltre il margine a leva 5.
* **Passi, minimi, capitale — OK.** La prova non simula i filtri; parte `conto` (filtri veri di `bot/portafoglio/filtri_conto_vero.json`,
  passo e valore minimo, chiusure intere permesse, stop sulle ore, ripartenza del lunedì dopo): a 1.000 USDT N3 1.000 → 30.693 (0 stop,
  3,7% degli ordini saltati), R → 26.736 (2 stop, il secondo si sposta al 26 febbraio 2024); a 3.000 N3 ×30,75, R ×26,78.
* **Limiti fissi — OK con nota.** Il conto vero ha i suoi limiti (`conto_vero.py:157,159`: somma dei pesi 3,0, 90% per moneta; il vecchio
  `hard_limits.py` non vale lì, `conto_vero.py:80`). N3 ha la lorda esattamente 3,0 (a + b = 2) e una moneta fino al 71,7% il lunedì e
  all'80,2% dentro la settimana: dentro i limiti, ma vedi problema 6.

#### D. Misure

* **Annualizzazione — OK.** Settimane per 52 (`terza.py:340-341`), anni = settimane × 7 / 365,25 (`centosettantaquattresima.py:255`).
* **Misure riportate — OK con aggiunte dell'audit** (parte `misure`): 208 settimane, 125 positive per N3 (129 R); discesa più lunga 50
  settimane (R 49); Sortino 4,94 (3,51); rendimento medio 1,82% a settimana contro spese 0,09% (lordo 1,37%, funding incassato 0,54%).
* **Concentrazione — OK.** Le 5 settimane migliori fanno il 29% del guadagno (in logaritmo) per N3 e per R; senza di loro N3 +1.023%, R
  +923%. I 3 mesi migliori (marzo e aprile 2021, novembre 2024) il 36% (R 37%).
* **Anni e climi — OK con nota (Medio).** Anni con lo stop: N3 +520 / +34 / +61 / +129%, R +374 / +57 / +51 / +139%. Clima dichiarato qui:
  trimestre di Bitcoin sopra +15% rialzo (77 settimane), sotto −15% ribasso (26), laterale (105). N3 +718% / +67% / +124%, R +284% / +167%
  / +162%. N3 non è neutra in dollari: esposizione netta media +14,7% (da −33% a +53%), beta a posteriori su Bitcoin +0,04 (R −0,13). Guadagna
  di più nei trimestri di rialzo e meno in quelli laterali e di ribasso (2022: +34% contro +57%).

#### E. Eccesso di adattamento e conto delle prove

* **Varianti contate — OK.** Registro: 223 prove, conto 340 (`python3 -m research.src.registro --riepilogo`); `research/trials/
  duecentoventitreesima.csv`: 2 righe di parità (la prima fallita, tenuta), N3 e R con le due ripartenze. Idea della neutralità su F5 già
  provata nella 86 (F5N e 120/80).
* **Esame — PROBLEMA (Alto).** Parte `esame`, mazzo di oggi tagliato allo sviluppo (383 serie, 221 famiglie, V con 179, deviazione 0,71):
  N3 0,675 (t robusto 3,45, 122 settimane efficaci), R 0,500 — uguali alla prova. Con la famiglia dentro V (voce 50) 0,646 / 0,471; regola
  di prima del 27 novembre 0,336 / 0,193; 13 ritardi 0,664; tutto a mercato 0,629 / 0,460; limite oltre lo 0,05% 0,580 / 0,424; R con lo
  stop al minuto 0,489. Il doppione «223 A» (la serie di N3 letta da `asticella.py`) e «223 R» nella famiglia non cambiano niente
  (0,6747 anche senza). Sotto 0,80 in ogni modo.
* **Sensibilità — PROBLEMA (Alto per lo stop e la leva; OK per i parametri del beta).** Parte `sensi`, probabilità con V e N fermi:
  giorni del beta 72 / 81 / 99 / 108 → +2.688% / +2.908% / +2.864% / +3.194%, 0 stop, probabilità 0,65-0,69; minimo di giorni 36-54 e
  limiti 0,4-1,6 / 0,6-1,4 senza effetto (a e b mai ai limiti: a fra 0,89 e 1,18). Leva m 1,2 / 1,35 / 1,65 / 1,8: N3 +1.533% / +2.142% /
  +4.041% / +2.813% (2 stop), R +1.562% / +1.966% / +3.517% / +2.825% (4 stop). Stop (parti `soglie` e `margine`, al minuto):
  −42% N3 +2.958% (0) / R +2.972% (0); −38,5% +2.958% (0) / +2.682% (2); −35% +2.958% (0) / +2.486% (2); −31,5% +1.770% (1) / +1.586% (4);
  −28% +1.719% (2) / +1.990% (4). Sulle chiusure orarie a −30% N3 2 stop e +1.707%, R +2.906%.
* **Parametri liberi e operazioni — OK.** Nessun parametro nuovo (quelli della 86), 208 settimane, circa 49 monete a settimana.
* **Indipendenza delle condizioni — PROBLEMA (Alto).** La misura della voce 3 (`ec39bc2`, 05:52:22) ha mostrato sullo stesso periodo che la
  neutra × 1,5 non scatta i due stop di R e ha la discesa −27% contro −38,5%; le regole sono di 66 secondi dopo e lo dicono
  (`DUECENTOVENTITREESIMA.md:9-12`). Le condizioni 1-3 erano quindi note in anticipo: il loro «sì» non è una prova.
* **Partenze — OK per gli stop, PROBLEMA per il rendimento.** Parte `partenze` (20 partenze fino alla fine): N3 sempre 0 stop; R 2 (partenze
  fino all'8 febbraio 2021), 1 (fino al luglio 2023), 0 (dal 2024). Rendimento l'anno: N3 sopra R nelle 6 partenze fino all'8 febbraio 2021,
  sotto in 12 delle 14 dopo (dal 15 febbraio 2021 117,6% contro 131,7%; dal 1° gennaio 2024 129% contro 147%); la condizione 3 non
  varrebbe in 5 delle 14. Parte `anni` (157 partenze di 52 settimane): N3 mai uno stop, R in 53 (34%); capitale dopo un anno, mediana 1,45
  contro 1,52, sotto 1 in 1 contro 7.

#### F. Riproducibilità e parità

* **Riproducibilità — OK.** Parte `rifai`: il `main` della prova dal codice di `132820c` (uscite dirottate nella cache dell'audit, registro
  spento) dà le stesse condizioni, lo stesso esito, differenza 0 su composti, discese, stop, Sharpe ed esame, e sulle quattro serie
  settimanali (208 righe ciascuna, ultimo lunedì 23 dicembre 2024); 90 secondi. Il `main` è stato chiamato con `RIS` dirottato nella
  cartella temporanea dell'audit e `prove.registra` spento: nessuna riga nuova in `research/trials/`, nessun file scritto in `research/`
  (i tre file cambiati durante l'audit, `buchi_archivio.json`, `scarico_giorni.json`, `tipi_contratto.json`, sono dello scarico dei dati
  della sessione principale, alle 06:17-06:19; i numeri dello sviluppo rifatti dopo sono rimasti identici). Nota (Medio): la prova è girata
  con il codice non ancora committato (registro: commit `1aa85c0`); il codice è entrato con i risultati.
* **Parità con le tabelle vecchie — OK con nota (Medio).** 17-18 settimane del febbraio-giugno 2023 diverse fino a 0,6% (le monete
  differiscono di 1-2: rilanci di BNX dal 22 febbraio 2023 e TLM dal 29 marzo 2023; il caricatore di oggi è quello corretto il 27
  novembre); la tolleranza (1% sul composto) è stata scelta dopo aver visto la parità fallire, ma prima delle varianti, e dichiarata.
* **Parità ricerca-bot — PROBLEMA (Alto, per la promozione).** Il bot non ha F5 neutra: ha il beta e la scalatura giornalieri di G1 neutra
  (`bot/portafoglio/f5.py:246-283`, `:792-819`). Prima di paper, demo o conto vero servono il codice settimanale e un controllo di parità.

### Problemi

| # | Severità | Problema | Come riprodurlo | Correzione suggerita alla sessione principale |
|---|---|---|---|---|
| 1 | **Alto** | Le condizioni scritte prima danno «no»: condizione 5 (2 lunedì con una moneta oltre il 60%, massimo 71,7%), condizione 6 (esame 0,675, sotto 0,80 in ogni modo di contarlo: 0,58-0,66), condizione 7 (−0,5 punti). Leggere la 5 con il 90% del conto vero vorrebbe dire cambiare la regola dopo il risultato (voce 29). | parti `rifai`, `esame`; `risultati_duecentoventitreesima/risultati.json` (`condizioni`) | Nella riga 223 e nel piano del conto vero scrivere che un uso di N3 è un'eccezione del proprietario contro l'esito scritto prima, come per F5 al 300% e la 205 (voci 29 e 62). |
| 2 | **Alto** | Il vantaggio sul rendimento non è di N3: senza stop N3 e R rendono uguale (+2.958% / +2.972% al tocco, +2.642% / +2.643% a mercato; differenza settimanale t 0,05; senza le due settimane degli stop di R −0,15% a settimana, t −0,93). Dopo l'8 febbraio 2021 R rende di più in 12 partenze su 14. Quello che N3 dà davvero nello sviluppo è meno discesa (−26,5% contro −38,5% senza stop), meno volatilità (42% contro 46%) e meno stop (0 contro 53 partenze di un anno su 157). | parti `senzastop`, `misure` (`N3_meno_R`), `partenze`, `anni` | Presentare N3 al proprietario come «stesso guadagno, meno discesa e meno stop», non «più guadagno»; dare accanto le partenze. |
| 3 | **Alto** | Lo «0 stop» è sul filo (voce 58): al minuto N3 passa a 1,4% dal livello (7 gennaio 2021 01:03, prima settimana della prova), sulle ore a 5,8%. Con lo stop a −31,5% scatta al minuto (+1.770% invece di +2.958%); a −30% sulle ore 2 stop e +1.707% contro R +2.906%; a −28% e a −42% R fa più di N3; con la leva 1,8 si equivalgono. | parti `margine`, `minuti2`, `soglie`, `sensi` | Leggere «0 stop» come «0-2» e dirlo; se il proprietario sceglie N3, lo stop del conto vero va lasciato a −35% (non stretto) e la leva a 1,5. |
| 4 | **Alto** | Condizioni non indipendenti e periodo chiuso già visto: la misura della voce 3 sugli stessi dati (05:52:22) mostrava già i punti 1-3, le regole sono di 66 secondi dopo; la 86 (F5N a 200%) ha già i numeri del 2025-2026 (registro, riga 86: F5N +52,1% contro F5 +55,0% l'anno sul 2021-2026). | `git log --format='%h %ci %s' -- research/miglioramenti/misure_f5/ research/programma7/DUECENTOVENTITREESIMA.md`; `DUECENTOVENTITREESIMA.md:9-18` | Scriverlo accanto all'esito del periodo chiuso: non è una prova alla cieca; la prova pulita resta il paper in avanti. |
| 5 | **Alto** (tornato) | Costi del limite «al tocco» contro l'ordine del bot (voce 26), con le regole che dicono «come il bot» (`DUECENTOVENTITREESIMA.md:27`) e il codice che non lo fa. Con lo stop: N3 +2.958 / +2.642 / +2.300 / +1.828% (al tocco / mercato / oltre 0,05% / oltre 0,10%, con 1 stop il 24 giugno 2024), R +2.585 / +2.303 / +2.023 / +1.658%; spese 4,8-15,5 punti l'anno. | parte `costi` | Dare i quattro numeri al proprietario; misurare la quota vera a limite sul demo di G1 al 300%. |
| 6 | **Alto** (tornato, più grande) | Concentrazione (voce 27): N3 porta BLZ venduta al 71,7% del conto il 5 febbraio 2024 (5 monete in quel lato; R 65,6%) e una moneta all'80,2% dentro la settimana (R 72,7%), perché b sale sopra 1 quando il lato venduto ha il beta basso. Un rialzo di circa il 49% di quella moneta da sola (0,35 / 0,717) porta il conto allo stop. | parte `anni` (`peso_massimo`); `risultati.json` (`garanzia`) | Decisione del proprietario su un tetto per moneta o un minimo di monete per lato (idea 97), con una prova scritta prima. |
| 7 | **Alto** | Il codice della 223 non può girare sul periodo chiuso senza cambiamenti (dettaglio sotto). | parte `vault`; `duecentoquattordicesima.py:40,51`; `duecentoventitreesima.py:90-91,167,176,183-188` | Prima dell'apertura: un programma per il periodo chiuso, committato e rivisto, che importa senza toccarle le funzioni della 223 e della 174, più le regole del periodo chiuso scritte prima (domande aperte 1-4). |
| 8 | **Alto** (per la promozione) | Il bot non ha F5 neutra; due calcoli dello stesso segnale (ricerca settimanale, bot giornaliero per G1N) senza controllo di parità. | `bot/portafoglio/f5.py:246-283,792-819` | Codice settimanale nel bot e controllo di parità prima di paper e demo (live-path-reviewer). |
| 9 | Medio | N3 non è neutra in dollari: netta media +14,7% (−33% / +53%), beta su Bitcoin +0,04 contro −0,13; guadagna di più nei rialzi (+718% contro +284%) e meno nei laterali (+67% contro +167%) e nei ribassi (+124% contro +162%); 2022 +34% contro +57%. | parte `misure` | Dirlo al proprietario: N3 sposta il guadagno verso gli anni di rialzo (è anche quello che ha chiesto il 12 dicembre), a scapito degli anni come il 2022. |
| 10 | Medio | Dati: 50 monete-settimana con giorni mancanti (0,6% del peso), la settimana del 28 marzo 2022 con le ore mancanti dell'1-2 aprile (lo stop non le vede), 77 monete-settimana senza candele orarie (1,3% del peso nel 2024). | parte `dati` | Nessuna correzione per questa prova; per il periodo chiuso misurare e dire la quota senza candele orarie (voce 57). |
| 11 | Medio | Codice committato insieme ai risultati; la prova è girata col codice non committato. Rifatta identica, ma per il periodo chiuso la regola 4 di `VAULT.md` chiede il codice già committato. | registro delle varianti (colonna `commit`); `git show --stat 132820c` | Committare il programma del periodo chiuso prima di eseguirlo. |
| 12 | Medio | Parità con le tabelle della 86 e della 174 non a 5e-7 (febbraio-giugno 2023, rilanci di BNX e TLM), tolleranza scelta dopo la parità fallita. | parte `dati` (`parita_86`); registro, riga delle 05:58:11 | Nessuna: il caricatore di oggi è quello corretto; tenere la voce nel backlog. |
| 13 | Medio | Lo stop chiude tutto a mercato al costo normale (0,05% + 0,02%) anche nelle ore di crollo, con 50 monete e il 300%. | `centosettantaquattresima.py:211` | Accanto al numero, una sensibilità con lo scarto dello stop più alto (uguale per N3 e R). |
| 14 | Basso | Le regole chiamano il rapporto `RISULTATI_F5N_TRECENTO.md` (`DUECENTOVENTITREESIMA.md:54`), il file è `RISULTATI_DUECENTOVENTITREESIMA.md`; `VERIFICA.md` è citata da `1aa85c0` ma committata con i risultati (scritta alle 06:03:24, prima delle varianti delle 06:05). | `ls --time-style=full-iso` della cartella dei risultati | Nessuna. |
| 15 | Basso | Nomi delle colonne del pannello di sviluppo con date di rilancio del 2025-2026 (nessun effetto sui numeri). | parte `dati` (`simboli_rilanciati_nel_pannello`) | Nota nel backlog del periodo chiuso. |
| 16 | Basso | La prima settimana paga la variazione dal percorso del 2020, non l'apertura dal vuoto (circa 0,1%). | `centosettantaquattresima.py:160` | Nessuna. |

**Il codice sul periodo chiuso (problema 7), in dettaglio.** Con `vault.pannello_aperto(223)` / `ore_aperte` il codice com'è non gira, per
questi motivi: (a) `prepara()` (`duecentoquattordicesima.py:40,51`) legge sempre `vault.pannello_sviluppo()` e `vault.ore_sviluppo()` e non
ha un modo per ricevere un altro caricatore; (b) le settimane sono scelte fino al 31 dicembre 2024 e controllate a 208
(`duecentoventitreesima.py:90-91`); (c) `vault.controlla_serie` (`:167`) ferma ogni serie che arriva nel 2025; (d) le serie si scrivono con
gli stessi nomi (`:176`) che `asticella.py` legge come «223 A» per l'esame: un giro sul periodo chiuso le sovrascriverebbe, e la regola 4
vuole file che cominciano con `vault_`; (e) parità con le tabelle della 86 e della 174, esame, episodi della condizione 7 (`:27,101-145,
183-223`) sono dello sviluppo; (f) le regole della 223 non dicono cosa deve succedere nel periodo chiuso (allora vale la regola 3 di
`VAULT.md`: netto positivo, Sharpe almeno la metà, cioè 1,13 per N3, discesa non oltre 1,5 volte), né se N3 deve battere R sulle stesse
settimane, né se il conto parte da capo il 6 gennaio 2025 o continua lo stato dello sviluppo, né quale ultima settimana. Oggi l'apertura
non è scritta (`aperture.json` ha solo la 205) e `pannello_aperto(223)` rifiuta. Cosa serve: un programma piccolo (per esempio
`duecentoventitreesima_vault.py`) che costruisce il contesto come `prepara()` ma con `pannello_aperto(223)` e `ore_aperte(223, s)`, sceglie i
lunedì dal 6 gennaio 2025 all'ultima settimana con il funding tutto vero, e chiama senza cambiarle `ventiquattresima.beta_delle_monete`,
`scala_neutra`, `centosettantaquattresima.conta`, `rapporti_orari`, `simula`, `metriche`, `duecentoventitreesima.lun_12dic`, `regola`,
`ap_di`, per N3 e per R, scrivendo solo file `vault_*`; committato prima e mostrato al revisore prima di eseguirlo.

### Problemi tornati da audit precedenti

Letti dopo il verdetto: la tabella dei problemi e le domande di `audits/reports/2026-12-08-F5_300_CONTO_VERO.md` (F5 al 300%, cioè R) e i riepiloghi delle prove 204, 205 e 211 in `audits/INDEX.md` e `audits/AUDIT_LOG.md`.
* Esame sotto la soglia e stop oltre il massimo scritto (8 dicembre, Alto 1; voce 29): tornato (problema 1), ora per N3 0,675 e per R nello
  sviluppo 0,50.
* Ripartenza dopo lo stop (8 dicembre, Alto 2; voce 60): risolto nella ricerca dalla regola del proprietario del 12 dicembre (il lunedì
  dopo), che la prova usa; da verificare nel bot (segnalazioni).
* Limiti al tocco (27 novembre e 8 dicembre; voce 26): tornato (problema 5).
* Una moneta al 65,6-72,7% (8 dicembre, Alto 4; voce 27): tornato più grande (problema 6: 71,7-80,2%).
* Stop sul filo e al minuto contro all'ora (8 dicembre, Medi; voci 58 e 59): tornato, ed è il centro della domanda (problema 3).
* Periodo chiuso non calcolabile con lo stesso codice (13 dicembre, prova 211): tornato (problema 7).
* Miscela o variante «promettente» per l'esposizione al mercato (12 dicembre, voce 61): in piccolo (problema 9).

### Segnalazioni per live-path-reviewer

* Il bot non ha F5 neutra: servono il beta settimanale sull'universo di F5 (100 monete per volume), a e b fra 0,5 e 1,5, il × 1,5, e un
  controllo di parità con `ventiquattresima.scala_neutra` prima di ogni accensione (`bot/portafoglio/f5.py:246-283` è la versione giornaliera
  di G1 neutra).
* La lorda di N3 è esattamente 3,0 = `SOMMA_PESI_MASSIMA` del conto vero (`conto_vero.py:157`; tolleranza 1e-9 in
  `demo_binance.py:178-200`): verificare che arrotondamenti e somme non la facciano rifiutare.
* Una moneta fino al 71,7% il lunedì (limite 90%): verificare cosa fa il conto vero se la supera dentro la settimana (80,2% nello sviluppo).
* Lo stop: il margine di N3 al minuto è 1,4%. Confermare che il bot controlla lo stop col prezzo mark ogni minuto (la ricerca lo fa
  sulle chiusure orarie) e che ripartenza e pavimento seguano la regola del 12 dicembre come `duecentoventitreesima.lun_12dic`.
* L'esposizione netta di N3 va fino a +53% del conto: nessun limite del conto vero la guarda.

### Decisioni per Alessio

1. Usare N3 al posto di F5 al 300% sul conto vero nonostante il «no» (esame 0,67, condizioni 5 e 7)? Quello che porta, nello sviluppo, è
   meno discesa e meno stop, non più guadagno.
2. Il periodo chiuso per la 223: approvare prima le regole (quale discesa, il confronto con R, la partenza da capo o no, l'ultima settimana) e
   il programma, sapendo che la 86 ha già visto il 2025-2026.
3. Quale costo dei limiti usare nei numeri che gli diamo (al tocco, a mercato, oltre lo 0,05%): aperta dal 27 novembre.
4. Un tetto per moneta più basso o un minimo di monete per lato (N3 arriva al 71,7% su una moneta con 5 monete nel lato).
5. Stop e leva: con N3 il vantaggio regge solo con lo stop fra −31,5% e −38,5% e la leva fino a 1,65; restano −35% e 1,5?
6. Commissioni e scarto (0,05% e 0,02%; 0,01% e 0,02%) confermati il 7 novembre: restano.

### Domande aperte

1. Nel periodo chiuso il conto di N3 (e di R) parte da capo il 6 gennaio 2025 (capitale 1, pavimento al 65% di quello) o continua lo stato
   dello sviluppo (massimo e capitale della fase del 29 dicembre 2024)? Non è scritto e cambia gli stop.
2. Quale discesa vale per la regola 3 di `VAULT.md` (a fine settimana −26,5%, sulle chiusure orarie −31,2%, o il caso peggiore −51,2%), e
   per passare basta la regola 3 o N3 deve anche fare meglio di R sulle stesse settimane (che è la domanda del conto vero)?
3. Fino a quale settimana: l'ultima con il funding tutto vero (voce 3 del catalogo) o l'ultima con le candele?
4. Il controllo dello stop al minuto (come il bot) fa parte del giudizio del periodo chiuso o resta un controllo dell'auditor? Lo «stesso
   codice» lo fa sulle ore.
5. La condizione 5 si legge con il 60% scritto (allora «no») o il proprietario la cambia sapendo che è dopo il risultato?

---

## Aggiunta (15 dicembre 2026, 06:45): revisione del programma del periodo chiuso, prima dell'apertura

Oggetto: regole `DUECENTOVENTITREESIMA.md`, sezione «Il periodo chiuso (2025-2026)» (commit `f205196`, 06:34:14); programma
`research/programma7/duecentoventitreesima_chiuso.py` (commit `91083fa`, 06:37:44, non eseguito sul periodo chiuso); prova a secco
`risultati_duecentoventitreesima/vault_secco.json`. Non l'ho eseguito sul periodo chiuso. Ho provato `righe_pronte` solo sullo sviluppo
(parte `pronte` di `audits/repro/prova223_2026-12-15.py`, esito `audits/repro/prova223_2026-12-15_esito_pronte.json`).

### Verdetto: CORREGGERE (1 Bloccante, 2 Alti)

**Bloccante 1 — la fine del periodo la decide il primo buco nei dati del portafoglio** (`duecentoventitreesima_chiuso.py:57-72`, regola 2 della
sezione). `righe_pronte` conta le settimane di fila dal 6 gennaio 2025 e si ferma alla prima dove anche una sola moneta tenuta non ha candele
orarie, ha le candele orarie che finiscono prima della fine della settimana (moneta tolta dal listino, vecchio contratto di un rilancio) o ha
un giorno di funding stimato. Provata sullo sviluppo: dal 4 gennaio 2021 si ferma dopo 42 settimane su 208 (25 ottobre 2021, BTTUSDT senza
candele orarie); dal 3 gennaio 2022 dopo 0 (l'`assert n >= 4` ferma tutto); dal 2 gennaio 2023 dopo 39 su 104 (PERPUSDT); dal 1° gennaio 2024
dopo 0 (XVSUSDT). In tutto 73 settimane su 208 dello sviluppo non passano il controllo, e la 223 le ha contate tutte (le monete senza
candele orarie usano il rendimento della settimana, `centosettantaquattresima.py:114-120`). Sul periodo chiuso la lunghezza giudicata sarebbe
quella che i dati decidono, probabilmente poche settimane o zero, e la fine cadrebbe proprio prima di una moneta tolta dal listino (un fatto
che pesa sul risultato). **Correzione**: (a) riscrivere la regola 2 con una fine fissata solo dalle date, prima dell'apertura: per esempio
l'ultima settimana intera prima del primo giorno della coda del pannello con il funding stimato per l'universo, o l'ultimo giorno scaricato
meno i giorni pubblicati a metà; (b) dentro il periodo trattare le monete senza candele orarie, quelle tolte dal listino e il funding
stimato come nello sviluppo, scrivendo accanto le quote (`candele_a_1_ora`: `coppie`, `quota_peso_senza_candele`; giorni stimati per moneta);
(c) togliere la fermata alla prima settimana «non pronta».

**Alto 1 — il criterio per passare non guarda la discesa** (regola 3 della sezione; `duecentoventitreesima_chiuso.py:176-178`). La regola di
base di `VAULT.md` (regola 3) ha tre condizioni: netto positivo, Sharpe almeno la metà, discesa non oltre 1,5 volte quella dello sviluppo. Le
regole scritte ne tengono due e tolgono la discesa, che è proprio la sola cosa che N3 migliora nello sviluppo (stesso guadagno di R, meno
discesa e meno stop). **Correzione**, da scrivere prima dell'apertura: discesa a fine settimana non oltre 1,5 × −26,5% = −39,8% (e dire se
conta anche quella sulle chiusure orarie, −31,2% → −46,9%). La soglia dello Sharpe è la metà di 2,2522, cioè 1,126, non 1,12 (`:34`).

**Alto 2 — la prova a secco non prova la parte nuova** (`:148-149`): a secco il numero di settimane è fisso (26), quindi `righe_pronte` non gira
mai. Dopo la correzione del Bloccante, la prova a secco va rifatta sulle 208 settimane dello sviluppo con la stessa logica della fine
del periodo che userà `chiuso`.

**Medi e Bassi**
* Medio: il programma non scrive l'impronta del pannello (data e orario del file, ultimo giorno dei dati). La sessione principale sta
  scaricando dati proprio ora (`scarico_giorni.json` alle 06:17, `buchi_archivio.json` e `tipi_contratto.json` alle 06:19): scriverli in
  `vault_risultati.json` e non eseguire durante uno scarico.
* Medio: nello sviluppo il funding di ICP manca per 396 giorni (11 maggio 2021 - 10 giugno 2022) e il pannello lo mette a 0 (`funding_stimato`
  vero). Buchi così possono esserci anche nel 2025-2026: vanno contati e scritti accanto, non usati per fermare il periodo.
* Basso: `vault_secco.json` e la riga `vault_secco` del registro hanno il nome dei file del periodo chiuso ma contengono dati dello sviluppo.
  Un altro nome (per esempio `secco_chiuso.json`) rende chiara la regola 5 di `VAULT.md`.
* Il controllo dello stop al minuto (regola 4) lo faccio io dopo l'apertura, con il prezzo mark da 1 minuto delle settimane del 2025-2026.

**Cosa è giusto (verificato leggendo e con la prova a secco):** in modo `chiuso` la prima lettura è `vault.pannello_aperto(223)` (`:132`),
che oggi rifiuta (nessuna apertura scritta). `costruisci` (`:37-54`) fa le stesse operazioni di `prepara()` (`duecentoquattordicesima.py:40-55`).
La partenza da capo funziona: `taglia` (`:75-79`) fa ripartire il conto della settimana e le spese da zero, quindi la prima settimana paga
l'apertura dal vuoto; nella prova a secco la prima settimana differisce di +0,79 punti (N3) e +0,61 (R), le altre 25 sono uguali a 1e-16.
Le funzioni della 223, della 174 e della 86 sono chiamate senza cambiamenti; si scrivono solo file `vault_*`; le serie della 223 lette
dall'esame non vengono toccate; c'è anche la variante tutta a mercato.

## Seconda revisione del programma del periodo chiuso (15 dicembre 2026, 06:50): APPROVA

Oggetto: regole «Correzioni prima dell'apertura» (`DUECENTOVENTITREESIMA.md`, commit `844f7ad`, 06:42:15) e programma corretto
(`duecentoventitreesima_chiuso.py`, commit `7bf3cc6`, 06:46:09). Non l'ho eseguito sul periodo chiuso, e la 223 non è in `aperture.json`.

**Nessun Bloccante, nessun Alto.** I tre punti della prima revisione sono corretti:
* **Fine decisa solo dalle date** (`FINE_CHIUSO` = domenica 29 novembre 2026, `FINE_SECCO` = 29 dicembre 2024; settimane con lunedì + 6 entro
  la fine, consecutive, controllate): sul periodo chiuso sono 99 settimane, dal 6 gennaio al 23 novembre 2026, contate solo dalle date.
  `righe_pronte` è tolta. Buchi, monete tolte dal listino, rilanci e funding stimato passano dalle stesse funzioni dello sviluppo; le quote si
  scrivono accanto (`quote_toccate` e `candele_a_1_ora`). Sullo sviluppo il funding stimato tocca 21 settimane (0,28% del peso) e le
  candele giornaliere mancanti 6 (0,40%).
* **Regola 3 con la discesa**: netto positivo, Sharpe almeno 1,126, discesa a fine settimana non oltre −39,8%, tutte e tre per passare
  (`:198-203`).
* **Prova a secco sulle 208 settimane**: l'ho rifatta col codice di `7bf3cc6` (parte `secco_chiuso` di
  `audits/repro/prova223_2026-12-15.py`, uscite nella cartella temporanea, registro spento). Ha dato esito 0 ed è identica al file
  committato: prima settimana +0,79 punti (N3) e +0,61 (R) per la partenza dal vuoto, dalla seconda alla 208ª differenza massima 1e-16, stop
  compresi; a mercato N3 +2.642% e R +2.303%, come nella revisione. L'impronta del pannello di sviluppo, 43704f62480f0686, è uguale a quella
  del commit: lo scarico dei dati in corso non ha toccato lo sviluppo.

**Bassi (non fermano l'apertura):**
* l'`assert n >= 4` (`:166`) sul periodo chiuso può essere `n == 99`, che si sa dalle sole date;
* la discesa −0,398 è arrotondata (1,5 × −0,26526 = −0,3979): differenza trascurabile;
* `vault_secco.json` ha ancora il nome dei file del periodo chiuso ma contiene dati dello sviluppo.

**Dopo l'esecuzione, da guardare nella revisione del risultato:**
* le ore mancanti nella settimana del 26 ottobre 2026: il 28 ottobre manca nell'archivio pubblico, voce 1 del catalogo, e lì lo stop
  orario non vede il percorso;
* la quota di peso senza candele orarie (voce 57);
* lo stop controllato al minuto col prezzo mark (regola 4).
L'apertura (`vault.segna_apertura(223, ...)`) la scrive la sessione principale; il programma va eseguito una volta sola, così com'è nel
commit `7bf3cc6`.
