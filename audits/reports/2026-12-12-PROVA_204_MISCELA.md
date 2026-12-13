# Audit della prova 204, variante A: F5 più la tendenza solo in acquisto, 80% e 20%, ribilanciata il lunedì (12 dicembre 2026)

Auditor: backtest-auditor. Repository locale a `16c3ec7` all'inizio; durante l'audit la sessione principale ha committato le prove 205,
206 e 207 fino a `e01ffe8`: dei file usati è cambiato solo `research/programma6/asticella.py` (12 righe: le serie di 205-207 nel mazzo
dell'esame); codice e risultati di 204, 184 e 186 identici a `16c3ec7` (`git diff 16c3ec7 HEAD --stat`). Solo periodo di sviluppo: ogni
dato letto con `research/src/vault.py` (`pannello_sviluppo`, `ore_sviluppo`), nessuna riga dopo il 31 dicembre 2024 letta o stampata; il
periodo chiuso non è stato aperto. Script e numeri: `audits/repro/prova204_2026-12-12.py` (parti `serie esame composto costi sensi
misure rifai184 dati minimi garanzia rifai186 taglio186 banale pari`), esiti in `audits/repro/prova204_2026-12-12_esito_<parte>.json`,
cache nella cartella temporanea della sessione. Nessun file fuori da `audits/` modificato, nessun commit, nessun `main` delle prove
eseguito (scrivono in `research/`).

Indipendenza: il brief conteneva oggetto, file, vincoli e cosa controllare, senza giudizi sul risultato. Il messaggio del commit dei
risultati («A (80/20) promettente (Sharpe 2,24 contro 2,10 …)») e il registro dicono l'esito: non evitabile. Gli audit precedenti di F5
li ho letti solo dopo il verdetto.

## Riepilogo e verdetto

**PASS tecnico dei numeri.** Nessun problema Bloccante: niente sguardo nel futuro (prova del taglio: 12 giorni della tendenza e 10 lunedì
di F5, differenza 0), le settimane sono quelle dichiarate (208, dal 4 gennaio 2021 al lunedì 23 dicembre 2024), le due serie
d'ingresso si rifanno dal loro codice al 1e-16, la miscela e tutte le misure pubblicate si rifanno al 1e-17, costi e funding veri sono
dentro le due serie, il ribilanciamento fra le due parti costa circa lo 0,06% l'anno, la leva lorda della miscela è 1,65 in media (1,80
al massimo) e la perdita prudente della settimana peggiore (−71%) resta lontana dalla liquidazione.

