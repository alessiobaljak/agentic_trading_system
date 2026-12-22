# Lo stato dell'area azioni

## Progetto in corso (dall'11 dicembre 2026): la macchina Hetzner
Il demo delle azioni deve girare sulla macchina con un servizio suo, non con sessioni o routine.

* **Fatto (11 dicembre)**: servizio versione 1, solo lettura (`servizio/`): legge il conto demo Alpaca ogni 5 minuti e scrive su Firebase
  `/azioni`; rifiuta ogni indirizzo che non sia il demo; chiavi passate da systemd da file di root; 9 test passati
  (`python -m pytest stock/servizio -q`). Revisione di live-path-reviewer (`revisioni/2026-12-11-servizio-v1.md`): un problema Alto
  (la chiave Firebase con lo stesso nome di un file del repository) corretto; corretto anche il Medio dei rimandi. Restano da fare
  (Medi): limitare la chiave Firebase al solo ramo `/azioni` con un utente suo; un battito separato per «conto letto» e «servizio vivo»;
  test di `principale` e `scrivi_firebase`. Prima della versione con gli ordini: limiti fissi delle azioni nel codice e un modo di
  chiudere tutto che non dipenda da Firebase.
* **12 dicembre, 04:13 (ora della macchina)**: installato dal proprietario; giro di prova riuscito («giro finito, esito 0», dal registro
  di sistema incollato dal proprietario). Ricontrollo di live-path-reviewer: APPROVE. Timer acceso dal proprietario il 12 dicembre (ok e comando suoi); chiave originale cancellata; nessun file di chiavi nel repository della macchina (`git status`: solo `data/` e un rapporto delle crypto).
* **Serviva dal proprietario** (fatto il 12 dicembre): chiavi demo Alpaca, chiave Firebase delle azioni, installazione e ok all'accensione
  (`da_fare_proprietario.md`, passi in `servizio/INSTALLARE.md`).
* **Serve dalla sessione crypto (custode)**: attivare la cassetta `ops/aree/stock/requests/` sulla macchina.
* **Dopo**: la scheda in dashboard (legge `/azioni/demo`, `/azioni/demo_giorni`, `/azioni/battito`, giorno di New York); poi il codice
  degli ordini con la prima strategia che passa (con live-path-reviewer e ok del proprietario).

## Ricerca (va avanti accanto)
* Prova 1 (la notte su SPY e QQQ): regole scritte (`ricerca/prova_001/REGOLE.md`). Dati: da scaricare (prezzi giornalieri pubblici, o
  Alpaca dopo le chiavi).
* Leve in ordine: `leve_di_profitto.md`.

## Decisioni della sessione
* 11 dicembre: periodo chiuso dal 1° gennaio 2025 (`VAULT.md`); giorni del conto contati in ora di New York.

