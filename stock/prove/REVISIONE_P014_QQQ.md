# Revisione del programma della prova 14 sul QQQ (11 dicembre 2026)

Revisore: backtest-auditor, su richiesta della sessione delle azioni (regola dell'11 dicembre 2026, `stock/METODO.md` sezione 1, punto 3).
Rapporto non committato (richiesta della sessione). La memoria dell'auditor in `audits/` non è stata aggiornata: la richiesta permetteva
di scrivere solo questo file.

## Riepilogo e verdetto

**FAIL, per l'uso dei periodi; i conti del programma sono puliti.**

* **Il programma** (`stock/prove/p014.py`, simulatore, calendario della banca centrale) **non ha errori di conto né dati del futuro**:
  date della banca centrale note prima, ingresso alle 14:00 del giorno prima e uscita alle 13:59 del giorno del comunicato sulle barre
  giuste, interesse sul prestito prudente, dividendi presenti, numeri del riconto e del periodo chiuso **riprodotti** (0,87 contro 0,73,
  z 1,08, probabilità 0,86; chiuso 0,885 contro 0,809 su 437 giorni). Come programma sarebbe un PASS tecnico.
* **Il «passa» che porterebbe la prova al demo viola le regole scritte prima (Bloccante).** Le regole della prova 14
  (`P014_leva_banca_centrale.md`, commit `026bc9d`, prima del programma `3ff0906` e dei risultati `fbd08f7`) dicono che il 2016-2024 è
  «solo da leggere» perché la regola nasce dopo aver visto la prova 7 su quegli anni, e che **decide solo il periodo chiuso** con tre
  condizioni. Sul QQQ la prova le ha già fallite il 24 ottobre (Sharpe 1,07 contro 1,09 del QQQ tenuto; costi doppi +43,19% contro
  +45,93%). Il riconto la promuove usando il 2016-2024 come «dati dell'idea» e, sul periodo chiuso già visto, un confronto diverso (solo
  contro lo SPY). Anche il nuovo `stock/VAULT.md` (punti 2 e 4) dice che vale ciò che le regole della prova hanno scritto per il periodo
  chiuso e che una prova che non lo passa è bocciata e si giudica solo in avanti.
* Sul periodo chiuso la regola della banca centrale **ha tolto valore** al QQQ tenuto fermo (oltre i contanti 0,885 contro 0,909, z
  −0,70; somma delle differenze nei giorni con la leva −0,14 punti): il vantaggio sullo SPY è del QQQ, non della regola (lo scrive già
  `RICONTO_SPY.md`).

## Oggetto

* Strategia: sempre investiti al 98% del conto sul QQQ, al 148% dalle 14:00 del giorno di borsa prima del comunicato della banca centrale
  alle 13:59 del giorno del comunicato (leva massima 1,5).
* Regole: `stock/prove/P014_leva_banca_centrale.md`, commit `026bc9d` del 24 ottobre 2026 15:27:56 UTC.
* Programma: `stock/prove/p014.py`, commit `3ff0906` delle 15:29:00; risultati e serie (`P014_risultati.md`,
  `serie/P014_QQQ.csv`, `serie/P014_QQQ_chiuso.csv`) commit `fbd08f7` delle 15:36:30 (storia letta dal remoto con `gh api`: la copia
  locale è troncata).
* Riconto: `stock/prove/riconto_spy.py` e `RICONTO_SPY.md` (commit `4d60409`, 11 dicembre 04:36); numeri del periodo chiuso presi dalla
  misura 76 (`stock/prove/m076.py`, `M076_risultati.md`, 3 dicembre).
* Periodi: sviluppo 4 gennaio 2016 → 31 dicembre 2024 (2.264 giorni); chiuso 2 gennaio 2025 → 30 settembre 2026 (437 giorni, 14 comunicati).
* Scala: barre al minuto di seduta (Alpaca), rendimenti giornalieri per l'esame.