PASS vuol dire «i numeri sono credibili», non «da promuovere». Quattro problemi Alti cambiano la lettura:
1. **Il risultato non è della tendenza**: 80% F5 + 20% Bitcoin sempre comprato passa la stessa condizione e fa meglio (Sharpe 2,27 contro
   2,24, guadagno l'anno +72,5% contro +67,1%). Il guadagno della tendenza sopra F5 e sopra le stesse 20 monete sempre comprate è +6%
   l'anno con t 0,69; sopra F5 sola t 1,64; nel ricampionamento a blocchi lo Sharpe sale meno di 0,10 nel 42% dei casi, scende nel 18%.
2. **L'esame in vigore la boccia**: probabilità che non sia fortuna 0,65 (oggi 0,651; serve 0,80), con t robusto 3,44 e ogni anno
   positivo. La condizione della prova non contiene l'esame; `research/VAULT.md` (regola 4) apre il periodo chiuso solo a chi passa
   l'esame **e** la revisione.
3. **Esito al filo del peso**: «promettente» solo con il peso di F5 fra circa 0,78 e 0,88; con −10% (0,72) il guadagno scende al 75% di
   F5 (serve 80%), con ±20% (0,64 e 0,96) non passa. Lo Sharpe invece cambia poco (2,13-2,25): nessun picco isolato.
4. **Non eseguibile sul conto vero da 1.000 USDT**: la parte di tendenza (200 USDT, esposizione media 26%) ha il 67% degli ordini e il 79%
   delle posizioni sotto i minimi veri di Binance; a 3.000 USDT ancora il 27% e il 37%. Il capitale non è nelle regole.

## Oggetto

* Strategia: miscela settimanale di F5 (riferimento della prova 186, colonna `netto`, esposizione 200%, ordini limite) e della tendenza
  solo in acquisto (prova 184 variante A, colonna `netto`, ordini a mercato), pesi 80/20 ribilanciati ogni lunedì; variante B 65/35 solo
  come confronto.
* Regole: `research/programma7/DUECENTOQUATTRESIMA.md`, commit `569576f` (12 dicembre 19:33:17); codice
  `research/programma7/duecentoquattresima.py` e risultati `RISULTATI_DUECENTOQUATTRESIMA.md`, `risultati_duecentoquattresima/`, commit
  `16c3ec7` (19:37:22); ordine confermato sul remoto (`gh api .../commits?path=`). Registro delle varianti
  `research/trials/duecentoquattresima.csv` (ora 19:36:00, commit dichiarato `fb648f0`: il codice non era ancora committato).
* Ingressi: 184 (regole `f78610e`, risultati `98adcd2`, 11 dicembre 04:54 e 04:58), 186 (regole nello stesso `f78610e`, codice
  `ba9e970`, chiusura `3194e21`).
* Periodo: 208 settimane dal lunedì 4 gennaio 2021 al lunedì 23 dicembre 2024 (ultimo giorno 29 dicembre 2024). Scala: settimana dal
  lunedì 00:00 al lunedì dopo 00:00; dentro la tendenza, giorni dall'apertura all'apertura dopo.
* Seme 204 (non usato: nessun calcolo casuale).

## Checklist A–F

### A. Dati
* **A1 buchi, doppioni, ordine, orari** — PROBLEMA (Basso, già noto). Indici delle serie: tutti lunedì (`indice % 7 == 4`), nessun doppione,
  nessuna settimana mancante, ordinati (parte `serie`). Pannello di sviluppo dal 1° gennaio 2020 al 31 dicembre 2024, 1.827 giorni, in
  giorni UTC dall'epoca. Buchi: fra le 119 monete tenute dalla tendenza 76 buchi, tutti i giorni dell'archivio già noti (26-28 febbraio e
  1-2 aprile 2022, voce 1 del catalogo): il movimento nel buco si perde per F5 e per la tendenza; una sola uscita forzata dalla candela
  mancante (LUNA, 25 febbraio 2022, peso 0,9%). Nessun giorno tenuto con volume zero né prezzo fermo; nessuna moneta tolta dal listino
  tenuta all'ultimo giorno (LUNA, HNT, SRM, TOMO, MATIC, RNDR finiscono prima del 2025, mai tenute l'ultimo giorno). Comando:
  `python3 -I audits/repro/prova204_2026-12-12.py dati`.
* **A2 funding** — OK con nota. Tendenza: 16.868 giorni-moneta tenuti, funding vero in tutti (0 stimati, 0 mancanti), 300 giorni a zero
  (giorni senza regolamento nel dato, 1,8%: a favore del comprato, effetto trascurabile). F5: 212 giorni-moneta su 71.652 con funding
  stimato dalla media dei 90 giorni (0,3%, anche nel segnale; voce 3). Confronto col funding giornaliero vero (`seconda.funding_giorni`) per
  BTC e 3 monete: identico. Il periodo finisce nel 2024: nessun «ultimo mese stimato». Comando: parte `dati` e controllo
  `funding_stimato` (riportato in questo rapporto).
* **A3 periodi dichiarati** — OK. Regole riga 19: «le settimane comuni alle due serie, fino a quelle finite entro il 31 dicembre 2024»;
  codice `duecentoquattresima.py:38-42` taglia a `GIORNO_FINE − 6`, controlla le stesse settimane (`assert`) e il periodo chiuso
  (`controlla_serie`). 208 settimane, ultima finita il 29 dicembre 2024. Nota: il «+62,2%» della 184 citato nel perché (regole riga 14)
  comprende 1-3 gennaio 2021 (+12,0%), fuori dalle settimane della 184 e della miscela; non entra nei numeri della 204.