## Le routine dell'area (12 dicembre 2026)
* Riepilogo del lunedì: acceso, ogni lunedì alle 08:13 di Zurigo, legato a questa sessione.
* Giro delle idee, **4 volte al giorno** (07:43, 11:43, 14:43, 20:43 di Zurigo; richiesta del proprietario del 12 dicembre: «almeno 4 volte al giorno all'inizio»): idee nuove con strategy-scout, prove con strategy-researcher, proposta di profitto del giorno), alle 07:43 di Zurigo:
  acceso il 12 dicembre con l'ok del proprietario, legato a questa sessione; il primo giro è oggi alle 07:43.

## Ricerca al 12 dicembre 2026, sera
* 10 prove eseguite (1, 2, 3, 4, 5, 6, 8, 10, 11, 12; la 7 aspetta la verifica della vendita allo scoperto delle quotazioni nuove; la 9
  non ha dato): nessuna passa. La migliore dopo i costi: la 4 (rimbalzo della settimana fra azioni, 5-7% l'anno, t 1,3-1,8).
* Dati pronti: fondi (Yahoo dal 1999), minuti Alpaca dal 2016, universo delle 500 azioni più scambiate con le uscite dalla borsa.
* Prossimo passo proposto al proprietario: misurare sul demo il costo vero degli ordini all'asta (decide la notte fra azioni).

## 12 dicembre 2026, pomeriggio
* Il proprietario: «mandala al revisore»: prove 13 (notte fra azioni con il costo d'asta misurato) e 17 (prima della Fed) mandate a
  backtest-auditor nonostante la regola «ogni anno positivo» non sia rispettata (13: 2019 e 2023; 17: 2016 e 2021). La decisione su quella
  regola resta del proprietario.
* Il proprietario chiede «ogni giorno in positivo da un punto di vista di net profit». Misura sulla prova 13 variante 1 (serie netta,
  `ricerca/prova_013/risultati/serie_1.csv`): giorni positivi 56,0% su 2.036, settimane 58,2%, mesi 64,3%, media +0,032% al giorno.
* Revisione della prova 17: il «no» è giusto. Problema Alto comune a tutte le prove: l'esame (`ricerca/prova_001/esame.py`) faceva passare il
  confronto con lo SPY con il solo Sharpe più alto; corretto il 12 dicembre: serve anche la probabilità di batterlo almeno 0,80 (decisione
  dell'11 dicembre). Nessuna prova cambia esito (nessuna passava).
* Le note del revisore finite in `audits/` (cartella delle crypto, non salvabili da qui): copia in `revisioni/proposta_memoria_revisore_2026-12-12.diff`.

## 12 dicembre 2026, sera: il proprietario alza l'asticella
* «non sto cercando strategie da 7% annuo [...] le strategie ed idee provate devono essere centinaia, migliaia se serve»: la ricerca passa
  alle **griglie** (la fabbrica, prova 18: 129 varianti fissate prima, con il conto delle prove). Protezioni che restano: regole prima,
  conto delle prove, revisore, periodo chiuso una volta sola.

## Video da YouTube (13 dicembre 2026)
* Il proprietario: «voglio che sia tu a trovarli [...] i video devono provenire anche da YouTube». Cercarli funziona (ricerca sul web e
  ricerca di YouTube). **Ascoltarli da qui no**: YouTube chiede «conferma di non essere un robot» agli indirizzi dei server (yt-dlp e
  youtube-transcript-api rifiutati il 13 dicembre), e i siti di trascrizione provati rispondono 403 o pagina vuota. Strade: il computer del
  proprietario collegato alla sessione (indirizzo di casa), oppure solo titolo, descrizione e pagine collegate ai video. Il video mandato
  dal proprietario (file) è stato trascritto qui con faster-whisper: con un file funziona.
* Le 11 skill «trader-*» sono installate (13 dicembre): la «trader-pelosi» legge le dichiarazioni della Camera, base per la prova sulle
  operazioni del Congresso.

## La regola sul VIX sul conto demo (13 dicembre 2026)
* Decisione del proprietario: «la regola VIX va in alpaca o paper ora» (prova 34, prima del periodo chiuso, non candidata per gli anni).
* Servizio versione 2 (`servizio/strategia_vix.py`): revisione live-path-reviewer REQUEST CHANGES (interruttore illeggibile; ribilanci
  giornalieri oltre il conto), corretto, ricontrollo **APPROVE** (`revisioni/2026-12-13-servizio-v2.md`). Restano nel backlog: motivo
  degli ordini respinti ed esito dopo l'asta (Medio 5); ultimo prezzo mancante = si usa la chiusura di ieri con il 2% di margine (Basso 12).
* Da fare dal proprietario: installare e accendere (`servizio/INSTALLARE.md`, «Versione 2»), con il conto demo vuoto.
* **13 dicembre**: il proprietario ha installato e acceso la regola («fatto, regola VIX accesa sulla macchina»). Primo giro utile: lunedì
  14 dicembre fra le 15:40 e le 15:48 di New York. In dashboard (Azioni → Conto demo) c'è ora la sezione «Regola sul VIX».
* Modifica di solo resoconto in `giro_vix` (la decisione del giorno non viene più coperta dalle note dei giri dopo): da rivedere con il
  prossimo gruppo di modifiche al percorso degli ordini e da installare con il prossimo `installa.sh`; non cambia gli ordini.

## Ricerca del 14 dicembre 2026 (giri delle idee)
* Prove 51-59 scritte prima del calcolo ed eseguite: 0 passano (vendite allo scoperto FINRA, liquidità Fed, Bitcoin del fine settimana e il suo contrario, ampiezza, incertezza dai giornali, volatilità negoziata, fondi asiatici di notte). Dettagli in `REGISTRO.md`.
* Ferme per dati bloccati da questa macchina: 48 (13F, www.sec.gov 403) e 52 (Wikipedia, 429). Servono lo scarico dal server (cassetta delle richieste, `da_fare_proprietario.md`).
* Lezione ricorrente: dove il segnale lordo c'è (57, 59), è di pochi centesimi di punto per operazione e i costi lo superano; le regole di uscita dallo SPY riducono la discesa ma rendono meno.

## La regola sul VIX: nessun ordine il 14 dicembre, correzione installata il 15
* Il 14 dicembre il segnale era acceso (VIX 23,25 contro volatilità di 10 giorni 18,44, chiusura dell'11) ma nessun ordine: la Cboe rinvia
  (307) da cdn.cboe.com a cdn-api.cboe.com, il servizio non segue i rinvii, e la riserva Yahoo rispondeva 429 al nome di programma.
* Correzione (fonte cdn-api.cboe.com, Yahoo con agente da browser): revisione APPROVE (`revisioni/2026-12-15-fonte-vix.md`), 23 test;
  installata dal proprietario il 15 dicembre («fatto installato»). Primo giro utile: 15 dicembre 15:40-15:48 di New York.
* Da fare (Medio del revisore): se la Cboe risponde 200 senza il giorno di ieri, provare Yahoo invece di fermarsi.

## Decisione del proprietario, 15 dicembre 2026: guadagnare sia quando sale sia quando scende
* Testo: «devi trovare delle idee che, diciamo, performano, battendo ovviamente il fatto di tenere solamente quella specifica azione. Cioè
  noi dobbiamo trovare qualcosa che ci renda profittevoli, non importa se il mercato scende o il mercato sale».
* Lettura della sessione per le prove dalla 63: (1) il confronto è con il tenere lo stesso titolo che la strategia scambia (SPY per le
  regole sull'indice, il singolo titolo per le regole su un titolo, il paniere per un paniere), sempre con probabilità 0,80; (2) la
  priorità va alle strategie che guadagnano anche negli anni di calo (2018, 2022), cioè lungo-corto, coperte o con il corto; le regole
  che restano solo comprate o fuori passano in coda. L'esame (`prova_001/esame.py`) resta lo stesso.

## Da decidere: lo Sharpe dell'esame conta gli interessi sui contanti (15 dicembre 2026)
* Prove 66 e 67: con il capitale fermo al 90-98% lo Sharpe sale a 1,8-2,4 solo per gli interessi (5% nel 2023-2024); sopra i contanti
  è 0,01-0,46. L'esame (`ricerca/prova_001/esame.py`) usa il rendimento totale, non quello oltre i contanti.
* Proposta: per le strategie che tengono contanti, giudicare anche lo Sharpe oltre i contanti (tasso dei buoni a 3 mesi). Nessuna prova
  già fatta cambia esito (nessuna passava). È una modifica dell'esame: la decide il proprietario.
* **Deciso dal proprietario il 15 dicembre**: «sì, misura il guadagno al netto degli interessi». Fatto: `esame(x, confronto, contanti=...)`
  in `ricerca/prova_001/esame.py` e `ricerca/contanti.py` (buoni a 3 mesi, tasso del giorno prima); obbligatorio dalla prova 69 per
  strategia e confronto; test `ricerca/test_contanti_esame.py`.

## Paper a tavolino delle prove 60 e 61 (deciso dal proprietario il 15 dicembre: «60 e 61 paper»)
* `paper/` (README, `aggiorna.py`, test di parità con le prove e sul periodo chiuso): linee 60-V1, 60-V5, 61-V1, 61-V2 più lo SPY, da 100,
  dal 16 dicembre 2026. Nessun ordine, nessun conto. Si aggiorna con `python3 -m stock.paper.aggiorna` dopo la chiusura di New York.
* Le prove non avevano passato l'esame (probabilità di battere lo SPY 0,50-0,61): il paper è per scelta del proprietario.

## La regola sul VIX: nessun ordine anche il 15 dicembre, seconda correzione (16 dicembre)
* Causa: le barre dello SPY si chiedevano fino a «oggi» e il piano gratuito di Alpaca risponde 403 ai dati recenti; l'allarme del giro della
  finestra veniva poi cancellato dal giro dopo (5 minuti), quindi in dashboard non si vedeva.
* Correzione: fine della richiesta = ieri; un giro senza decisione non cancella più l'allarme. Revisione APPROVE
  (`revisioni/2026-12-16-barre-spy-allarmi.md`), 25 test. Da installare dal proprietario (due file: strategia_vix.py e servizio_azioni.py).
* Bassi del revisore da fare: test del 403 delle barre senza ordine; allarme vecchio quando la regola è spenta.

## Correzione del 16 dicembre: cosa è successo davvero il 14 e il 15 dicembre, e terza correzione
* **Il 14 dicembre un ordine è partito** (pagina degli ordini del conto demo, vista dal proprietario): SPY a mercato all'asta di chiusura
  («cls»), 41 quote, alle 15:40:55 di New York, stato «expired», 0 eseguite. La sezione sopra («nessun ordine il 14 dicembre», causa la
  fonte del VIX) era sbagliata: la fonte del VIX era stata provata da questa macchina, non dal server. Il 15 dicembre nessun ordine per il
  403 delle barre (corretto la mattina del 16).
* Causa probabile del «expired»: sul conto demo di Alpaca gli ordini «cls» scadono o si eseguono in parte (forum di Alpaca, discussione
  19155). Correzione: ordine a mercato valido per il giorno («day»), stessa finestra di 20-12 minuti prima della chiusura. Revisione
  APPROVE (`revisioni/2026-12-16-ordine-day.md`), 25 test.
* Scarto atteso dalla prova 34: nei giorni di cambio (circa 18 l'anno) il demo prende il prezzo di 12-20 minuti prima della chiusura invece
  della chiusura; in media vicino a zero (stima del revisore, non misurata).
* Da fare (Medio del revisore): rileggere l'esito dell'ordine e dare un allarme se, con il segnale acceso, la posizione è sotto il 90%
  delle quote (esecuzione parziale). Bassi: testi che parlano ancora di «cls» in strategia_vix.py e README.

## 16 dicembre 2026: primo ordine eseguito della regola sul VIX
* Pagina degli ordini di Alpaca (vista dal proprietario): SPY, a mercato, acquisto di 42 quote alle 15:40:42 di New York, stato «filled»,
  42 su 42, prezzo medio 697,32 $. Posizione: 42 quote, 29.287,54 $ di costo. La terza correzione (ordine «day») funziona.
* Da qui in avanti la regola vende tutto quando il segnale si spegne (VIX² sotto la volatilità di 10 giorni al quadrato).

## Decisioni del proprietario del 17 dicembre 2026
* «focalizziamoci solo dal 2016 ad oggi»: ogni prova si giudica sul 2016-2024 e poi sul 2025-2026; gli anni prima del 2016 non decidono più
  (restano accanto, solo come informazione).
* «dopo aver finito 2025 e 2026 aggiorni la tabella e promuovi in auto quelle a paper/demo»: regola scritta ora, prima di vedere il
  2025-2026: va nel paper a tavolino ogni versione fissata in `ricerca/CHIUSO_TUTTE.md` che ha lo Sharpe oltre i contanti più alto dello SPY
  tenuto sia nel 2016-2024 sia nel 2025-2026, e rendimento positivo in entrambi i periodi. Il conto demo ha un solo conto ed è tutto alla
  regola sul VIX: per il demo serve un secondo conto o una divisione del capitale (decisione del proprietario).
* «voglio che la stessa tabella md sia nella dashboard, una sezione in stock che si chiama strategie»: scheda Azioni → Strategie.
* 17 dicembre: su richiesta del proprietario («la 35 mi raccomando in paper») la prova 35 (IBS sul QQQ, soglia 0,1, uscita a t+2) entra nel
  paper a tavolino dal 18 dicembre, con il QQQ accanto. Nel 2025-2026 aveva Sharpe oltre i contanti -0,10 (2025 -2,1%, 2026 +7,2%).

## Giro del 17 dicembre 2026, pomeriggio
* Paper a tavolino aggiornato; prova 56 aggiunta (prima decisione il 18/12; il dato FRED arriva con ~2 giorni di ritardo, scritto in `stock/paper/README.md`).
* Prove nuove 89, 90, 91 (regole dello scout, eseguite sul 2016-2024): nessuna passa. La più interessante è la 91 (colleghi del settore dopo i conti): Sharpe 0,76, beta circa zero, ma 3 anni negativi e t 1,87; possibile seguito con la data dei conti stimata senza guardare avanti.
* Da ricontrollare: nella 89 lo SPY di confronto vale 1,04 (di solito 0,73).
* Decisioni aperte del proprietario: sconto per il numero di versioni sì o no (prova 88); secondo conto demo per la prova 13.

## Decisione del proprietario, 17 dicembre 2026: lo sconto resta
* «Teniamo lo sconto»: nelle prove delle azioni la probabilità di non essere fortuna si conta con lo sconto per il numero di versioni provate (come in `REGOLE_COMUNI.md`). Vale per tutte le prove, quelle fatte e le prossime.
* Effetto: la prova 88 (IEF negli ultimi 3 giorni del mese) non passa l'esame (0,71 con lo sconto, soglia 0,80). CORREZIONE della sera: la regola di promozione del 17/12 non usa lo sconto (la 20 e la 56 sono state promosse così), quindi il 2025-2026 della 88 si apre come per le altre (`stock/ricerca/CHIUSO_TUTTE.md`). Le quattro promosse (13, 20, 50, 56) non cambiano.

## Secondo conto demo (17 dicembre 2026, sera)
* Il proprietario: «ne abbiamo già due, usa l'altro». Il secondo conto demo (chiavi nei segreti dell'ambiente cloud, mai nel repository) risponde anche per gli ordini: attivo, 100.000 $ in contanti, vendita allo scoperto abilitata, nessuna posizione (letto il 17/12 da `paper-api.alpaca.markets/v2/account`).
* Limite trovato prima di costruire: sul demo di Alpaca gli ordini alle aste («cls») scadono o si eseguono in parte (visto il 14/12 con la regola sul VIX) e i prezzi sono simulati: il demo NON misura il costo vero delle aste della prova 13. Proposta al proprietario: usare il secondo demo per le promosse su ETF (20, 50, 56) e lasciare la 13 a tavolino con i costi più alti. In attesa della sua scelta; nessun ordine mandato.
* Libreria di fonti del proprietario (1.499 righe, 17/12): non nel repository; lo scout la legge per scrivere le prove dalla 92.

## Secondo conto demo acceso (17 dicembre 2026, sera)
* Il proprietario: «sì le tre ETF»: sul secondo conto demo girano 20-vigilia, 50-VIX9D e 56-incertezza, un terzo del conto ciascuna, un solo ordine SPY a mercato al giorno verso le 15:40 di New York (`stock/demo2/`, README). La 13 va nel paper a tavolino con tre livelli di costo (`stock/paper/`).
* Revisione degli ordini: `stock/revisioni/2026-12-17-secondo-demo.md`, tre giri, APPROVE finale (37 test).
* Lancio: routine nel cloud ogni giorno di borsa alle 15:40 di New York, `bash stock/demo2/giro.sh` (salva stato e giornale nel branch). Interruttore: file `stock/demo2/FERMO`.
* Da fare (Medi del revisore, non fermano): un push fallito dopo un ordine lascia l'ordine senza riconciliazione nel giornale; la 56 sul demo decide 1-2 giorni dopo il paper perché il dato FRED arriva tardi (domanda aperta: nella prova 56 il dato del giovedì era davvero pubblicato prima della chiusura del venerdì?).
* Consigliato al proprietario (non obbligatorio, il codice già lo vieta): spegnere la vendita allo scoperto e portare il margine a 1 sul secondo conto.

## Tetto di 10.000 $ per strategia (18 dicembre 2026)
* Il proprietario: «ok fai in modo che ognuno usi 10k al massimo e se serve 13, 88 e 96 rimettili nella demo».
* Secondo demo (`stock/demo2/`): cinque parti fisse da 10.000 $ (20, 50, 56, 88 su IEF, 96), il resto in contanti; la 13 resta nel paper (motivo nel README). Revisione `stock/revisioni/2026-12-18-tetto-10k.md`: APPROVE.
* Primo demo, regola sul VIX (`stock/servizio/strategia_vix.py`): il proprietario ha chiarito «10k è la base di partenza, ovvio che il valore salirà o sarà diverso giorno per giorno». Quindi niente tetto con margine (l'1,10 era una scelta della sessione, tolta): la regola ha una **cassa propria che nasce a 10.000 $** e segue i suoi risultati, dentro o fuori con tutta la cassa come nella prova 34, nessuna vendita mentre è dentro. APPROVE (stessa revisione, terzo giro). **Da reinstallare dal proprietario** (`stock/servizio/INSTALLARE.md`). Medio B1 da correggere: un errore di rete all'invio di un ordine accettato da Alpaca ferma la regola (con allarme) finché la cassa non si corregge a mano.
* Da fare prima del 31/12 (Medio 1 del revisore): la 96 sul demo deve fermare il giro se Yahoo non ha la chiusura del giorno di borsa prima.

## Revisione delle regole nel paper e nei demo (18 dicembre 2026)
* Il proprietario: «deve essere chiaro quando esci, non te lo puoi inventare [...] devono essere rispettate e seguite anche in paper e in demo».
* Revisione indipendente `stock/revisioni/2026-12-18-regole-paper-demo.md`: 15 casi su 17 conformi o con differenza scritta e motivata; una da correggere: la 20 (prima finestra: la regola tiene Natale 17/12 → 4/1 e salta Capodanno; paper e demo facevano il contrario). In correzione: entrata alla chiusura del 18/12 (un giorno dopo la regola, perché il 17/12 è passato), uscita il 4/1/2027.
* Regola sul VIX con la cassa da 10.000 $ **installata dal proprietario il 18/12** (controllo: `CASSA_INIZIALE = 10_000.0` sulla macchina).
* Correzioni approvate (stessa revisione del 18/12, `stock/revisioni/2026-12-18-tetto-10k.md`): la 20 segue la regola (Natale 18/12 → 4/1/2027, Capodanno saltata, poi 8/1 → 25/1); una fonte giù ferma solo la strategia che la usa; frazioni di quota sul secondo demo (decisione del proprietario: «Frazioni di quota»), nessun ordine sotto 1 $ salvo la vendita totale.
* Giro delle 20:43 (18/12): paper e pagina del secondo demo aggiornati; scout non chiamato in questo giro: oggi quattro giri di idee (prove 98-106, nove prove, nessuna passa) e lo scout ha scritto che le idee forti con i dati gratuiti sono quasi finite; si riprende al giro del mattino.
* **18/12, primo giro del secondo demo NON eseguito**: la routine delle 15:40 di New York è partita (20:40:34 UTC) ed è finita in 17 secondi, senza ordini sul conto e senza stato salvato nel branch. Il `--prova` lanciato dalla sessione alle 15:54 funziona (comprerebbe 41,28 SPY per 20, 50 e 56). Causa non vista da qui (i messaggi della routine non sono leggibili): chiesto al proprietario il testo della notifica. Riserva: lunedì 21/12 alle 15:46 di New York la sessione controlla e, se manca l'ordine, lancia il giro a mano (codice approvato). Effetto: la 20, la 50 e la 56 entrano con un giorno di borsa di ritardo rispetto al paper.
* **Causa trovata (19/12, schermata della notifica del proprietario)**: la routine del giro creava una sessione nuova SENZA il repository («/home/user è vuota, giro.sh ed esegui.py non ci sono»). Spenta (trig_01UjcCvMDne8WyCDsbHVcJHY, tenuta per la storia); al suo posto il giro parte in QUESTA sessione, che ha il repository e le chiavi, alle 15:32 di New York nei giorni di borsa (trig_01KbzrKgG71BuGae5aiBM5NA); riserva alle 15:46 del 21/12 che controlla l'ordine. Rischio noto: se la sessione è occupata il giro arriva tardi e, fuori dalla finestra 5-30 minuti, non ordina (lato prudente).
* 19/12: FRED (`fredgraph.csv`) risponde 403 a questa macchina: il paper non ha scritto il 18/12 (in correzione: una fonte giù ferma solo le linee che la usano); sul secondo demo la 56 si ferma da sola (tabella delle fonti), le altre vanno avanti.
* 19/12, connettori del proprietario: Alpha Vantage, FMP e Bigdata.com rispondono; Financial Datasets ha il credito a zero. Chiavi nell'ambiente: FMP come Network secret (intestazione `apikey`, funziona), Alpha Vantage come variabile `ALPHAVANTAGE_API_KEY` (si legge da una sessione nuova).
* Prova 107 (giudizi degli analisti, FMP): il piano gratuito copre pochissimi simboli: nelle prime 228 richieste 216 simboli «non disponibili con il piano attuale», 12 scaricati, poi il limite del giorno (429). Con il piano gratuito la prova non si può fare sulle 500 azioni: serve un piano a pagamento (decisione del proprietario). Script `stock/ricerca/prova_107/scarica.py` pronto, con ripresa.
* 19/12, il proprietario sul piano a pagamento di FMP per la prova 107: «No, non vale la spesa». La 107 resta ferma con le regole scritte; si riapre solo se cambia il dato.
* 19/12, giro del mattino: prove 108 (rotazione con la leva), 109 (raggruppamenti di azioni venduti allo scoperto) e 110 (debito di margine): nessuna passa l'esame. Periodo chiuso aperto per 108 V6 (0,26 contro 0,46 dello SPY: non promossa) e 109 V3 (0,84 contro 0,46 sulla carta, ma con un giorno a −90,7% e il seguente a +609%: numeri non credibili, al revisore delle prove; nessuna promozione prima del suo verdetto). 110 non aperta (sotto lo SPY nel 2016-2024). FRED ancora 403; il paper non ha giorni nuovi (sabato).
* 19/12, revisore sulla 109: FAIL. Prezzi veri, calcolo riproducibile, nessuno sguardo nel futuro; ma il conto non aveva margine né chiusura forzata (poteva andare sotto zero): con la chiusura forzata il 2016-2024 scende a 0,48, sotto lo SPY. Non promossa. Aggiunti ai costi delle prove (README) il margine dei corti con chiusura forzata e l'esclusione dei fondi quotati nelle prove sulle società. Da verificare: le regole di margine di Alpaca per i titoli sotto 5 $; le prove 64 e 021->039 (con corti) avrebbero lo stesso difetto, ma non sono promosse.
* 19/12, giro del pomeriggio: prove 111 (momento di Clenow), 112 (rimbalzo con il VIX alto) e 113 (MOVE e luci di rischio): nessuna passa l'esame. 113 V6 aperta sul 2025-2026: 0,22 contro 0,46 dello SPY, non promossa; 111 e 112 sotto lo SPY nel 2016-2024, non aperte. La chiave di FRED non è ancora nell'ambiente; quella di Alpha Vantage ora si legge.
* 19/12, giro della sera: prove 114 (fine del silenzio dopo la quotazione) e 115 (aste del Tesoro): nessuna passa, nessuna sopra lo SPY nel 2016-2024 (periodo chiuso non aperto). Oggi 8 prove (108-115), 0 promosse. La chiave di FRED non è ancora nell'ambiente.
* 20/12: prova 116 (DIX e GEX, versione «quota dosata» V5, SPY fra 50% e 125%): periodo chiuso aperto, 0,79 contro 0,46 dello SPY (2025 +24,7%, 2026 +4,7%); promossa per la regola del 17 dicembre; revisore PASS (con il prestito di Alpaca 0,763 contro 0,749 e 0,768 contro 0,463). Va nel paper; per il demo servono il sì del proprietario (quota 1,25 sul margine) e la revisione del percorso degli ordini. Decisioni chieste dal revisore al proprietario: margine minimo sullo SPY per promuovere? rischio dei valori GEX rifatti dopo?
* 20/12, giro di mezzogiorno: lo scout non ha trovato idee con guadagno atteso di almeno 0,3 (nessuna prova 117). I dati gratuiti che rispondono da qui sono già usati, non hanno storia prima del 2023 o si ricalcolano (NFCI); si riapre solo con un archivio storico nuovo (notizie datate, opzioni per titolo, elenco storico del Russell 2000), che è a pagamento: decisione del proprietario. Dettagli in `stock/leve_di_profitto.md`, «20 dicembre, mezzogiorno».
* 20/12, il proprietario: «la regola è fare più del SPY» (guadagno, non solo Sharpe). Conto fatto (`stock/ELENCO_PROVE.md`, pagina Strategie): nel 2016-2024 senza leva nessuna delle sette promosse rende più dello SPY (SPY +14,4% l'anno; 116 +14,1%, 96 +12,4%, 56 +12,3%, 13 +10,5%, 50 +10,3%, 20 +9,9%, 88 +4,4%); dal 2021 solo la 13 (24.184 contro 20.366 su 10.000). Chiesto se la leva fino a 2 (il massimo di Alpaca di notte) conta. La 13 nel 2025-2026 segue molto la differenza fra chip e software di notte (correlazione 0,47 nel 2025 e 0,86 nel 2026 con SMH meno IGV) e lo SPY di notte (0,69 e 0,62): non è neutra come nel 2016-2024.
* 20/12, prova 117 (la 13 neutra per settore): il guadagno per unità di rischio resta (Sharpe 1,22 contro 1,17), ma il rendimento scende da 10,5% a 7,0% l'anno; nessuna passa; non aperta. La concentrazione della 13 su chip contro software è nuova del 2025-2026: nel 2016-2024 la correlazione era sotto 0,3 (tranne il 2024).
* 20/12, giro della sera: paper senza giorni nuovi (domenica); scout non chiamato: due giri oggi senza idee sopra 0,3 e i dati gratuiti già controllati a mezzogiorno; si riprende domattina. Domani alle 21:32 svizzere il primo giro vero del secondo demo.
* 21/12, prova 118 (idea del proprietario: leva, stop e presa di profitto sulle promosse): lo stop e la presa di profitto tolgono guadagno; la leva fissa 2 fa più dello SPY in tutti e due i periodi con discesa minore (13: 18,9% e 41,8% l'anno; sei del demo senza la 13: 18,6% e 19,3%, contro 14,7% e 11,1% dello SPY); non passa l'esame solo per gli anni non positivi; il 2025-2026 è solo riportato (non pulito). Proposta al proprietario: le sei del secondo demo a leva 2 (serve il suo sì e la revisione del percorso degli ordini).
* **21/12, decisione del proprietario (obiettivo)**: «l'obiettivo è fare meglio dello S&P 500 dal punto di vista del profitto, cioè del ritorno. Va bene lo Sharpe [...] ma l'obiettivo è: se investo 1.000 € sullo SPY e a fine anno valgono 2.000, una strategia deve fare in modo che valgano di più». E: «fai delle altre prove, sempre con criteri e seguendo le metodologie, però devi anche provare leve, stop loss, alternative. Guarda i dati passati, dove le altre strategie hanno fallito, cerca analisi che ci sono sfuggite per raggiungere questo obiettivo». Quindi: il criterio principale per scegliere è il rendimento sul conto più alto dello SPY (con la leva che Alpaca permette: 2 di notte, fino a 4 dentro la giornata con almeno 25.000 $, da verificare); l'esame resta come controllo contro la fortuna. Piano: prova 119 (tutte le prove già fatte rilette con la leva), 120 (miscela delle migliori a leva), 121 (stop sulle strategie lunghe sullo SPY e alternative).
* 21/12, prove 119-121 (obiettivo del proprietario: rendimento sopra lo SPY): fanno più dello SPY in tutti e due i periodi la 13 a leva 2 (18,9% e 41,8% contro 14,4% e 11,1%; non eseguibile sul demo di Alpaca per le aste), la regola sul VIX con SSO (31,0% e 13,6%, ma discese −32% e −33% contro −34% e −19%), la 96 a leva 1,5 (15,4% e 12,3%, margine piccolo) e la miscela a pesi uguali a leva 2 (21,8% e 13,8%). Nessuna passa l'esame (anni negativi); il 2025-2026 non è pulito (segnali già visti). Gli stop tolgono rendimento quasi sempre. Proposta al proprietario: la regola sul VIX con SSO come parte nuova del secondo demo (serve il suo sì, la modifica al codice degli ordini e la revisione).
* 21/12, prova 122 (la 13 con ordini normali alle 15:58 e alle 09:31 al posto delle aste): non passa, perde in tutte le varianti. Il guadagno lordo della 13 è circa 0,04% a notte; lo scarto di un ordine normale è 0,13-0,58% a notte (l'uscita delle 09:31 da sola 0,19-0,21% per lato), quello delle aste 0,011%. Quindi la 13 si può fare solo con le aste di chiusura e di apertura: sul demo di Alpaca scadono, resta nel paper a tavolino. Il segnale è lento (252 giorni): spostare la notte di un giorno non cambia il lordo. Domanda aperta del ricercatore: per un segnale lento serve un controllo diverso dalla notte spostata (per esempio titoli mescolati).
* 21/12, giro dello scout: regole delle prove 123 (fondi a leva su più classi con tendenza), 124 (rottura dei primi 5 minuti sui titoli con volume anomalo, leva 4) e 125 (assicurazione di portafoglio con leva). La 125 non passa: nel 2016-2024 tre varianti fanno più dello SPY (16,4%, 15,4%, 16,1% contro 14,6%) ma non si distinguono dal caso; la versione fissata nel periodo chiuso fa 3,0% l'anno contro 10,8%. La 123 e la 124 in calcolo.
* 21/12, prova 123 (fondi a leva su più classi con tendenza): non passa. Solo UPRO con tendenza fa più dello SPY nel 2016-2024 (15,8% contro 14,4%), non si distingue dal caso e nel periodo chiuso fa 5,7% contro 11,1%. I titoli di Stato a leva (TMF) tolgono rendimento e non salvano il 2022. Resta in calcolo la 124.
* 21/12, prova 124 (rottura dei primi 5 minuti sui titoli con volume insolito, «Stocks in Play»): non passa. Tutte e 6 le versioni perdono in tutti gli anni (la originale −90,6% l'anno, discesa −100%; −13 punti base per operazione già prima dei costi); il volume insolito non fa meglio di titoli presi a caso. Limite: con barre di 5 minuti la regola prudente «stop ed entrata nella stessa barra = perdita» manda allo stop il 97% delle operazioni; lo stop controllato al minuto sarebbe un'idea nuova. Periodo chiuso non aperto (`ricerca/prova_124/RISULTATI.md`).
* 21/12, secondo demo a leva 2 (il proprietario: «Prepara demo leva 2»): codice pronto FUORI dal branch (il giro parte dal branch: salvarlo è accenderlo), revisione `revisioni/2026-12-21-leva-2.md`: REQUEST CHANGES per un Alto (una parte ferma teneva le quote oltre 2 volte il suo valore), corretto, ricontrollo APPROVE. Ogni parte a leva 2 sul suo valore, prestito virtuale del gruppo al 6,75%/360, acquisti entro il 99,5% del potere d'acquisto della notte (200.000 $ letti oggi con la prova a secco). Numeri delle cinque tenute come sul demo (`ricerca/prova_118/demo_cinque_leva2.py`): 2016-2024 16,9% contro 14,7% dello SPY, discesa −29,3% contro −33,7%, 2016 e 2022 non positivi, probabilità contro lo SPY 0,69; 2025-2026 (non pulito) 17,1% contro 11,1%. Il 18,6% detto prima comprendeva la 116. In attesa del sì del proprietario; poi copia nel branch dopo il giro delle 15:32 di New York. Aperti (Medi e Bassi): dividendi e contanti non entrano nelle parti (circa −2,4 punti l'anno per una parte sempre dentro, stima), esecuzione parziale della vendita «tutte ferme» (R1), piccole vendite giornaliere per gli interessi con tutte ferme (R2), un interruttore che venda tutto (FERMO ferma anche le vendite).
* 21/12 sera, giro dello scout: regole delle prove 126 (rottura dei primi 5 minuti su QQQ, SPY o TQQQ, stop al minuto) e 127 («Stocks in Play» con stop al minuto, dopo la 126). La 126 è in calcolo.
* 21/12 sera, prova 126 (rottura dei primi 5 minuti su un solo fondo): non passa. QQQ a leva 1 −16,5% l'anno; c'è un piccolo vantaggio prima dei costi (+4,8 punti base per operazione) ma i costi sono 12,8; lo stop al minuto non cambia l'esito; le leve peggiorano. La famiglia «rottura dell'apertura» (19, 37, 38, 89, 100, 124, 126) è tutta negativa (`ricerca/prova_126/RISULTATI.md`). La 127 si esegue con la sua regola di fermata.
* 21/12 sera, prova 127 («Stocks in Play» con lo stop al minuto): non passa. Lo stop al minuto porta il guadagno prima dei costi da −13 a +9 punti base per operazione, ma il costo è 36: la originale fa −82,8% l'anno, la meno cattiva (stop al 50%) −23,8%. Chiusa la strada della rottura dell'apertura (19, 37, 38, 89, 100, 124, 126, 127): un vantaggio lordo piccolo c'è, i costi di un'operazione al giorno o più se lo mangiano (`ricerca/prova_127/RISULTATI.md`).
* 22/12, il proprietario: «Accendi leva 2». Codice a leva 2 nel branch (revisione `revisioni/2026-12-21-leva-2.md`: APPROVE dopo la correzione delle parti ferme); test del demo 80 passati; prova a secco sullo stato vero: dal giro delle 15:40 di oggi compra altre 41,04 SPY (in tutto 82,08, circa 60.000 $ per le parti 20, 50 e 56), potere d'acquisto della notte 169.982 $. Primo giro a leva 1 il 21/12: 41,0379 SPY a 731,02 $.
* 22/12 mattina, giro dello scout: regole delle prove 128-133 con tre fonti gratuite mai usate (OpenInsider per gli acquisti dei dirigenti, DoltHub per le stime degli analisti e le opzioni per azione): 128 dirigenti (prende il posto della 24), 129 tanti dirigenti insieme, 130 revisioni degli analisti, 131 società veicolo sotto il deposito, 132 opzioni per azione, 133 gas e petrolio a 12 scadenze. 130 e 132 si giudicano dal primo mese con dati (prima il dato non esiste). In calcolo 128, 130 e 133; poi 129 (dati della 128), 131 e 132 (scarico di circa un giorno).
* 22/12, prova 130 (revisioni degli analisti): non eseguibile. L'archivio gratuito ha caricato in blocco nel 2021 le stime dal 2018: metà delle fotografie 2018-2021 non erano salvate nel loro giorno, quindi il passato non è affidabile. Dal maggio 2021 i dati sono buoni ma troppo corti per il t da 3 (in coda). Lo stesso controllo vale per la 132 (opzioni per azione, stesso tipo di archivio) prima dello scarico.
* 22/12, prova 133 (gas e petrolio, fondo a 12 scadenze contro fondo a una): non passa. La versione fissata fa 9,2% l'anno contro 14,6% dello SPY; la regola sulla pendenza non aggiunge niente (al contrario fa meglio). Fissata in `README.md` la regola del debito con i corti: il ricavato dei corti non lo riduce (prudente, da ricontrollare su Alpaca).
* 22/12, prova 132 (opzioni per azione): non eseguibile per lo stesso motivo della 130 (archivio caricato in blocco nell'aprile 2021). 130 e 132 restano in coda per una prova dal maggio 2021, se un giorno ci sarà un perché per accettare un periodo così corto. Cancellati i dati copiati delle due prove (circa 10,7 GB, si riscaricano in pochi minuti): le verifiche della 130 le ho rilanciate prima (pulite); quelle della 132 le ha girate solo il ricercatore, perché ho cancellato i dati prima di rilanciarle (per rifarle va ricopiato l'archivio, circa 90 secondi).
* 22/12, prova 128 (acquisti dei dirigenti): non passa. La versione fissata fa 9,1% l'anno contro 14,5% dello SPY ed è sotto lo SPY in tutti gli anni; contro titoli presi a caso sta al 13° percentile. Aperto (Medio): il ricercatore ha trovato rettifiche sbagliate nei prezzi giornalieri di Alpaca (41 titoli) e barre a volume zero dopo i cambi di nome; vanno controllati nelle prove già fatte su azioni singole con le barre di Alpaca. In calcolo la 129 (tanti dirigenti insieme) e la 131.
* 22/12, prova 129 (più SPY quando tanti dirigenti comprano insieme): non passa. La versione fissata fa 16,1% contro 14,4% dello SPY ma con una discesa peggiore (−36,2% contro −33,7%), e il guadagno in più viene quasi tutto dal 2020; nel 2006-2015 tutte le versioni fanno peggio dello SPY (`ricerca/prova_129/RISULTATI.md`). Resta in calcolo la 131.
* 22/12, prova 131 (società veicolo sotto il deposito): non passa. 2019-2024: 15,6% l'anno contro 17,1% dello SPY, ma con metà della discesa (−16,5% contro −33,7%); la versione migliore poggia su un solo titolo con un errore di dati. In coda se si trovano le date dei voti. Giro del 22/12 mattina chiuso: delle 6 idee dello scout nessuna passa (128, 129, 131, 133 non passano; 130 e 132 non si possono provare).
* 22/12, prova 137 (oro solo di notte): non passa. Il fatto c'è (+11,0% l'anno lordo di notte, −0,8% di giorno), ma un giro costa quanto guadagna una notte; come la 13, vivrebbe solo con gli ordini d'asta, che sul demo di Alpaca scadono (`ricerca/prova_137/RISULTATI.md`).
* 22/12, prova 135 (leva sullo SPY nei giorni degli annunci): non passa. La versione fissata fa 14,72% contro 14,41% dello SPY ma con discesa −38,25% contro −33,72%; il vantaggio dei giorni degli annunci c'era nel 1997-2015 (14,2 punti base contro 2,1) ed è quasi sparito dopo (8,8 contro 5,6) (`ricerca/prova_135/RISULTATI.md`).
* 22/12, prova 136 (rimbalzo di gennaio dei titoli venduti per le tasse): non passa. Sul 2016-2024 la versione fissata fa 16,6% contro 14,4% dello SPY con la stessa discesa, ma il vantaggio viene quasi tutto da dicembre 2022; sul periodo chiuso, aperto una volta, fa 10,9% contro 11,1%. Decisioni della sessione sulle due domande del ricercatore: niente finestra in avanti di dicembre 2026 (la prova non passa); niente revisore sulla correzione di contabilità (riguardava 0,00009 punti di discesa e il periodo chiuso ha detto no comunque). Il periodo chiuso è stato aperto senza revisore, come per la 121, 123 e 125 (promozione automatica decisa dal proprietario il 17/12); la nota in `ricerca/vault.py` dice il contrario: da allineare. Nuovi esempi di scorpori registrati da Alpaca come raggruppamenti (LILA, BIP, BEP) aggiunti alla trappola 36 (`revisioni/KNOWN_PITFALLS.md`).
* 22/12, prova 139 (notizie vecchie contro notizie nuove): non eseguibile. Nell'archivio gratuito delle notizie solo 41 risultati trimestrali su 100 hanno la prima notizia nel giorno giusto (ne servivano 90), l'ora manca quasi sempre e le società uscite mancano (`ricerca/prova_139/RISULTATI.md`). In coda per il prossimo giro dello scout: la stessa idea con le notizie di Alpaca, con lo stesso controllo delle date prima di ogni calcolo. Dati dell'archivio (1,6 GB) tenuti in `prova_139/dati/` per ora.
* 22/12, prova 134 (nuovi massimi con lo stop che sale): non passa. La versione fissata fa 10,7% l'anno contro 14,7% dello SPY (2017-2024); entrare a caso rende uguale o di più (`ricerca/prova_134/RISULTATI.md`).
* 22/12, **problema nei dati (Medio, aperto)**: l'elenco comune dei titoli (`ricerca/dati_comuni.elenco_titoli`) non ha dal 4% al 14% delle 500 azioni più scambiate di ogni anno, fra società uscite e anche quotate (trappola 47). Lo usano la 13 (anche nel paper a tavolino: oggi 495 titoli dall'elenco incompleto) e quasi tutte le prove su azioni singole; le bocciate restano bocciate (di solito la mancanza alza i risultati). Lanciata la prova 140: la 13 rifatta con l'elenco completo. Il caricatore comune e il paper della 13 si correggono dopo il suo esito.
* 22/12, giro delle idee del pomeriggio: tre regole nuove (141 tendenza sui futures sopra lo SPY con SSO e DBMF; 142 rotazione a leva dei forum; 143 offerte di riacquisto per i pacchetti piccoli). Il seguito della 139 con le notizie di Alpaca non si può fare: le notizie di Alpaca partono solo dall'aprile 2026 (prova dello scout su AAPL). Il sito della SEC, prima bloccato, oggi risponde: da riaprire le prove 25 e 48, forse 70, 72, 77 e 79 (ferme per il blocco o per i simboli).
* 22/12, prova 141 fermata al controllo dei dati e ripresa: ad Alpaca mancano distribuzioni dei fondi (DBMF 2019, SPY 2016) e a marzo 2020 le sue chiusure differiscono da Yahoo fino al 2,7% sullo SPY (trappola 48). Deciso prima del calcolo: Yahoo come fonte principale dei fondi, Alpaca come controllo. Aperto (Medio): controllare le prove su fondi calcolate con le barre di Alpaca.
* 22/12, prova 141 (SSO più un fondo di tendenza): non passa. La versione fissata fa 15,5% contro 14,5% dello SPY nel 2020-2024 ma con discesa −35,2% contro −33,7%; sulla storia lunga con i fondi comuni di tendenza il vantaggio sparisce (13,8% contro 13,7% nel 2011-2024) (`ricerca/prova_141/RISULTATI.md`). Prossime in coda: 143 (offerte di riacquisto) e 142 (rotazione a leva dei forum).
* 22/12, prova 143 (offerte di riacquisto per i pacchetti sotto 100 azioni): non passa. Con lo SPY fa 19,1% contro 14,6%, ma con discesa −39,6% contro −33,7%; i casi sono 21 in 9 anni e due fanno il 71% del guadagno (`ricerca/prova_143/RISULTATI.md`). Resta in coda la 142.
* 22/12, prova 142 (rotazione a leva «TQQQ for the long term» dei forum): **per la prima volta nell'area delle varianti passano l'esame e il confronto con lo SPY** sul 2016-2024 (V3 fissata: 66,7% l'anno contro 14,4%, t robusto 4,66), ma nessuna passa il criterio del proprietario (V3 scende −48,5% contro −33,7%). Le soglie vengono da una strategia pubblicata dopo aver visto quegli anni: rischio alto di regole cucite sul passato. Mandata al revisore prima di dire qualcosa al proprietario. Aperto (Medio): l'esame conta gli anni positivi sulla media dei giorni, non sul rendimento composto; con i fondi a leva cambia l'esito (2018 negativo composto per V1, V2, V3, V5). Nessuna prova del passato aveva passato l'esame, quindi nessun esito vecchio cambia.
* 22/12, prova 138 (corti alla fine del blocco dopo la quotazione): non passa. La versione fissata fa 0,47% l'anno; alla scadenza il calo atteso non si vede (25° percentile delle date a caso) (`ricerca/prova_138/RISULTATI.md`). Manca una fonte gratuita, salvata nel suo giorno, dei titoli prestabili e del loro costo: senza, nessun corto su titoli piccoli o nuovi è verificabile.
* 22/12, prova 140: **la 13 regge con l'elenco completo dei titoli**. Sharpe oltre i contanti 1,16 contro 1,17 prima nello sviluppo e 1,04 contro 1,04 nel 2025-2026; lo SPY 0,73 e 0,46 (`ricerca/prova_140/RISULTATI.md`). Il buco dell'elenco cambia il risultato della 13 di +0,10 punti l'anno. Correzione: gli esempi di società «ancora quotate» (ROKU, AVB, QRVO) sono uscite nel 2026; le quotate che mancano davvero sono 1-2 al mese (borse BATS e TXSE fuori dal filtro). Restano Bassi: aggiungere BATS e TXSE al filtro del paper della 13; le barre a volume zero nei dati della 13; la classifica su prezzi rettificati per i dividendi.
* 22/12, revisione della 142: PASS tecnico (i numeri sono veri), ma con un problema Alto: le soglie sono state scelte da chi ha pubblicato la regola dopo aver visto il 2016-2021, quindi solo gli anni dopo e il periodo chiuso dicono qualcosa (2022-2024: Sharpe 1,12 contro 0,34 dello SPY, t 2,13). Il criterio del proprietario non è passato (discesa −48,5% contro −33,7%), quindi il periodo chiuso resta chiuso. **Proposta al proprietario**: aprirlo una volta per la V3, come eccezione (riga 10 di `da_fare_proprietario.md`). Decisione della sessione: per le idee prese da forum o da strategie pubblicate, gli anni prima della pubblicazione contano come già visti.
* 22/12, prova 48 (le idee migliori dei gestori concentrati dai depositi 13F, meno lo SPY): non passa. Ora che il sito della SEC risponde è stata scaricata e calcolata: le 6 varianti rendono fra −4,4% e +1,4% l'anno contro 14,5% dello SPY (2016-2024, `ricerca/prova_048/RISULTATI.md`). Aperto (Medio): nell'archivio della 134 Fiserv 2016-2022 è confuso con Frank's International sotto FI (trappola 51); da controllare la 134, la 139 e la 48 per i simboli riusati.
* 22/12, giro delle idee della sera: sette regole nuove (144 accordi per contanti con i simboli di allora, accanto a SSO; 145 ultima mezz'ora con la gamma delle opzioni; 146 ribilanciamento dei fondi pensione; 147 una quota prima dei raggruppamenti; 148 attivisti nei fondi chiusi; 149 biotecnologie sotto la cassa; 150 elettricità e gas come spia). Sbloccata la fonte dei simboli delle società uscite (13F, OpenFIGI e file «fails to deliver» della SEC): 60,4% degli accordi, appena sopra la soglia del 60%. In calcolo 144, 145 e 146; la 147 aspetta la conferma del broker sull'arrotondamento.
* 22/12, prova 146 (ribilanciamento dei fondi pensione): non passa. La versione fissata fa 16,0% contro 14,6% dello SPY, con discesa −27,6%, ma t 2,96, 2018 e 2022 negativi e tutto il vantaggio in marzo 2020 (`ricerca/prova_146/RISULTATI.md`). Aperto (Medio, domanda di metodo): l'esame può contare più giorni efficaci dei giorni veri, quando i giorni si alternano su e giù (fino a 1,9 volte nella 146). Un tetto ai giorni veri sarebbe più prudente, ma la dispersione simmetrica è una decisione del proprietario dell'8 dicembre: non si cambia senza di lui. Controllo fatto sulla 142: con il tetto la V3 resta a t 4,40 e probabilità 0,986 di battere lo SPY, quindi la proposta non cambia.
* 22/12, periodo chiuso della 142 aperto per decisione del proprietario (eccezione, solo V3, lettura scritta prima): **non regge**. 10,1% l'anno contro 11,1% dello SPY, discesa −34,6% contro −18,8%, 2026 a −12,3%; la scelta dei fondi vale come il caso (51° percentile, nel 2016-2024 era il 100°). Chiusa, nessun ritocco e nessun'altra variante. Lezione: una regola pubblicata si giudica solo sugli anni dopo la pubblicazione; un t da 4,66 sugli anni in cui è stata tarata non diceva niente (`ricerca/prova_142/CHIUSO_2025_2026.md`).
* 22/12, prova 144 (società sotto offerta di acquisto per contanti, con i simboli delle società uscite): non passa. 14,7% l'anno contro 14,4% dello SPY, discesa −37,0% contro −33,7%, t 2,30, 2018 e 2022 negativi; gli accordi da soli fanno 4,2% (`ricerca/prova_144/RISULTATI.md`). Decisioni della sessione: niente varianti nuove (saltare gli accordi più recenti, togliere le società veicolo) dopo aver visto i numeri. La famiglia degli accordi per contanti (66, 70, 77, 144) si chiude. Aperto (Basso): trappola 52, da correggere prima di riusare l'elenco. In calcolo 145, 148 e 149.