## Checklist A–F

Comandi eseguiti (script in `/tmp/claude-0/s/280895995384/scratchpad/p014/`, dati scaricati da Yahoo e FRED fuori dal repository):
`scarica.py` (SPY e QQQ rettificati da Yahoo 2015-11 → 2026-10, DTB3 di FRED fino al 9 dicembre 2026), `analisi.py`, `analisi2.py`,
`dividendi.py`, `div2.py`, `eventi.py`; `python3 -m pytest -q stock/tests/test_strategie.py stock/tests/test_confronti.py
stock/tests/test_simulatore.py` → 51 passati.

### A. Dati
* **Buchi, doppioni, ordine, orari.** NON VERIFICABILE direttamente (le barre di Alpaca non sono nel contenitore). Il motore si ferma su
  barre fuori ordine o doppie (`stock/simulatore/motore.py:115-116`); le barre sono convertite a New York (`calendario.py:44`,
  `ultima_mezzora.py:22`) e tenute dentro la seduta del calendario di Alpaca (`ultima_mezzora.py:20-30`). Controllo indiretto sulle
  serie salvate: fuori dai giorni con la leva il rendimento della prova è 0,98 volte quello del QQQ rettificato di Yahoo (rapporto
  mediano 0,9795 nel 2016-2024 e 0,9756 nel chiuso; scarto medio 2,6 e 1,7 punti base): coerente con il programma.
* **Eventi saltati.** NON VERIFICABILE con le barre; nelle serie, 69 eventi su 71 nel 2016-2024 mostrano la traccia della leva; il 20
  settembre 2023 e il 20 marzo 2024 hanno meno di 4 punti base di differenza sui due giorni (finestra piatta o evento saltato per una barra
  mancante; `calendario.py:57-60`). Sul chiuso 14 su 14 (anche `P014_risultati.md`).
* **Dividendi.** OK. Sui 43 giorni di stacco del QQQ e dello SPY trovati da Yahoo, la serie della prova segue il rendimento rettificato.
  Due casi sospetti (QQQ 22 marzo 2021 e 24 marzo 2025) si spiegano con il venerdì prima delle quattro scadenze: la chiusura dell'ultima
  barra al minuto non è la chiusura ufficiale; sommando venerdì e lunedì il dividendo c'è (2021: 219,8 contro 218,3 punti base
  rettificati; 2025: 242,0 contro 247,4 rettificati e 232,4 grezzi). Il difetto dei dividendi di fine periodo corretto il 27 novembre
  (`2897014`) non tocca questi due titoli in modo visibile.
* **Periodi dichiarati.** **PROBLEMA (Bloccante, P1)**: vedi sotto. Il programma usa esattamente i periodi delle regole
  (`p014.py:38`, `p014.py:54`, filtro `p014.py:64` con `PRIMO`/`ULTIMO` di `p002_chiuso`), ma il giudizio del riconto usa il 2016-2024,
  che le regole dichiarano non decisivo.

### B. Dati del futuro e tempi
* **Date della banca centrale.** OK. `stock/dati/fomc.py:10-27`: solo riunioni programmate, pubblicate dalla banca centrale con più di un
  anno di anticipo; controllate a mano tutte le 85 date (2016-2026) contro il calendario noto, incluse le riunioni del giovedì dopo le
  elezioni (8 novembre 2018, 5 novembre 2020, 7 novembre 2024). Esclusa la riunione del 17-18 marzo 2020: annullata il 15 marzo, cioè
  prima della barra delle 13:59 del 17 marzo. Le straordinarie (3 e 15 marzo 2020) non sono prevedibili e sono fuori. Nessun calendario
  costruito dopo.
* **Ingresso e uscita.** OK. Decisione alla chiusura della barra delle 13:59 del giorno prima, esecuzione all'apertura della barra delle
  14:00 (`calendario.py:56-62`; il motore esegue alla barra dopo, `motore.py:151-188`). Uscita decisa alla barra delle 13:58 del giorno del
  comunicato, eseguita all'apertura della 13:59, cioè prima delle 14:00. Test `test_strategie.py:205`.