### B. Sguardo nel futuro e tempi
* **B1 segnale alla chiusura, esecuzione dopo** — OK. Tendenza: pesi decisi alla chiusura del giorno t, usati per il giorno t+1
  (`centottantaquattresima.py:127` `obj = W[h - 1]`), rendimento dall'apertura all'apertura dopo (`seconda.py:446-453`). F5: pesi del
  lunedì dai dati fino alla domenica più l'apertura del lunedì (`terza.py:99-117`), rendimento della settimana dall'apertura del lunedì
  all'apertura del lunedì dopo (`terza.py:137-139`). Entrata all'istante della decisione (00:00) in tutte e due: voce 14, Medio, già nota.
* **B2 indicatori senza futuro** — OK. Canali con `rolling(per).max().shift(1)` (`centottantaquattresima.py:65-66`), volatilità e volume
  dei 30 giorni fino a t. Prova del taglio: 12 giorni a caso della tendenza col pannello fermo a t (più la sola apertura di t+1):
  differenza massima dei pesi 0 (parte `rifai184`); 10 lunedì a caso di F5 col pannello fermo alla domenica più l'apertura del lunedì e
  7 giorni vuoti: differenza 0 (parte `taglio186`). Unica informazione «di domani»: il peso va a zero se manca la candela del giorno
  dopo (`centottantaquattresima.py:110-112`): una sola volta, 0,9% (A1).
* **B3 più scale di tempo** — OK. Le due serie coprono lo stesso intervallo (lunedì 00:00 → lunedì dopo 00:00); il movimento di Bitcoin
  della tabella va dalla chiusura della domenica prima alla chiusura della domenica dopo (`duecentoquattresima.py:55`), stesso intervallo.
  Attenzione: la settimana della tendenza è la **somma** dei giorni, non il composto (`centottantaquattresima.py:149`): sulle 208
  settimane +38,3% contro +45,3%; con il composto la miscela A sale (Sharpe 2,252 contro 2,242): l'approssimazione è prudente (parte
  `composto`).
* **B4 stop e obiettivo nella stessa candela** — non applicabile (nessuno stop nella miscela né negli ingressi alla 186 con m = 1).
* **B5 candele chiuse** — OK (candele giornaliere chiuse). Il bot non ha codice per la tendenza: segnalazione a live-path-reviewer.

### C. Esecuzione e costi
* **C1 commissioni** — PROBLEMA (Medio, voce 26). F5 `netto` = ordini limite eseguiti al tocco (12.960 ordini, 12.637 a limite, 125 senza
  candele orarie e quindi a mercato; parte `rifai186`), 0,02% + scarto; la tendenza a mercato (0,05% + scarto, `m5.TAKER`). Tutto a
  mercato: F5 2,029, A 2,172, differenza +0,14, la condizione resta vera (parte `costi`). Valori dal codice, decisi dal proprietario il 7
  novembre; non riverificati su Binance.
* **C2 scarto di prezzo e ordini limite** — OK con la nota di C1 (scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre, `motore5.scarto`).
* **C3 ribilanciamento fra le due parti** (regole riga 33: «non costa») — OK. Ogni lunedì si sposta in media lo 0,68% del capitale (massimo
  7,1%); al costo a mercato sulle due esposizioni lorde: 0,06% l'anno, Sharpe 2,242 → 2,240 (parte `costi`). Sul conto unico le posizioni
  delle due parti sulla stessa moneta si compensano (5,7 monete in comune in media il lunedì): le spese delle due serie separate sono un
  tetto, non un difetto.
* **C4 funding** — OK. Tendenza `netto = lordo − spese − funding`, funding = peso × tasso del giorno: il comprato paga il tasso positivo
  (`centottantaquattresima.py:133-135`); F5 dentro `terza.conto` (`terza.py:304-307`), stesso segno. Funding della tendenza: −6,4 punti
  l'anno sul suo capitale.
