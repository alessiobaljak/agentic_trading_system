# Revisione degli strumenti comuni del forex

## Secondo passaggio (1° gennaio 2027, commit `ad5619c9`)
Verdetto: PASS

Nessun Bloccante e nessun Alto rimasto. Ogni correzione è stata provata di nuovo sui dati; l'apertura del 2025-2026 è stata provata per intero con **dati finti**, rete sostituita e cartella temporanea: niente di vero è stato scaricato. Programmi: `repro/secondo_tabelle.py`, `repro/secondo_apertura.py` e quelli del primo passaggio.

### Cosa regge
| Punto | Prima | Adesso |
|---|---|---|
| **B1** interessi e differenze oltre le tabelle | valori di dicembre 2024 senza avviso | errore; con l'apertura finta valgono i tassi nuovi dal giorno dopo, le differenze dei mesi scritti, `calendario` e `in_dollari` seguono la prova aperta; un'altra prova resta fuori |
| **A4** blocco | `scarica.minuti(…, 2025)` scaricava; «non PASS» valeva sì | otto strade provate, otto fermate, zero richieste alla rete; le righe scritte al contrario valgono no |
| **A1** differenze 2020 (10 mesi veri) | 2,0 volte il vero di giorno, 2,4 di notte | 1,00 e 1,08 |
| **A2** lira (7 mesi veri) | 0,47 di giorno; 25 acquisti a limite finti su 100 | 1,00; 13 finti su 100, e il guadagno medio non è più gonfiato (−29,1 contro −27,5 vero) |
| **A3** acquisti in attesa 16:55-18:00 | finti da 21 a 40 su 100 | regola scritta; senza la regola sarebbero ancora 20-35: va applicata |
| **M1** 16:55-16:59 (vero meno tabella) | +1,0 e +5,4 punti base | +0,0 e +0,3 |
| **M3**, elenco vuoto, conto azzerato, yen 2016 | non visti | l'esame si ferma nei primi due casi e lo scrive nel terzo; yen −0,10% dal 16 febbraio 2016 |

* **Niente di rotto.** Le 51.131 celle vecchie di `differenze.csv` sono tutte uguali, 28.291 nuove, nessuna doppia. Cinque mesi nuovi rifatti dagli scambi: uguali entro lo 0,04%. Nessun valore vuoto fra il 2016 e il 2024 su 48 coppie. Gli altri giorni dei tassi sono identici. `candele_spese.csv` rifatta su tre coppie: uguale; tabella di `README.md` giusta. Test 23 su 23.
* **Segnale a caso e segnale che conosce il futuro**: in giornata +0,25 lordo e −4,02 netto (spesa attesa 4,27); futuro +23,0 netto. Tre notti −1,73 e −9,47 (7,69); futuro +70,7. Punti base.
* **Le 18 prove restano «no».** Fuori dalla lira, di giorno, le spese cambiano solo nel 2020 (−0,75 punti base a giro sulle 28 coppie, −3,0 sulle altre); gli altri otto anni sono uguali, salvo i cinque minuti prima delle 17:00 che ora costano di più, e ogni versione ha almeno uno di quegli anni in perdita. Le prove non sono state ricalcolate.