* **Piccola scelta col futuro.** Basso (P5): l'evento si salta se manca una delle quattro barre, anche quelle del giorno dopo
  (`calendario.py:57-60`): si sa all'ingresso se ci sarà la barra d'uscita. Su SPY e QQQ le barre mancano quasi mai; effetto trascurabile.
* **Stop e obiettivo nella stessa barra.** Non applicabile (solo ordini a mercato).
* **Primo giorno del chiuso.** Basso (P6): il 2 gennaio 2025 la prova compra alla seconda barra, quindi il suo rendimento è
  apertura→chiusura (−0,77%) contro chiusura→chiusura dello SPY (−0,25%): un giorno su 437, a sfavore della prova.

### C. Esecuzione e costi
* **Commissioni.** OK con riserva: Interactive Brokers «fisso» 0,005 dollari ad azione, minimo 1, massimo 1% (`p001.py:26`), segnato «da
  verificare sul listino». Su 100.000 dollari incidono poco.
* **Scarto e slittamento.** OK: mezzo scarto misurato (QQQ 0,28 punti base, `p001.py:25`) più 0,5 punti base, raddoppiati nella variante
  «costi doppi». Medio (P4): lo scarto è la media misurata, mentre l'uscita avviene un minuto prima del comunicato, quando lo scarto si
  allarga; con i costi doppi il periodo chiuso perde solo 0,4 punti (43,6% → 43,2%), quindi l'effetto sul giudizio è piccolo.
* **Interesse sul prestito.** OK, prudente: 6% l'anno su contanti sotto zero, addebitato a ogni ultima barra del giorno diviso 252
  (`motore.py:182-185`), cioè 0,0238% a notte; il costo vero più alto del periodo (DTB3 5,36% + 1,5 punti, diviso 360 giorni) è 0,0191% a
  notte. Il tasso fisso del 6% è sotto il costo vero di Interactive Brokers in 445 giorni del 2023-2024, ma la divisione per 252 a notte lo
  compensa. Raddoppiato nei costi doppi (`costi.py:44`).
* **Contanti al tasso dei buoni del Tesoro.** Basso (P7): nel simulatore il 2% in contanti rende zero (prova di prima della 54); nel
  confronto oltre i contanti si toglie il tasso su tutto il conto: penalizza la prova di circa 2% × tasso, cioè meno di 0,1 punti l'anno.
* **Leva e liquidazione.** OK: 148% per una notte, limite 1,5 nel motore (`motore.py:167`), margine iniziale di 2 a 1 per le azioni
  americane; la liquidazione servirebbe un crollo di oltre il 50% in una notte. Gli ordini rifiutati dal limite non sono riportati nei
  risultati del 2016-2024 (NON VERIFICABILE); nel chiuso 14 finestre eseguite su 14.
* **Quantità intere.** OK (`calendario.py:144-148`, `math.floor`; il motore rifiuta frazioni, `motore.py:190-191`).

### D. Misure
* **Annualizzazione.** OK: 252 giorni di borsa (`p001.py:69-70`, `confronti.py:23`), giusto per le azioni.
* **Rendimento, trimestri, concentrazione.** Riportati rendimento totale, Sharpe, trimestri (riconto: 21 su 31, 68%, riprodotto).
  Mancano discesa più grande, quota dei giorni migliori, separazione per anno: Basso (non cambiano il giudizio del programma).
* **Allineamento dei giorni con lo SPY.** OK: intersezione dei giorni (`riconto_spy.py:51-54`; `m076.py`, funzione `riga`); 2.264 giorni
  nello sviluppo e 437 nel chiuso, uguali alla serie. Lo SPY è quello rettificato di Yahoo e non quello di Alpaca delle regole (dichiarato
  in `riconto_spy.py:10-11`); differenza piccola (Sharpe grezzo dello SPY 0,844 da Yahoo contro 0,87 del file dei risultati, che parte da
  un giorno diverso).