* **C5 leva, margine, liquidazione** — OK. Esposizione lorda: F5 2,0 al lunedì, tendenza 0,26 in media (0,96 al massimo); miscela 1,65 in
  media, 1,80 al massimo, 1,76 dopo la compensazione (parte `garanzia`). Settimana peggiore reale −9,6% (26 febbraio 2024, F5 −14,7%).
  Limite prudente (ogni moneta comprata al minimo e ogni venduta al massimo della settimana, tutte insieme): −71,3% (8 febbraio 2021), 2
  settimane sotto −50%: lontano dalla liquidazione del margine unico (circa −97% con 1,8 di lorda). Una moneta F5 al massimo al 43,7%
  (35% nella miscela). Al 300% di F5 (il bot di oggi) la miscela non è misurata.
* **C6 passi, minimi, capitale** — PROBLEMA (Alto). Le regole non dichiarano il capitale. Con i filtri veri
  (`bot/portafoglio/filtri_conto_vero.json`) e la parte di tendenza al 20%: a 1.000 USDT 1.625 ordini su 2.409 sotto il minimo (67%, 62%
  del valore scambiato) e 13.407 posizioni-giorno su 16.868 sotto il valore minimo (79%); a 3.000 USDT 27% e 37% (parte `minimi`; 21 monete
  tolte dal listino senza filtro nel file, prese a 5 USDT).
* **C7 dimensionamento e limiti fissi** — NON VERIFICABILE in parte. Capitale che si compone, pesi fissi ogni lunedì (dichiarato). La
  perdita giornaliera del 5% (`bot/risk/hard_limits.py:21`) non è misurabile con le settimane di F5 (non ci sono i giorni); la leva sta
  sotto il tetto di 2 in alta volatilità (1,80 al massimo).

### D. Misure
* **D1 annualizzazione** — OK: 52 settimane (`duecentoquattresima.py:30`, `te.numeri_settimana`).
* **D2 riporti** — OK con lacune (Basso). Pubblicati: settimane, composto, discesa, Sharpe, anni. Mancavano e li ho misurati: durata della
  discesa più grande A 36 settimane, F5 37, tendenza 190 (dal 2021 la tendenza non torna più al massimo); Sortino A 4,72, F5 3,90;
  esposizione (sopra); spese l'anno F5 3,1 punti a limite e 5,0 a mercato, tendenza 0,7 punti sul suo capitale.
* **D3 concentrazione** — OK. A: le 5 settimane migliori fanno il 28,7% del guadagno (in logaritmi), i 3 mesi migliori il 36,4% (novembre
  2024, marzo e aprile 2021); senza le 5 migliori +332%. La tendenza da sola: senza le sue 5 settimane migliori −35% (parte `misure`).