### Problemi rimasti
Nessuno cambia un numero del 2016-2024. I Medi riguardano la prima apertura e vanno chiusi **prima** di farla; chi rivede quella prova controlli che sia stato fatto.
* **Medio 1. Il controllo dell'orologio non vede il cambio più probabile.** Se la fonte tornasse all'ora legale di New York, com'era fino al 2018, `controlla_ora` passa lo stesso in 5 anni su 6: sbaglia solo nelle 3-4 settimane fra i due cambi, cioè 5,8-7,7% dei minuti spostati di un'ora, sotto la soglia del 10%. Con buchi come quelli del 2023 invece si ferma per errore (domeniche alle 17: 77%). Correzione: guardare solo le domeniche fra i due cambi d'ora e chiedere che aprano tutte alle 17.
* **Medio 2. Un file che manca non si nota.** Tolto dollaro-yen 2025, `chiuso` finisce senza avviso e la coppia ha zero giorni nel 2025. Correzione: alla fine contare i file e fermarsi se ne manca uno.
* **Medio 3. La serie del 2025-2026 non è controllata.** Con `periodo_di_sviluppo=False` 400 giorni su 520 passano. Correzione: confronto con `calendario(prova=N)`.
* **Medio 4. Fine del periodo e lira.** La lira non ha campioni per novembre e dicembre 2026, e i tassi finiscono all'ultimo giorno pubblicato: negli ultimi giorni il calcolo si ferma con un errore (visibile, non un numero falso). Serve scrivere adesso in `VAULT.md` l'ultimo giorno del periodo chiuso.
* **Basso.** Se la fonte ferma una sola valuta, il suo ultimo tasso va avanti senza avviso (`prepara_tabelle.py`, `ffill`). `dati.minuti` e `candele` con una prova aperta ma senza anni si fermano al 2024, `giorni` no. `revisione_passata` non vede un no scritto in un elenco o in una tabella. I programmi di controllo delle prove 1-17 leggono `differenze.csv` senza il mese: non copiarli. Le prove 1-18 si rifanno uguali solo con le tabelle di `27a4f15d`.
* **Non verificabile**, come prima: scarto degli ordini, margine e ricarico dell'intermediario, tassi veri della lira.

---

1° gennaio 2027, backtest-auditor. Commit degli strumenti `27a4f15d` (non cambiati durante la revisione). Programmi dei controlli: `forex/revisioni/repro/strumenti_*.py`.

## Primo passaggio: riepilogo
**Primo passaggio: non passa** (superato dal secondo, qui sopra)

Il motivo è uno solo e riguarda l'**apertura del 2025-2026**: gli interessi della notte restano fermi a dicembre 2024 senza avvisare, e questo file con un sì sbloccherebbe proprio quell'apertura, che si fa una volta sola. **Non riguarda i calcoli sul 2016-2024**: ora, prezzi, interessi, guadagno in dollari ed esame sono giusti, e **nessuna delle 18 prove calcolate è da rifare**. Le prove 19, 20 e 21 si possono calcolare sul 2016-2024 (meglio dopo aver corretto la tabella del 2020).

| Cosa regge | Cosa non regge |
|---|---|
| Ora di Greenwich giusta in ogni anno, anche nelle settimane fra i due cambi d'ora | **Bloccante**: nel 2025-2026 tassi fermi a dicembre 2024, nessun errore |
| Prezzi = prezzo di vendita: 100 minuti su 100 uguali agli scambi, su 10 mesi di 9 coppie | **Alto**: differenze del 2020 doppie del vero fuori da marzo (contro le strategie) |
| Prezzi in linea con i cambi della Banca centrale europea (scarto mediano sotto 5 punti base) su 48 coppie e nove anni | **Alto**: lira turca 2020-2023, differenze da 1,4 a 7 volte più basse del vero (a favore) |
| Interessi: 11 casi a mano su 11 uguali; guadagno in dollari 5 su 5 | **Alto**: ordini d'acquisto in attesa a cavallo delle 17:00, 21-40 eseguiti su 100 sono finti (a favore) |
| Segnale a caso: lordo zero, netto meno le spese; segnale che conosce il futuro: guadagna molto | **Alto**: il blocco si aggira con una chiamata diretta, e un giudizio scritto «non PASS» vale come sì |
| Esame uguale a crypto e azioni sulla stessa serie, o un po' più severo | Medi: chiusura delle 16:55-16:59, buchi del 2023, giorni mancanti nell'esame, leva 5 senza misura della perdita nel giorno |