* **Lo z di Jobson e Korkie con Memmel.** OK: `confronti.py:57-72`, V = [2 − 2ρ + ½(SRa² + SRb² − 2·SRa·SRb·ρ²)]/n con gli Sharpe al giorno,
  come Memmel (2003). Riprodotto: z 1,078, ρ 0,925, probabilità 0,859. Controllo con un bootstrap a blocchi di 10 giorni (4.000 ripetizioni):
  z 1,04, probabilità 0,85; il calcolo non gonfia il risultato. Nota (Basso, P8): Φ(z) è uno meno il valore p a una coda, non la
  probabilità che lo Sharpe vero sia più alto; la lettura è quella della regola del proprietario.

### E. Adattamento e conto delle prove
* **Idea nata sugli stessi dati.** **PROBLEMA (parte di P1)**: le regole stesse dicono che sul 2016-2024 «il risultato è già in gran parte
  noto» (prova 7, t 2,9 sullo SPY). Il punto 1 della regola dell'11 dicembre giudica proprio su quegli anni.
* **Conto delle prove.** Non applicabile per scelta del proprietario (11 dicembre: niente sconto per le prove). Le varianti della stessa
  idea sono 2 (SPY, QQQ); scegliere il QQQ dopo aver visto le due è già una scelta.
* **Sensibilità della leva e della finestra.** NON VERIFICABILE (servono le barre di Alpaca; le regole non la chiedevano).
* **Quanto viene dalla regola e quanto dal QQQ.** Letture: nel 2016-2024 il QQQ tenuto da solo contro lo SPY sugli stessi giorni ha
  probabilità 0,75 (non passerebbe); la prova contro il QQQ tenuto 0,975. Nel chiuso la prova contro il QQQ tenuto ha z −0,70.

### F. Riproducibilità e parità
* **Numeri del 2016-2024 del riconto.** OK, riprodotti con le stesse funzioni (`riconto_crypto.taglia`, `p059.oltre`,
  `riesame_contanti.oltre_i_contanti`, `confronti.differenza_sharpe`, `p054.trimestri`) e lo SPY e il DTB3 scaricati oggi: 0,872 contro
  0,732, z 1,078, probabilità 0,859, trimestri 21/31. Uguali a `RICONTO_SPY.md:24`.
* **Numeri del periodo chiuso citati in `RICONTO_SPY.md:15`.** OK, riproducibili dal codice del repository, ma **non da
  `riconto_spy.py`** (che taglia tutto al 2024): vengono dalla misura 76 (`m076.py`), che ho rifatto con le sue funzioni: 437 giorni,
  0,885 contro 0,809 (z 0,31, probabilità 0,62); i grezzi 1,067 della prova contro 1,086 del QQQ tenuto e 1,041 dello SPY (uguali a
  `P014_risultati.md`). Sullo SPY 0,776 contro 0,809.