* **D4 anni e clima** — OK con nota. Composto per anno A +180/+23/+33/+71%, F5 +217/+37/+33/+88% (tutti positivi); Sharpe per anno: la
  miscela è sotto F5 nel 2022 (1,46 contro 1,69, tendenza −21%), sopra negli altri; dal 2022 Sharpe 1,82 contro 1,74 (+0,08, sotto lo 0,10
  della condizione). Clima (definizione dell'audit: Bitcoin nelle 13 settimane prima, rialzo oltre +15%, ribasso sotto −15%): rialzo 93
  settimane A 2,94 / F5 2,56; ribasso 48 A 1,70 / F5 1,66; laterale 67 A 1,42 / F5 1,68 (la tendenza perde nel laterale, −22% l'anno).

### E. Eccesso di adattamento e conto delle prove
* **E1 varianti contate** — PROBLEMA (Basso/Medio). Riga 204 del registro e 3 righe in `research/trials/duecentoquattresima.csv`. Ma il
  «Totale nel conto» resta 340 (`python3 -m research.src.registro --riepilogo`), senza le 8 varianti di 204-207. E la stessa domanda
  («qualcosa che guadagni nei rialzi accanto a F5») è stata provata 4 volte in un'ora (204, 205, 206, 207; tre «promettenti»): tutte le
  miscele vanno nella famiglia di F5 (73-75 serie), quindi N non cambia (215) e la scelta fra loro non costa niente all'esame.
* **E2 probabilità che non sia fortuna** — PROBLEMA (Alto). Rifatta: N = 215 famiglie, V simmetrica 173, A 0,651 (pubblicato 0,653: la
  differenza sono le 4 serie di 205-207 entrate dopo), t robusto 3,44, settimane efficaci 123; F5 da sola 0,556; B 0,629. Senza la copia
  di F5 fra le nuove o senza le 204 nel mazzo: identico. Con il mazzo di quando F5 è stata scelta: fino alla 24 A 0,981, fino alla 56 A
  0,805. Con la regola di prima del 27 novembre: A 0,31. Parte `esame`.
* **E3 sensibilità ±10% e ±20%** — PROBLEMA (Alto per la decisione). Peso di F5 0,64 / 0,72 / 0,80 / 0,88 / 0,96: Sharpe 2,19 / 2,25 /
  2,24 / 2,20 / 2,13 (curva liscia, massimo a 0,75); condizione scritta: no / no / sì / sì / no (0,72: guadagno al 75% di F5; 0,96: Sharpe
  +0,04). Parte `sensi`.
* **E4 il perché regge sui dati?** — PROBLEMA (Alto). Versione banale (voce 30 del catalogo): 80% F5 + 20% Bitcoin comprato (con funding e
  spese della 184): Sharpe 2,268, guadagno +72,5% l'anno (89% di F5), discesa −16,2%: passa la condizione, meglio della tendenza; 80% F5 +
  20% le stesse 20 monete sempre comprate: 2,168 (+0,07), non passa. Regressione della tendenza su F5 e sulle 20 monete sempre comprate:
  guadagno proprio +6,1% l'anno, t 0,69. Rapporto di valutazione della tendenza contro F5: 0,82 l'anno, t 1,64 (con ritardi 1,64).
  Ricampionamento a blocchi di 8 settimane (4.000 volte): differenza di Sharpe media +0,13, sotto 0 nel 18%, sotto 0,10 nel 42%.
  Parti `banale`, `sensi`.
* **E5 parametri e operazioni** — OK: un parametro (il peso), fissato prima; 208 settimane.
* **E6 validazione in avanti dentro il periodo** — non prevista dalle regole.
* **E7 regole scritte conoscendo gli ingredienti** — PROBLEMA (Medio). Il perché (regole righe 9-16) cita Sharpe, rendimento e
  correlazione (−0,19) delle due serie: con questi tre numeri lo Sharpe della miscela si calcola quasi a mano, e il peso che lo rende
  massimo è 0,75. «Prima di ogni calcolo» è vero alla lettera (ordine dei commit), ma l'esito era quasi noto quando si sono scelti 80/20 e
  la soglia dell'80% del guadagno.
* **E8 «a pari esposizione di F5»** (regole, sezione «Le serie») — OK: letto in tre modi (pesi senza riscalare, come la prova; miscela alla
  volatilità di F5: guadagno +89,7%, discesa −22,4%; miscela al lordo 200%: +84,7%, −21,4%) la condizione resta vera (parte `pari`).

### F. Riproducibilità e parità
* **F1 riproducibilità** — OK. Miscela dalle serie salvate: differenza 1e-16 con `settimane_A/B`, 5e-18 con ogni misura di
  `risultati.json` (parte `serie`); 184 A rifatta dal codice sul pannello di sviluppo: 1e-16 su 1.461 giorni e 208 settimane
  (`rifai184`); riferimento F5 della 186 rifatto con le candele orarie di sviluppo: 1e-16 su `netto` e `netto_mercato`, composto +982,28%
  identico (`rifai186`); esame 0,651 contro 0,653 (mazzo cresciuto di 4 serie). Il codice della 204 non era committato al calcolo e
  `asticella.py` è cambiato nello stesso commit dei risultati (aggiunge 204 A e B al mazzo): senza le 204 nel mazzo l'esame è identico.
* **F2 parità con paper, demo e bot** — PROBLEMA (Medio oggi, Bloccante prima del paper). Nel bot non c'è codice per la tendenza
  (`bot/portafoglio/`: `conto_vero.py`, `demo_binance.py`, `eventi.py`, `f5.py`) né per due strategie sullo stesso conto; F5 nel bot è al
  300% (`f5.py:301`, `ESPOSIZIONE = 1.5`), la miscela è misurata con F5 al 200%. Nessun controllo di parità possibile.

## Problemi

| # | Severità | Problema | Come riprodurlo | Correzione suggerita alla sessione principale |
|---|---|---|---|---|
| 1 | Alto | La condizione «promettente» la passa anche 80% F5 + 20% Bitcoin comprato (2,27, +72,5%, −16,2%), meglio della tendenza; la tendenza non aggiunge un guadagno misurabile sopra F5 e sopra le 20 monete sempre comprate (t 0,69); il miglioramento di Sharpe sopra F5 ha t 1,64 e nel 42% dei ricampionamenti resta sotto 0,10 | `prova204_2026-12-12.py banale`, `sensi` | Scrivere nella riga 204 che il risultato misura «una parte comprata accanto a F5», non la tendenza; confrontarla con la 205 sulle stesse settimane prima di sceglierne una; non presentarla al proprietario come «la strategia per quando il mercato sale» |
| 2 | Alto | Esame in vigore 0,65 (serve 0,80): per `research/VAULT.md` regola 4 il periodo chiuso si apre solo dopo esame **e** revisione; le regole della 204 (righe 20-21) dicono «se la miscela è promettente e passa la revisione» | `... esame` | Decidere (proprietario) se una miscela con F5 si giudica con N di oggi (0,65), con N della scelta di F5 (0,98) o con la sola condizione della prova; finché non è deciso, il periodo chiuso della 204 resta chiuso |
| 3 | Alto | Esito al filo: «promettente» solo per pesi fra circa 0,78 e 0,88 (A al 82,4% del guadagno di F5, soglia 80%); −10% e ±20% non passano | `... sensi` | Riportare la tabella dei pesi accanto all'esito; nessuna nuova prova con altri pesi sugli stessi dati (sarebbe una scelta col senno di poi) |
| 4 | Alto | Parte di tendenza non eseguibile a 1.000 USDT (67% degli ordini e 79% delle posizioni sotto i minimi; 27% e 37% a 3.000); capitale non dichiarato | `... minimi` | Prima di ogni uso: prova a capitale dichiarato con i filtri veri e la compensazione sul conto unico, con regole scritte prima |
| 5 | Medio | Nessun codice nel bot per la tendenza né per due parti sullo stesso conto; F5 del bot al 300%, la prova al 200% | lettura di `bot/portafoglio/`, `f5.py:301` | Codice e controllo di parità prima del paper; misurare la miscela al 300% con regole scritte prima |
| 6 | Medio | Stessa domanda provata 4 volte in un'ora (204-207), tutte nella famiglia di F5: la scelta fra loro non entra in N; «Totale nel conto» fermo a 340 | `python3 -m research.src.registro --riepilogo` | Aggiornare il totale (+8); scrivere nel registro che 204, 205 e 207 sono una scelta fra tre e che se ne può portare avanti una sola, decisa prima di guardare il periodo chiuso |
| 7 | Medio | Regole scritte conoscendo Sharpe e correlazione degli ingredienti: l'esito era quasi calcolabile | regole righe 9-16 | Per le miscele di serie già note, la condizione e i pesi vanno fissati senza i numeri delle serie, o con la soglia decisa prima per tutte le miscele |
| 8 | Medio | F5 a limite al tocco (97,5% degli ordini; voce 26); entrata all'istante della decisione (voce 14) | `... costi` | Riportare anche il numero tutto a mercato (A 2,17 contro F5 2,03) |
| 9 | Basso | Settimana della 184 = somma dei giorni (+38% contro +45% composto); il «+62,2%» della 184 contiene 3 giorni fuori dalle settimane (+12%) | `... composto` | Correggere il numero citato nel perché; nella 184 dire «composto su giorni dal 1° gennaio» |
| 10 | Basso | Buchi del 2022 (26-28 febbraio, 1-2 aprile) e 212 giorni-moneta di F5 con funding stimato (0,3%) | `... dati` | Già nel backlog dei dati; dirlo accanto ai numeri |
| 11 | Basso | Codice non committato al calcolo; `asticella.py` cambiato nello stesso commit dei risultati | `git show --stat 16c3ec7` | Committare il codice prima di eseguirlo (l'esame non cambia: verificato) |

## Problemi tornati da audit precedenti

* Ordini limite contati al tocco (voce 26; audit del 12 e del 27 novembre, dell'8 dicembre): tornato, qui non cambia l'esito.
* Capitale non dichiarato e minimi veri (voci 15 e 45; audit del 27 novembre): tornato, sulla parte piccola della miscela.
* Entrata all'istante della decisione (voce 14): tornato, non misurato qui.
* Buchi dell'archivio del 2022 (voce 1) e funding stimato (voce 3): tornati, piccoli.
* Esito che cambia nell'intorno (voce 51, prova 168): tornato in forma più forte (qui il peso stesso decide l'esito).
* «Quale N» per una strategia legata a F5 (voce 46): tornato (0,65 / 0,98 / 0,81).
* Versione banale (voce 30, prova 161): lo stesso tipo di controllo qui ribalta il perché.
* Una moneta fino al 43,7% (voce 27): presente in F5 al 200%, 35% nella miscela.

## Segnalazioni per live-path-reviewer

* Se la miscela andasse in produzione: due strategie sullo stesso conto in modalità a una posizione per moneta si compensano (5,7 monete in
  comune il lunedì): il bot deve calcolare la posizione netta voluta e mandare un ordine solo, non due che si annullano.
* La tendenza decide ogni giorno a mezzanotte, F5 il lunedì: due orari di ordini sullo stesso conto; la parte piccola manda ordini sotto i
  minimi (C6) e il bot oggi li salta (voce 44 del catalogo: anche le chiusure).
* La tendenza mette a zero una moneta se manca la candela del giorno dopo: nel bot non si sa; serve una regola per le monete tolte dal
  listino.
* Le decisioni della tendenza vanno prese solo sulla candela giornaliera chiusa.

## Decisioni per Alessio

1. Una miscela con F5 «promettente» per la sua condizione ma sotto l'esame (0,65): si può aprire il suo periodo chiuso? `VAULT.md` dice di
   no; le regole della 204 dicono di sì.
2. Con quale N si giudica una miscela che contiene F5: quello di oggi (0,65), quello della scelta di F5 (0,98 alla 24, 0,81 alla 56)?
3. Tendenza o Bitcoin comprato (prova 205) o le monete forti (207): una sola, scelta prima di guardare il periodo chiuso.
4. Il capitale: a 1.000 USDT il 20% di tendenza non si può eseguire come nella prova.
5. Ancora aperte (audit precedenti): costo degli ordini limite nei numeri d'esame; esposizione di F5 (200% nella ricerca, 300% nel bot).

## Domande aperte

1. Le regole della 204 non dicono se per dirla «promettente» serve anche l'esame in vigore: basta la condizione della prova per andare al
   periodo chiuso, contro la regola 4 di `research/VAULT.md`?
2. Le prove 204, 205 e 207 rispondono alla stessa domanda con la stessa condizione, in un'ora: quale delle tre è «la» prova che può aprire
   il periodo chiuso, e come si conta la scelta fra loro?
3. In produzione la miscela userebbe F5 al 200% (come nella serie) o al 300% (come nel bot dal 7 dicembre)? Al 300% non è misurata.
4. Il «Totale nel conto» del registro (340) va aggiornato con le 8 varianti di 204-207?

## Elenco degli esiti (comandi)

Tutti da `/home/user/agentic_trading_system`, `python3 -I audits/repro/prova204_2026-12-12.py <parte>`: `serie`, `esame`, `composto`,
`costi`, `sensi`, `misure`, `rifai184`, `dati`, `minimi`, `garanzia` (dopo `rifai184` e `rifai186`, che fanno la cache dei pesi),
`rifai186`, `taglio186`, `banale`, `pari`. Altri: `git log --format='%h %ci %s' -- <regole> <risultati>`, `gh api
"repos/alessiobaljak/agentic_trading_system/commits?path=<file>&sha=claude/brave-albattani-1b12fv"`, `python3 -m research.src.registro
--riepilogo`, `git diff 16c3ec7 HEAD --stat -- <file usati>`.