## Cosa regge
1. **Ora e ora legale** (`scarica.py:48-54`). La domenica apre alle 17:00 di New York e il venerdì chiude alle 16:59 in tutti e nove gli anni, comprese le settimane fra il cambio americano e quello europeo. Dei giorni con un colpo forte fra le 7:30 e le 9:30, 260 su 263 cadono alle 8:30 di New York. Eventi al minuto giusto: sterlina 7 ottobre 2016 (23:07), yen 2-3 gennaio 2019 (22:35), Banca centrale europea 14 giugno 2018 e 21 luglio 2022, Fed del 15 marzo 2017, 20 marzo 2019, 17 marzo 2021, 16 marzo 2022 e 20 marzo 2024 (18:00, tutte fra i due cambi d'ora). Passaggio 2018-2019 pulito. L'ora che manca l'ultima domenica di marzo (19:00-20:00 di New York, dal 2019) è un buco vero e non un orologio in ritardo: il prezzo attraverso il buco si muove come in un'ora intera (0,86 volte, contro 1,02 di un'ora vera tolta apposta).
2. **Prezzo di vendita**. Su 10 mesi di scambi (9 coppie) apertura, massimo, minimo e chiusura sono uguali al prezzo di vendita in 100 minuti su 100; al prezzo medio o d'acquisto in zero. L'etichetta è l'inizio del minuto.
3. **Differenze** (`differenze.csv`). Fuori dal 2020 e dalla lira, in 18 mesi veri (17 mai usati per la tabella), la tabella vale 1,02 volte il vero di giorno e 1,11 di notte (giusta o un po' prudente). L'ora è giusta. Nessun valore a zero o sotto, nessun prezzo rovesciato. Nessuna ora senza dati in tutti gli anni: le celle vuote (le più, 274, su euro-fiorino) prendono la mediana degli altri anni. Anche la riapertura della domenica è giusta (primi 5 minuti: 9,1 punti base veri contro 9,8).
4. **Mediana degli anni: nessun vantaggio dal futuro**. Serve solo ad alzare la spesa: +0,56 punti base nel 2016, +0,38 nel 2017, +0,34 nel 2018, +0,36 nel 2019, zero dopo. Va contro le strategie.
5. **Ore delle notizie per 3**: prudente. Nel minuto delle 8:30 dei giorni più agitati la differenza vera sta quasi sempre sotto la tabella per 3 (euro-dollaro 1,3-1,7 contro 4,0). Eccezione: euro-fiorino, 28,9 contro 23,4. Nei primi dieci secondi la supera in 5 mesi su 28 (per esempio dollaro-yen agosto 2024, 4,8 contro 4,4).
6. **Interessi della notte** (`spese.py:51-56`). 11 casi a mano uguali, nei due versi, con il dollaro davanti e dietro, tripla al mercoledì e al giovedì. Tassi riscaricati dalla fonte: zero giorni diversi. Noti dal giorno dopo l'entrata in vigore.
7. **Guadagno in dollari** (`dati.guadagno`, `in_dollari`). Uguale al conto con 1.000 $ di posizione su coppie con il dollaro dietro, davanti e senza dollaro.
8. **Livello dei prezzi, fonte indipendente**. Contro i cambi della Banca centrale europea delle 14:10 di Francoforte (circa 2.240 giorni per coppia, 48 coppie): scarto mediano fra 0,2 e 4,7 punti base, e molto più grande provando un'ora prima o dopo (prova in più che l'ora è giusta). Un solo giorno strano, 6 maggio 2020 sul dollaro australiano (1,6%), uguale su tutti i suoi incroci: quasi certamente un errore della banca.
9. **Pulizia** (`dati.pulisci`). Toglie 167 minuti su circa 151 milioni: 123 su lira e rand-yen, 3 su sterlina-dollaro del 7 ottobre 2016, circa 20 nella notte del referendum britannico. 102 sono movimenti veri, ma restano i minuti vicini quasi con gli stessi estremi.
10. **Giorni e calendario**. Il confine delle 17:00 di New York è giusto. `calendario()` ha 2.336 giorni, 259-260 l'anno. Fuori dal calendario c'è solo il 25 dicembre, come scritto. Nessuna candela finta: la fonte non scrive i minuti senza scambi. Tutte le serie delle 18 prove hanno esattamente quei giorni.
11. **Esame**. Sulle stesse cinque serie Sharpe identico a quello delle azioni e t uguale su tre; più severo sulle altre due (4,83 contro 5,59 e 5,36 contro 5,71), perché i giorni efficaci non superano quelli veri. Con il conto a settimane delle crypto il t di quelle tre cambia al massimo di 0,1. Lo sconto funziona: la migliore di 48 versioni senza valore supera 0,80 nel 5,5% dei casi (100% senza sconto).
12. **Blocco sulla strada normale**: `dati.minuti`, la riga di comando e `esame` si fermano sul 2025 senza apertura. Sul disco non c'è nessun file del 2025-2026 e `aperture.json` è vuoto.

### Segnale a caso e segnale che conosce il futuro (16 coppie, semi fissi)
| Operazione | Segnale | Lordo (punti base) | Netto | Tolto | Spesa attesa |
|---|---|---|---|---|---|
| In giornata, 9:00-15:00 di Londra | a caso | +0,25 (errore 0,21) | −4,24 | 4,49 | 4,49 |
| | futuro | +27,28 | +22,80 (t 36) | 4,49 | 4,49 |
| Tre notti, 16:00 di New York | a caso | −1,73 (errore 1,07) | −9,96 | 8,23 | 8,18 |
| | futuro | +78,65 | +70,21 (t 27,5) | 8,43 | 8,17 |

Comprare sempre più vendere sempre, diviso due, dà esattamente meno la spesa attesa su ognuna delle 16 coppie.

## Problemi
### Bloccante
**B1. Nel periodo chiuso gli interessi restano fermi a dicembre 2024 e nessuno avvisa.** `tassi.csv` finisce il 27 dicembre 2024 e `spese.notte` (`spese.py:54`) porta avanti l'ultimo tasso: il 10 giugno 2025 e l'8 settembre 2026 dollaro-yen comprato incassa ancora 0,94 punti base a notte, con il dollaro al 4,375% e lo yen allo 0,25%. Nello stesso modo `spese.differenza` usa il 2024 per ogni anno dopo (`spese.py:36`), e `in_dollari("USD", prova)` e `calendario()` finiscono il 31 dicembre 2024 anche per una prova aperta (`dati.py:55, 60`).
* *Quanto sposta*: stima a memoria, da verificare sulla fonte: a fine 2025 la distanza fra dollaro e yen era circa 1,2 punti più piccola, sulla lira circa 9 punti. Con leva 3 sono circa 3,7 punti l'anno su dollaro-yen. A favore di chi compra dollari contro yen e di chi compra lire.
* *Tocca*: l'apertura del 2025-2026 di ogni prova che tiene la notte. In giornata sbaglia solo la differenza fra i prezzi (2024 al posto del vero).
* *Come riprodurlo*: `python3 -m forex.revisioni.repro.strumenti_varie`.
* *Correzione*: un errore quando la data supera l'ultima della tabella; il comando `chiuso NNN` scarica anche tassi e differenze del 2025-2026, con i mesi a campione scelti e scritti **adesso**; `calendario` e `in_dollari` seguono la prova aperta; l'ora del 2025-2026 si ricontrolla con apertura della domenica e chiusura del venerdì prima di calcolare.

### Alti
**A1. Differenze del 2020: un mese di panico vale per tutto l'anno.** Il campione del 2020 è marzo (`scarica.py:21`). In dieci mesi veri da maggio a novembre 2020 la tabella è 2,0 volte il vero di giorno e 2,4 di notte (euro-corona norvegese 9,8 contro 3,5; sterlina-dollaro 1,27 contro 0,63).
* *Verso*: **contro** le strategie. Di giorno +0,95 punti base a giro sulle 28 coppie principali e incroci (giro tipico 2,75) e +3,4 sulle altre 20 (tipico 6,1). Con un giro al giorno a leva 1, per i dieci mesi fuori da marzo e aprile: circa 2% e 7% di troppo nel solo 2020 (stima). Con «nessun anno in perdita» può bocciare una strategia buona.
* *Correzione*: un secondo mese per il 2020, scelto adesso (per esempio agosto, 48 file); marzo solo per marzo e aprile. Gli altri mesi veri del 2020 sono vicini alla mediana degli altri anni.

**A2. Lira turca: spese troppo basse negli anni delle crisi.** Di giorno, vero contro tabella in punti base: agosto 2020 8,6 contro 4,0; novembre 2021 15,0 contro 5,6; dicembre 2021 37,5 contro 5,6 (euro-lira 42,0 contro 6,4); marzo 2022 10,3 contro 4,8; luglio 2023 5,5 contro 4,0. Al contrario nel 2018 il campione è agosto, la crisi: aprile 2018 3,0 contro 19,6.
* *Verso*: **a favore** nel 2020-2023, contro nel 2018. Dopo una discesa brusca l'errore sale a 7-72 punti base, e 25 ordini d'acquisto in attesa su 100 risultano eseguiti senza esserlo.
* *Tocca*: USDTRY ed EURTRY, in ogni tipo di prova. Si somma al tasso ufficiale troppo basso, già scritto in `README.md`.
* *Correzione*: differenze mese per mese per le due coppie, oppure la lira fuori dai gruppi che decidono.

**A3. Ordini d'acquisto in attesa a cavallo delle 17:00 di New York: molti eseguiti sono finti.** Il prezzo d'acquisto ricostruito usa la differenza media dell'ora; quando la differenza si allarga il prezzo di vendita scende da solo e il modello crede che l'acquisto sia sceso. Ordine 10 punti base sotto, valido un'ora, finestra che tocca le 16:55-18:00:
| Coppie | Finti su 100 eseguiti | Guadagno medio nel modello | Vero |
|---|---|---|---|
| Principali e incroci | 21 | −2,7 punti base | −4,7 |
| Altre, senza lira e senza 2020 | 40 | −8,1 | −12,1 |
| Le stesse, nelle altre ore | 0,9 e 1,7 | −2,9 e −8,8 | −2,7 e −8,0 |
* *Verso*: **a favore**, da 2 a 4 punti base a operazione, solo di notte. Di giorno il modello è giusto.
* *Tocca*: acquisti a limite e chiusure a limite di chi ha venduto. Le vendite a limite sono esatte (usano il prezzo di vendita vero).
* *Correzione*: niente acquisti a limite eseguiti fra le 16:55 e le 18:00 di New York, oppure controllo di quelle operazioni sugli scambi veri.

**A4. Il blocco tiene sulla strada normale ma ha due buchi.** (a) `scarica.minuti("EURUSD", 2025)` chiamata da un programma scarica il 2025 senza nessun controllo: il controllo sta solo in `main` (`scarica.py:108`); provato con una rete finta, nessun dato vero scaricato. I file si leggono poi con una lettura diretta. (b) `vault.revisione_passata` (`vault.py:41-44`) accetta come sì le righe del giudizio scritte «non PASS» o «non può essere PASS».
* *Verso*: nessun effetto sui numeri di oggi: nessuna delle due cose è successa.
* *Correzione*: lo stesso controllo dentro `scarica.minuti` e `scarica.differenze` quando l'anno supera il 2024; accettare solo la riga esatta con PASS, con o senza asterischi.

### Medi
* **M1. Ultimi cinque minuti prima delle 17:00.** La tabella usa la media delle 16: alle 16:55-16:59 la differenza vera è più alta di 1,0 punti base (principali e incroci) e 5,4 (altre). A favore di chi entra o esce alla chiusura del giorno (`giorni()["c"]`). Le prove 2 e 4 usano le 11:00 e le 10:00: non toccate.
* **M2. Buchi del 2023 più grandi di come sembrano.** Dal 20 febbraio al 28 luglio manca circa **metà** dei minuti fra le 6 e le 20 di New York, non il 13%. Le ore mancanti cambiano da coppia a coppia e mancano anche negli archivi degli scambi (controllato su rand-yen, maggio 2023). Il 2023 pesa meno per chi opera in quelle ore, e una protezione toccata in un buco non si vede. Il 73% dei minuti mancanti di euro-dollaro si ricostruisce da altre due coppie, con errore entro 0,6 punti base: una seconda fonte che c'è già.
* **M3. L'esame non vede i giorni mancanti.** Una serie con 200 giorni tolti in mezzo passa senza avviso (`esame.py:48`). A favore di chi toglie i giorni fermi. Le 18 prove sono a posto. Correzione: confronto con `calendario()`.
* **M4. Leva fino a 5 e nessuna misura della perdita nel giorno.** La discesa usa solo le 17:00. Movimenti peggiori contro il giorno prima: sterlina-yen −15,6% (24 giugno 2016), dollaro-lira +20,2% (10 agosto 2018) e −16,7% (21 dicembre 2021), dollaro-peso +13,4% (9 novembre 2016). Con leva 5 su una coppia sola il conto perde fra 67% e 100%: l'intermediario chiude prima. Nessuna prova è promettente, quindi oggi non cambia niente; serve prima di un sì.

### Bassi
* **Yen 2016**: il file usa +0,05% fino al 20 settembre 2016 (`prepara_tabelle.py:29`), ma dal 16 febbraio era −0,10%. In tutto 0,09% a favore di chi compra yen. Il commento nel codice dice «fino a gennaio».
* **Base 360 per tutte** e notti del 25 dicembre e del 1° gennaio non contate: incasso e spesa 0,9% più alti del vero (0,07% l'anno su un tasso dell'8%).
* **Differenza usata come filtro**: la prova 12 sceglie le candele con la tabella (`prova_012/motore.py:36`), che contiene anche anni futuri. Effetto piccolo, ma un segnale non deve usarla.
* **Due modi scritti di pagare la differenza** in `README.md`: «metà all'entrata e metà all'uscita» e «chi compra paga `prezzo × (1 + differenza)`». Con prezzi di vendita è giusto il secondo; il primo sposta qualche punto base solo se le due ore sono molto diverse e la regola ha sempre lo stesso verso.
* **Prezzi di vendita vicino alle 17:00**: nei giorni normali scendono di circa 2 punti base solo perché la differenza si allarga. Un segnale misurato lì va fatto sul prezzo medio (la prova 20 lo fa già).
* **Esame con l'elenco delle versioni vuoto**: nessuno sconto e nessun avviso. Un conto azzerato e risalito non viene fermato per questo motivo (ma cade sugli altri).

## Quali prove andrebbero rifatte
**Nessuna delle 18 cambia esito.** Ogni versione ha almeno un anno in perdita diverso dal 2020 e il t più alto è 1,49 (prova 1, versione B), contro 3. Fra le coppie da sole delle prove 9-18 (serie salvate della versione che decide) nessuna perde solo nel 2020 e il t più alto è 1,77 (euro-dollaro, prova 17).
| Errore | Tipo di prova e coppie | Effetto se si rifacesse |
|---|---|---|
| A1, 2020 | tutte, in giornata e di notte, tutte le coppie | 2020 migliore, gli altri otto anni uguali |
| A2, lira | USDTRY ed EURTRY nelle prove 9-18 (nelle prime otto la lira non c'è) | 2020-2023 peggiore, 2018 migliore; dollaro-lira della prova 15 (+0,96% l'anno, t 0,73) resta «no» |
| A3, ordini in attesa | 6, e le altre con acquisti a limite vicino alle 17:00 | peggiori: già in perdita |
| M1, chiusura | chi opera alle 16:55-16:59 | un po' peggiori |
| B1 | nessuna: nessuna è stata aperta | — |

Una prova futura che passa va ricontata con le tabelle corrette prima di essere aperta.

## Checklist
| Punto | Esito | Evidenza |
|---|---|---|
| A. Buchi, doppioni, ore, valori strani | OK; PROBLEMA M2 | `strumenti_ora`, `strumenti_ora2`, `strumenti_domenica_marzo`, `strumenti_prezzi`, `strumenti_bce`; 0 doppioni, 0 candele incoerenti; restano 3.685 punte isolate oltre 0,4%, quasi tutte su lira, rand-yen e corona norvegese nel 2020 |
| A. Costo della notte presente e allineato | OK sul 2016-2024; PROBLEMA B1 dopo | `strumenti_varie`; tassi riscaricati uguali |
| A. Periodi dichiarati | OK | 2016-2024 ovunque, nessun file dopo |
| B. Futuro negli indicatori | OK | candela nota alla fine; la pulizia guarda 5 minuti avanti ma tocca 167 minuti; tassi spostati di un giorno; mediana degli anni solo sulle spese |
| B. Scale di tempo | OK | `candele` etichetta l'inizio; il giorno finisce alle 17:00 di New York |
| B. Protezione e obiettivo nello stesso minuto | OK come regola scritta | `README.md`, scelte fisse; il codice di ogni prova non è stato rivisto qui |
| C. Spese | OK di giorno; PROBLEMI A1, A2, A3, M1 | `strumenti_mesi`, `strumenti_esecuzione`, `strumenti_diff_minuti`, `strumenti_domenica`, `strumenti_fine` |
| C. Scarto degli ordini, margine e ricarico dell'intermediario | NON VERIFICABILE | stime dichiarate; si misurano nel paper |
| C. Leva e chiusura forzata | PROBLEMA M4 | nessuna funzione la misura |
| C. Passi e minimi degli ordini | non applicabile oggi | conto finto da 10.000 $, nessun intermediario scelto |
| D. Misure | OK; PROBLEMA M3 | 260 giorni l'anno; concentrazione e clima di mercato li riporta ogni prova |
| E. Conto delle versioni ed esame | OK | `strumenti_esame` |
| E. Sensibilità dei parametri | non applicabile | nessuna strategia in esame |
| F. Rifacimento | OK | tassi uguali alla fonte; minuti uguali agli scambi; `pytest forex` 18 su 18 |
| F. Stesso calcolo in paper e demo | non applicabile | il paper non c'è ancora |
| Periodo chiuso | PROBLEMI B1 e A4 | `strumenti_vault` |

**Non verificabile**: i tassi veri fuori dai confini di Turchia (già scritto in `README.md`) e, a memoria, il tasso effettivo ungherese fra ottobre 2022 e settembre 2023 (circa 18% contro 13% ufficiale) e quello di Singapore nel 2023-2024 (circa un punto sotto la stima). Contano solo per chi guadagna dagli interessi di quelle valute.

## Problemi tornati da revisioni precedenti
Nessuno. La correzione sugli ordini a limite (`2027-01-01-ordini-a-limite.md`) è giusta di giorno: sugli scambi veri di principali e incroci il modello ritrova 93-98 eseguiti su 100 e di solito ne inventa 1-2. Di notte vale A3.

## Segnalazioni per live-path-reviewer
Nessuna: non c'è ancora codice che manda ordini.

## Decisioni
Per il proprietario: nessuna. Per la sessione principale: se tenere la lira nei gruppi che decidono; quale secondo mese usare per il 2020; quali mesi a campione per il 2025-2026, da scrivere prima di scaricarli.

## Domande aperte
1. Il margine di 0,75% l'anno e lo scarto di 0,002% sono quelli dell'intermediario che si userà? Si sa solo nel paper.
2. Con quale garanzia minima chiuderebbe le posizioni, e quindi quale leva è possibile su ogni coppia?

## Cosa serve per il sì
B1 e A4 corretti con un test ciascuno, e un secondo passaggio breve del revisore su quei punti. A1, A2 e A3 vanno corretti prima che una prova possa passare con il loro aiuto, ma non fermano i calcoli.