* **Stesso codice delle regole sul chiuso.** La serie `P014_QQQ_chiuso.csv` viene da `p014.py` con lo stesso codice del 2016-2024
  (`calcola`, `p014.py:24-30`; cambia solo l'archivio e il calendario dei comunicati, come da regole). Il confronto che la promuove invece
  **non è quello delle regole** (`p014.py:73-75`: Sharpe grezzo più alto dello SPY **e** del QQQ tenuto, costi doppi sopra il tenere,
  4 trimestri su 7), ma quello nuovo (oltre i contanti, solo contro lo SPY, SPY di Yahoo). Parte di P1.
* **Rieseguire `p014.py`.** NON VERIFICABILE: servono le barre al minuto di Alpaca. Il codice importato è cambiato dopo il calcolo solo in
  `motore.py` (`9bbc65e`, 25 ottobre: campo `dopo_ingresso`, non usato qui) e in `alpaca.py` (scarico dei dividendi, 27 novembre): il
  risultato con gli archivi di ottobre non dovrebbe cambiare. `strategia_leva_finestre` non ha un test suo (Basso, P9).
* **Parità con il demo.** Fuori dal perimetro: la prova 14 non ha ancora un codice del demo; vedi le segnalazioni.

## Problemi

**P1 — Bloccante. Il giudizio che promuove la prova 14 sul QQQ usa periodi e criteri diversi da quelli scritti prima.**
* Le regole (`P014_leva_banca_centrale.md`, sezione «Perché»): «La regola nasce dopo aver visto la prova 7: sul 2016-2024 il risultato è
  già in gran parte noto. Per questo l'esito lo decide solo il periodo chiuso [...] Il 2016-2024 si calcola solo da leggere».
* L'esame scritto prima, sul periodo chiuso, è fallito sul QQQ il 24 ottobre (`P014_risultati.md`: condizione 1 «1.07 → no», condizione 2
  «+43.19% contro +45.93% → no»); il registro la segna «bocciata nel periodo chiuso» (`stock/REGISTRO.md:24`).
* Il riconto (`RICONTO_SPY.md:15` e `:24`) la fa passare con il 2016-2024 come prova (punto 1) e con un confronto nuovo sul periodo chiuso
  già aperto e già letto (0,89 contro 0,81 era scritto in `M076_risultati.md:45` dal 3 dicembre, prima della regola dell'11 dicembre).
  Per questa prova il periodo chiuso non porta più nessuna informazione nuova.
* `stock/VAULT.md` (scritto oggi, non ancora committato), punto 2: «Le regole di ogni prova scrivono prima del calcolo cosa deve succedere
  nel periodo chiuso. Se non lo scrivono vale la regola delle azioni dell'11 dicembre»; punto 4: «Non passa → bocciata [...] per quell'idea
  il periodo chiuso già visto non vale più: si giudica solo in avanti». La prova 14 lo aveva scritto, e non è passata.
* Riprodurre: `P014_risultati.md` (tabella del chiuso), `RICONTO_SPY.md:15`, `M076_risultati.md:45`; lo script
  `/tmp/claude-0/s/280895995384/scratchpad/p014/analisi2.py` dà la prova contro il QQQ tenuto nel chiuso (0,885 contro 0,909, z −0,70).
* Correzione suggerita alla sessione principale: non proporre la prova 14 sul QQQ per il demo come «passata»; se il proprietario la vuole
  lo stesso, presentarla come sua scelta su un'idea bocciata dalle regole scritte prima, da giudicare solo in avanti (misura a tavolino dal
  1° ottobre 2026, i giorni mai visti). Non ritoccarla e non riprovarla sugli stessi dati.

**P2 — Alto. Il vantaggio sullo SPY viene dal QQQ, non dalla regola della banca centrale.**
Nel periodo chiuso la regola ha fatto peggio del QQQ tenuto fermo (oltre i contanti 0,885 contro 0,909; grezzi 1,07 contro 1,09; nei 28
giorni con la leva −0,14 punti in tutto contro il QQQ). Nel 2016-2024 il QQQ tenuto da solo arriva a probabilità 0,75 contro lo SPY, la
prova a 0,86: la parte della regola è quella misurata sugli anni su cui l'idea è nata. Un «sì» al demo, oggi, è di fatto un «sì» a tenere il
QQQ con il 50% in più per 8 notti l'anno, con un'unica prova pulita (il chiuso) che dice che la parte in più non ha reso. Correzione: dirlo
così al proprietario (lo scrive già `RICONTO_SPY.md:15`); se si vuole il QQQ, la domanda giusta è un'altra.

**P3 — Medio. Il confronto sul chiuso non è prodotto dal programma del riconto.** `riconto_spy.py` non calcola il periodo chiuso; il numero
viene dalla misura 76 ed è stato copiato a mano nel paragrafo. Riproducibile, ma senza un comando che lo rigeneri. Correzione: un comando che
lo calcoli e lo scriva, oppure la citazione esplicita di `m076.py`.

**P4 — Medio. Scarto all'uscita un minuto prima del comunicato** modellato con lo scarto medio (vedi C). Effetto piccolo con i costi doppi.

**P5 — Basso.** L'evento si salta se manca una barra futura (`calendario.py:57-60`). Due eventi del 2016-2024 senza traccia della leva
(20 settembre 2023, 20 marzo 2024): da controllare con le barre.

**P6 — Basso.** Primo giorno di ogni periodo apertura→chiusura contro chiusura→chiusura dello SPY.

**P7 — Basso.** Il 2% in contanti rende zero nel simulatore.

**P8 — Basso.** Φ(z) chiamato «probabilità»: è uno meno il valore p a una coda.

**P9 — Basso.** `strategia_leva_finestre` senza un test; ordini rifiutati dal limite di leva non riportati.

## Problemi tornati da audit precedenti

Nessun audit precedente della prova 14. Dall'audit delle azioni del 27 novembre (`stock/AUDIT_2026-11-27.md`): il difetto dei dividendi
di fine periodo non si vede nelle serie della prova 14 (controllo dei 43 stacchi); resta aperta la riga «demo-ordini:15» (la regola della
banca centrale non è mai girata in avanti sul demo).

## Segnalazioni per live-path-reviewer

* Se la prova 14 va al demo, l'ordine dell'ingresso deve partire dopo la chiusura della barra delle 13:59 e quello dell'uscita entro le
  13:59:59 del giorno del comunicato: la prova assume l'esecuzione all'apertura del minuto dopo; con un ritardo oltre le 14:00 l'uscita
  cade dentro il comunicato. Da controllare anche la leva sul conto demo (148% per una notte) e l'interesse vero.
* La regola della banca centrale della miscela sul demo non è mai girata in avanti (`stock/AUDIT_2026-11-27.md:177`).

## Decisioni per Alessio

1. Se la prova 14 sul QQQ, bocciata il 24 ottobre dalle sue regole scritte prima, può andare al demo per la regola nuova dell'11 dicembre
   (che giudica sul 2016-2024, anni che le regole della prova dichiaravano non decisivi) oppure resta bocciata e si guarda solo in avanti
   (come dice il nuovo `stock/VAULT.md`, punti 2 e 4).
2. Se va al demo: sapendo che nel periodo chiuso la leva prima della banca centrale ha reso meno del QQQ tenuto fermo, la scelta vera è
   «tenere il QQQ con un po' di leva».
3. Interesse sul prestito e commissioni del broker del demo (6% e Interactive Brokers «fisso» sono «da verificare»).

## Domande aperte

1. Il punto 2 della regola dell'11 dicembre («anche se altre idee lo hanno già aperto») vale anche per una prova che **lo stesso periodo
   chiuso lo ha già aperto per sé e non lo ha passato**? Le regole della prova 14 e `stock/VAULT.md` punto 4 dicono di no.
2. Le due finestre del 20 settembre 2023 e del 20 marzo 2024 sono state eseguite o saltate? Serve rieseguire `p014.py` con le barre di
   Alpaca, che non sono in questo contenitore.
3. Rieseguito oggi con gli archivi di Alpaca, `p014.py` dà gli stessi numeri del 24 ottobre? Non verificato qui (mancano le barre).

## Cosa non ho potuto rieseguire

`python -m stock.prove.p014` (barre al minuto e azioni societarie di Alpaca assenti), quindi: eventi saltati, ordini rifiutati, controlli
dei buchi nelle barre, sensibilità della leva e della finestra. Ho rieseguito tutto il resto con le serie salvate nel repository, Yahoo e
FRED.
