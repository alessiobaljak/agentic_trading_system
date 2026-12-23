# Revisione 23 dicembre 2026: il giro del secondo conto demo passa dalla sessione alla macchina

## Riepilogo e verdetto
**REQUEST CHANGES.** Nessun Bloccante, quattro Alti, quattro Medi, sei Bassi.

La parte che manda gli ordini regge: in nessuna prova sono partiti due ordini per lo stesso giorno e simbolo, e non c'è nessuna strada verso il
conto con soldi veri. Non reggono quattro cose intorno:
1. gli allarmi dicono «tutto bene» quando l'ordine non è partito;
2. gli allarmi non partono proprio nei guasti più seri;
3. uno stato vecchio si usa senza che nessuno se ne accorga;
4. la pagina torna ai dati fermi al giorno del passaggio.

Sono correzioni piccole, tutte fuori da `esegui.py`.

## Oggetto
* Copia di lavoro sopra il branch `claude/brave-albattani-1b12fv`, non salvata. Il salvataggio di partenza non è annotato: la storia non si legge.
* File: `stock/demo2/macchina/*` (nuovi), `stock/servizio/lista_comandi_stock.example`, `dashboard/app/components/stock/SecondoDemo.tsx`.
* Letti e non cambiati: `stock/demo2/esegui.py`, `stock/demo2/giro.sh`, `stock/demo2_dashboard.py`, `stock/servizio/`.
* Invarianti coinvolti: solo conto demo; un ordine per giorno e simbolo; stato salvato prima dell'ordine; conto riconosciuto dall'impronta;
  interruttore `FERMO`; un solo programma alla volta sul conto.

## Cosa è stato eseguito
* `python3 -m pytest stock/demo2 stock/servizio stock/test_demo2_dashboard.py -q`: **137 passed**.
* Sonde del revisore (16 scenari con esito letto a mano), con l'Alpaca finto di `test_esegui.py` più il rifiuto degli identificativi ripetuti e la chiusura alle 13:00:
  `/tmp/claude-0/s/783908924507/scratchpad/rev_macchina/sonde.py`. Le lettere A-N qui sotto sono le sue.
* L'installatore vero, con le cartelle di sistema spostate in una macchina finta e `systemctl` e `pip` finti: `prova_installatore.py`.
* La copia isolata dei 40 file, con i sei scarichi pubblici veri (senza chiavi, niente Alpaca), i pesi e la pagina: `isolata.py`.
* Il giro interrotto dal tempo massimo: `ucciso.py`. La scelta dei dati nella pagina: `pagina.mjs`.
* `systemd-analyze calendar` e `verify`, versione 255.

**Non eseguito**: il servizio sotto systemd vero (utente temporaneo, cambio di proprietà dei file, passaggio delle chiavi); la scrittura su
Firebase; il controllo dei tipi della dashboard (le sue librerie non si leggono da qui); gli scarichi dalla macchina Hetzner.

## Cosa regge
* **Solo conto demo.** Indirizzo fisso e controllato (`esegui.py:127-145`), rimandi mai seguiti (`:156, 160, 169, 181`), chiave dei soldi veri rifiutata
  (`avvia.py:57`), altro indirizzo rifiutato (`avvia.py:52`), niente proxy (`avvia.py:72`). Un altro conto viene rifiutato dall'impronta (sonda G).
* **Le chiavi vanno solo ad Alpaca.** Stanno nella sola sessione del cliente (`avvia.py:71-74`). Yahoo e Cboe usano richieste separate
  (`aggiorna.py:271, 299`), l'indice dell'incertezza usa `curl` (`:311`). Schermo, `ultimo_giro.json` e allarme passano da `oscura` (`avvia.py:134, 153`).
* **Mai due ordini per giorno e simbolo.**

| Scenario | Esito nella prova |
|---|---|
| due orari del timer | il secondo dice «gia_fatto» |
| risposta persa dopo l'ordine | nessun secondo ordine, parti giuste al giro dopo |
| sessione e macchina nello stesso istante (C) | il secondo ordine è rifiutato da Alpaca, alle 15:43 le parti tornano giuste |
| SPY eseguito e risposta dell'IEF persa (N) | nessun doppione, parti giuste |
| giro interrotto dopo un ordine, come per un riavvio (D) | si chiude al giro dopo grazie a `in_volo` |

  Nel caso C conta che Alpaca rifiuti un identificativo già usato: qui è simulato, non verificato sul conto.
* **Ordine in volo al passaggio (D)**, se lo stato copiato è l'ultimo. Già eseguito: si chiude e le parti tornano. Mai arrivato: si rimanda
  con l'identificativo del giorno. Ancora aperto: giro bloccato, con allarme.
* **Giorni e orari (H).** Il 24 dicembre alle 12:33 ordina, alle 12:43 «gia_fatto», alle 15:33 non fa niente; nelle feste non fa niente. Ora legale giusta:
  12 marzo 2027 alle 20:33 UTC, 15 marzo alle 19:33 UTC.
* **Copia isolata completa.** I 40 file bastano per scarichi, pesi e pagina: nessun file aperto fuori dalla copia, nessun file scritto, 176 MB di
  memoria (limite 700; senza la libreria di Firebase, che qui non c'è).
* **Installatore.** Senza `FERMO` al primo passaggio si rifiuta. Un codice che non si importa lascia quello vecchio. Stato con permessi 600. Non accende
  niente. Non tocca il primo servizio né le crypto. Il primo servizio non cancella l'allarme del secondo (`servizio_azioni.py:255, 267, 305`).
* **Pagina.** Senza dati su Firebase usa quelli salvati; elenchi vuoti e valori nulli tornano a posto; la 13 resta quella del file.

## Checklist A-F (adattata alle azioni)
### A. Limiti e interruttori
* OK: leva, tetto per ordine e finestra restano in `esegui.py`, invariato. `hard_limits.py` e Firestore: NON APPLICABILE.
* OK: `FERMO` nella cartella dello stato ferma gli ordini, anche senza Firebase (`esegui.py:812, 888`; test e sonda I). Blocca anche le vendite: già nel backlog.
### B. Ordini
* OK: quantità, minimo di 1 dollaro, identificativo unico, niente corti: programma approvato, invariato.
* PROBLEMA: un ordine rifiutato o non mandato passa per giro riuscito (Alto 1).
* Stop per posizione: NON APPLICABILE, strategie a portafoglio; decisione già registrata.
### C. Stato e resilienza
* PROBLEMA: lo stato non viene mai confrontato con la posizione vera (Alto 3).
* PROBLEMA: allarmi persi (Alto 2); tempo massimo più corto delle attese possibili (Alto 2, caso c).
* OK: due giri insieme impediti (`avvia.py:143-148`); una scrittura su Firebase fallita non perde il giro.
### D. Separazione
* OK, vedi «Cosa regge».
### E. Segreti
* OK nel codice. La chiave Firebase può scrivere in tutto il database, come già accettato per il primo servizio; il limite è nel codice
  (`avvia.py:113`). Regole pubblicate su Firebase: da confermare con il proprietario.
### F. Test
* PROBLEMA: nessun test copre i quattro Alti.

## Problemi

### Alto 1. Il giro risulta «fatto», e l'allarme si spegne, anche quando l'ordine non è partito
* Dove: `avvia.py:95-96` e `:167-168`. `esegui.py:918-919` segna il giorno come fatto se non ci sono blocchi **di tutto il giro**: i blocchi di
  un solo simbolo e gli ordini rifiutati non contano.
* Prove (sonda E; serviva vendere 27,43 SPY):

| Guasto alle 15:33 | Esito scritto | Allarme | Alle 15:43, a guasto passato |
|---|---|---|---|
| prezzo dello SPY vecchio di oltre 10 minuti | fatto | cancellato | «gia_fatto», nessun ordine |
| ordine rifiutato da Alpaca | fatto | cancellato | «gia_fatto», nessun ordine |
| posizione cambiata durante il giro | fatto | cancellato | «gia_fatto», nessun ordine |
| tutte le fonti giù | fatto | cancellato | «gia_fatto», nessun ordine |

* Perché conta: nella sessione qualcuno leggeva l'uscita del giro, sulla macchina no. L'indice dell'incertezza ha già risposto 403 all'ambiente della
  sessione (`stock/STATO.md:191`): se lo fa anche con la macchina, la 56 resta ferma per sempre senza un allarme. Oggi alle 12:28 UTC Yahoo aveva la
  chiusura del 22 dicembre ancora vuota: se succede all'ora del giro, 88 e 96 si fermano e non si riprova.
* Correzione: dopo il giro, `un_giro` guarda le righe. Un «nessun ordine» diverso da «posizione gia' giusta», uno stato finale diverso da «filled»,
  oppure «ferma» nella colonna dei pesi danno un esito nuovo, per esempio «fatto_in_parte», con l'allarme e il motivo. «gia_fatto» non deve
  cancellare quell'allarme. Correggere anche i testi: alle 15:43 si riprova solo se il giro è stato bloccato per intero o si è interrotto. Un test per ogni riga della tabella.

### Alto 2. L'allarme non parte proprio nei guasti più seri
* **a) Stato illeggibile o pagina che non si calcola**: `avvia.py:169-174`. Allarme e pagina partono insieme, e `pagina()` si calcola prima. Con uno
  `stato.json` rotto il giro dà errore, la pagina legge lo stesso file e cade, e su Firebase non arriva niente (sonda L: uscita 4, nessuna scrittura).
  Lo stesso con un file di proprietà sbagliata.
* **b) Disco pieno**: `avvia.py:155-160`. Il giro si ferma bene, senza ordini. Poi anche `ultimo_giro.json` non si scrive e il programma esce prima di
  Firebase (sonda F: uscita 3, nessun allarme).
* **c) Tempo massimo**: `trading-stock-demo2.service:20` dà 420 secondi. Le sole attese previste per gli scarichi arrivano a 480 (tre volte Yahoo e due
  volte Cboe da 60, più 180 per l'incertezza; `aggiorna.py:271, 299, 311`). Allo scadere systemd uccide il programma: nessun esito, nessun allarme (`ucciso.py`).
* **d) Giro mancato**: macchina spenta all'orario, timer non acceso, chiavi non lette, librerie rotte. Il giorno dopo il giro è «fatto» e l'allarme è
  cancellato (sonda H: lunedì 28 dicembre saltato, che è il giorno in cui la 88 compra). `battito` ed `esito` si scrivono ma nessuna pagina li legge.
* Correzione:
  1. scrivere l'allarme per primo e da solo, poi la pagina, ognuno con il suo controllo degli errori; `ultimo_giro.json` non deve fermare Firebase;
  2. a ogni giro, anche fuori finestra, controllare che il giorno di borsa prima (`E.giorno_prima`) sia in `giri`, partendo dal primo giorno sulla
     macchina; se manca, allarme «ieri nessun giro»;
  3. nel servizio, `OnFailure=` con una piccola unità che scrive l'allarme; copre anche chiavi non lette e tempo scaduto;
  4. `TimeoutStartSec` a circa 570 secondi, sotto i 600 fra un orario e l'altro;
  5. nella pagina, un avviso quando `prossimo_giro` è già passato.

### Alto 3. Uno stato vecchio si usa senza che nessuno se ne accorga
* Dove: `installa_demo2.sh:20` e `:57`; `avvia.py:81-97` non confronta mai le parti con il conto.
* Tre strade, provate con l'installatore vero su una macchina finta:
  1. **Secondo passaggio.** Dopo un ritorno alla sessione, `stato.json` resta sulla macchina. L'installatore non copia quello nuovo e non lo dice:
     macchina ferma al 22 dicembre, repository al 15 gennaio.
  2. **`FERMO` non guardato.** Se lo stato c'è già, l'installatore finisce bene anche senza `FERMO`, cioè con il giro della sessione acceso.
  3. **Stato perso sulla macchina.** Se `stato.json` è vuoto o cancellato, rilanciare l'installatore rimette quello del giorno del passaggio e
     **sovrascrive il giornale più nuovo** (nella prova sparite due righe).
* Effetto (sonde A e B). Con uno stato vecchio di un giro il programma dice «fatto», allarme spento. La 50, uscita il 23 dicembre, risulta 10.832 $ invece di
  9.932 $, e le cinque parti 52.496 $ invece di 51.600 $: 896 $ di guadagno mai avvenuto. Se lo stesso giorno ha già ordinato la sessione, la macchina crede di avere
  82,08 SPY con 54,65 veri. Gli ordini si calcolano sui valori sbagliati.
* Correzione:
  1. in `un_giro`, prima del giro: per ogni simbolo la somma delle quote delle parti deve essere la posizione di `/v2/positions` (tolleranza 0,001); se
     c'è un ordine in volo si salta quel simbolo. Se non torna: nessun ordine, esito «bloccato», allarme. Oggi la somma torna esatta: 82,0771 e 82,0771;
  2. l'installatore controlla `FERMO` sempre;
  3. se macchina e repository hanno stati con l'ultimo giro diverso, lo dice; se quello del repository è più nuovo si ferma e spiega cosa fare;
  4. se sulla macchina c'è un giornale ma manca lo stato, si ferma: non copia e non sovrascrive.

### Alto 4. La pagina torna ai dati fermi al giorno del passaggio
* Dove: `SecondoDemo.tsx:169`. Sceglie i dati con `aggiornato` più recente, che è l'ora in cui il file è stato **scritto**, non il giorno del giro
  (`demo2_dashboard.py:330`).
* Scenario: la 13 vive solo in `demo2.json`, quindi la sessione deve continuare a rifarlo (oggi alle 07:16 di New York). Dopo il passaggio lo rifà con
  lo stato del repository, fermo al passaggio, ma con un'ora più nuova delle 15:43 della macchina. La pagina mostra parti e ordini vecchi fino
  alle 12:33 del giorno di borsa dopo, e per tutto il fine settimana. Provato: macchina con il giro del 29 dicembre, file rifatto il 30, la
  pagina sceglie il file con il giro del 23.
* Correzione: confrontare `ultimo_giro`, e a pari giorno preferire la macchina. Un test o una prova con questo caso.

### Medio 1. Il giro di prova non prova quello che può andare storto
* Dove: `INSTALLARE.md:16-17`, `avvia.py:86-88`. Fuori orario il programma legge solo l'orologio. Con le chiavi del **primo** conto demo dice
  «fuori_finestra» e uscita 0 (sonda G): lo si scopre alle 15:33, con il giorno perso. Yahoo, Cboe e l'incertezza non vengono mai provati dalla macchina, e
  `curl`, che serve alla 56, non è controllato dall'installatore. `--prova` esiste ma non c'è un comando per lanciarlo con le chiavi di systemd.
* Correzione: anche fuori finestra leggere il conto e confrontare l'impronta; aggiungere un servizio di sola prova con `--prova` e il suo comando nella
  guida; controllare `curl`.

### Medio 2. Librerie senza versione fissa, aggiornate sul posto
* Dove: `installa_demo2.sh:39-41`. Le librerie si aggiornano **prima** del controllo, nella stessa cartella usata dal codice in funzione: se il nuovo
  non parte, resta il codice vecchio con le librerie nuove. `INSTALLARE.md:35-36` promette il contrario. Il controllo importa soltanto, non calcola.
* Caso già visibile: `esegui.py:220` dà oggi l'avviso «will raise an error in the future» di numpy 2.5.3. Quando diventerà un errore, `calendario`
  farà cadere tutto il giro. `PYTHONWARNINGS=ignore` nasconde l'avviso.
* Correzione: versioni esatte, quelle dei test; cartella delle librerie nuova a ogni aggiornamento, scambiata insieme al codice; nel controllo anche un calcolo dei pesi e della pagina.

### Medio 3. Il ritorno indietro non si può fare con i passi scritti
* Dove: `INSTALLARE.md:45-47`, `lista_comandi_stock.example:8-12`. Stato e giornale stanno in `/var/lib/private`, leggibile solo da root. La cassetta delle
  richieste esegue i comandi dell'area con un utente separato, mai root (`scripts/ops_agent.py:687, 701-708`): i tre comandi che leggono i file
  del secondo demo falliscono, e `journalctl` può non mostrare niente. In più il giornale uscirebbe tagliato a 40 righe.
* Correzione: scrivere i comandi del proprietario, con sudo, per portare fuori i due file interi e per togliere lo stato dalla macchina prima di un
  nuovo passaggio. Per la cassetta, far leggere una copia in una cartella leggibile, senza segreti.

### Medio 4. Una riga del giornale si perde (programma già approvato, per il backlog)
* Dove: `esegui.py:901-904, 921-926`. Se SPY è eseguito e poi cade l'ordine dell'IEF, la vendita di SPY non entra mai nel giornale né negli «Ultimi
  ordini» (sonda N: resta solo «gia' mandato oggi»). Parti e posizione sono giuste. Non blocca questo passaggio.

### Bassi
1. `avvia.py:155-157, 170`: i giri fuori finestra sovrascrivono l'esito vero in `ultimo_giro.json` e su Firebase. Tenere a parte l'ultimo esito in finestra.
2. `installa_demo2.sh:47-53`: con un invio a vuoto salva un file di chiavi vuote e non le chiede più. Controllare la forma prima di salvare e scrivere
   come rimetterle.
3. `avvia.py:57`: si rifiuta solo «AK»; più sicuro accettare solo «PK».
4. `avvia.py:158`: in `--prova` una risposta 401 di Alpaca esce come errore non gestito. Nessuna chiave a schermo, solo poco chiaro.
5. L'installatore copia la cartella com'è: scrivere sulla macchina e nel log quale salvataggio del repository gira.
6. Testi: `stock/demo2/README.md` dice che il 24 dicembre il giro salta; `SecondoDemo.tsx:199` e le prossime mosse dicono sempre «15:40»;
   `pacchetto.py:5` nomina `installa.sh`; `INSTALLARE.md:17` deve chiedere anche «nessuna riga ERRORE».

## Invarianti modificati
Nessuno in `esegui.py`. Cambiano tre cose intorno:
* il giro si fa anche nei giorni con chiusura alle 13:00 (prima saltava);
* c'è un secondo tentativo dopo 10 minuti, solo per giri bloccati per intero o interrotti;
* lo stato che vale passa dal repository a `/var/lib/trading-stock-demo2`.

Invariante da aggiungere: **somma delle parti = posizione vera**, prima di ogni ordine (Alto 3).

## Decisioni per Alessio
1. Il sì al passaggio e all'accensione, dopo le correzioni e il ricontrollo.
2. Il primo giro della macchina potrebbe cadere in un giorno corto (24 dicembre, 12:33 di New York, 18:33 in Svizzera). Va bene, o si parte lunedì 28?
   Finché non si passa, il 24 il giro della sessione salta, come già scritto.
3. Resta aperta quella di prima: `FERMO` blocca anche le vendite e non c'è un comando che venda tutto.

## Domande aperte
1. Dalla macchina Hetzner rispondono Yahoo, Cboe e l'indice dell'incertezza? Il primo servizio usa già Yahoo e la stessa Cboe per il VIX; l'incertezza no.
2. Alpaca rifiuta un identificativo già usato anche se l'ordine di prima è chiuso? Il programma lo cerca comunque prima di ordinare: serve solo per
   due invii nello stesso istante.
3. L'utente delle richieste delle azioni sulla macchina esiste già, e che cosa può leggere?
4. Quali regole di Firebase sono pubblicate per `/azioni`? Nel file del repository gli utenti sono ancora segnaposto.

---

# Ricontrollo del 23 dicembre 2026, dopo le correzioni

## Riepilogo e verdetto
**APPROVE.** I quattro Alti sono chiusi, provati uno per uno. Nessun Bloccante e nessun Alto nuovo. Restano tre Medi nuovi e sei Bassi. Due dei Medi
conviene chiuderli prima del passaggio, perché si incontrano subito: la prova di installazione che dice «PROBLEMI» anche a impianto sano, e
l'avviso falso in pagina già da stasera.

L'APPROVE vale per il codice. Il sì al passaggio e all'accensione resta del proprietario.

## Cosa è stato eseguito
* `python3 -B -m pytest stock/demo2 stock/servizio stock/test_demo2_dashboard.py -q`: **151 passed**.
* Le sonde di prima sul codice nuovo più cinque nuove (`sonde2.py`, 23 scenari, esito letto a mano).
* L'installatore nuovo nella cartella temporanea, con Python 3.12.3, le librerie vere di `librerie.txt`, `systemctl` finto e utente root (`prova_installatore2.py`).
  La prova della sessione principale, che scrive in `/etc`, `/opt` e `/var`, non è stata rilanciata.
* `--prova` con le fonti pubbliche vere delle 07:41 di New York e il conto finto (`prova_adesso.py`). Le funzioni della pagina (`pagina2.mjs`).
* Tutto in `/tmp/claude-0/s/783908924507/scratchpad/rev_macchina/`.

**Non eseguito**: systemd vero (utente fisso, passaggio delle chiavi, `OnFailure`, tempo massimo), scrittura vera su Firebase, controllo dei tipi della dashboard.

## Le correzioni, una per una
| Punto | Esito | Prova |
|---|---|---|
| Alto 1, ordine non partito | chiuso | prezzo vecchio, rifiuto, posizione cambiata, fonti giù: allarme, che resta alle 15:43 e il giorno dopo; se alle 15:43 il dato è tornato, l'ordine parte e l'allarme si spegne |
| Alto 2a, stato rotto | chiuso | allarme scritto anche se la pagina cade |
| Alto 2b, disco pieno | chiuso | l'allarme è la prima scrittura, nessun ordine |
| Alto 2c, tempo massimo | chiuso nel codice | 570 secondi e `OnFailure`; da provare sulla macchina |
| Alto 2d, giro mancato | chiuso | saltato il 28: allarme dalle 12:33 del 29, spento il 30 |
| Alto 3, stato vecchio | chiuso | stato vecchio di un giro e giro già fatto dalla sessione: nessun ordine, allarme con le due cifre. L'installatore si ferma senza `FERMO`, con il repository più nuovo, con il giornale senza stato e con lo stato rotto |
| Alto 4, pagina | chiuso | file rifatto il 30 con lo stato del 23: vince la macchina con il giro del 29; tornati alla sessione, vince il file |
| Medio 1, prova di installazione | chiuso in parte | conto sbagliato e fonti giù si vedono; resta il Medio nuovo 1 |
| Medio 2, librerie | chiuso | versioni esatte senza conflitti, cartella nuova ogni volta; un codice che si importa ma calcola male lascia in uso la versione di prima |
| Medio 3, ritorno indietro | chiuso | stato leggibile, passi scritti |
| Medio 4 | nel backlog | va bene così |

## Le tre cose chieste
* **Calcolo a secco prima dell'ordine: regge.** Non scrive niente e non manda niente. Lo stesso giro alle 15:33 (due passaggi) e alle 15:43 (uno) dà gli
  stessi ordini e lo stesso stato. Subito prima dell'ordine vero orologio, posizione e interruttore si rileggono come prima.
* **Tempo massimo con due passaggi: regge.** I dati si scaricano una volta sola. Il primo giro finisce o viene ucciso entro le 15:42:35, prima del secondo.
  Caso peggiore al secondo orario: 480 secondi di scarichi più due attese da 60 superano i 570. Il giro può essere ucciso dopo un ordine, ma
  l'ordine è già salvato come «in volo»: si chiude il giorno dopo, con allarme.
* **Utente fisso: regge alla lettura, non eseguito sotto systemd.** Senza privilegi e senza accesso alla cartella delle chiavi, che passano solo da systemd. Lo stato leggibile non contiene segreti.
  L'utente della cassetta delle richieste deve essere **un altro**: con lo stesso utente i suoi comandi potrebbero riscrivere lo stato.

## Problemi nuovi
### Medio 1. La prova di installazione dice «PROBLEMI» anche quando va tutto bene
* Dove: `avvia.py:222-234`, `INSTALLARE.md:21-24`, `installa_demo2.sh:93`.
* Provato oggi alle 07:41 di New York: «PROVA, PROBLEMI: ferme per un dato mancante: 96; 88», perché Yahoo aveva ancora vuota la chiusura di ieri. La sera,
  subito dopo il giro del giorno, può succedere lo stesso: servono la chiusura appena fatta e il dato della Cboe di quel giorno.
* Effetto: la guida dice di installare a giro finito e di non accendere con «PROBLEMI». Il proprietario si ferma senza motivo.
* Correzione: tenere «PROBLEMI» per conto, quote e fonti non raggiunte. Un dato di ieri non ancora uscito diventa una nota: «riprova fra le 10:00
  e le 15:30 di New York».

### Medio 2. L'avviso «il giro non risulta» esce anche con il giro fatto dalla sessione
* Dove: `SecondoDemo.tsx`, `giroSaltato`. Il file di oggi ha come prossimo giro il 23 dicembre: dalle 16:15 di New York la pagina dirà che il
  giro di oggi non risulta, finché la sessione non rifà e salva `demo2.json`. Oggi il file porta l'ora 07:16, cioè è stato rifatto di mattina.
* Correzione: mostrare l'avviso solo se i dati vengono dalla macchina (`dati.dove === 'macchina'`), oppure rifare il file subito dopo ogni giro.

### Medio 3. Se le quote non tornano, manca una strada scritta per ripartire
* Dove: `avvia.py:94-108`, `INSTALLARE.md`, sezione «Fermare».
* Due modi per arrivarci. Il proprietario vende dalla pagina di Alpaca, che è l'unico modo scritto per vendere tutto. Oppure la vendita di tutta la posizione
  si esegue in parte e poi si annulla (sonda P: 32,08 SPY sul conto, parti a zero): prima il giro dopo vendeva il resto, ora il controllo
  blocca ogni giorno, IEF compreso.
* È un blocco sicuro e con allarme, ma la sessione non può correggere lo stato sulla macchina. Il secondo caso è raro.
* Correzione: scrivere i passi per rimettere in pari lo stato; e se le parti sono a zero con quote rimaste dopo un ordine del programma, lasciar vendere il resto.

### Bassi
1. Dopo una risposta persa, alle 15:43 parti e posizione sono giuste ma l'esito è «fatto in parte: ordine gia' mandato oggi», con allarme fino al giorno dopo (sonde C e N).
2. Un errore di rete **fuori orario** vale come un giro in orario andato male (`avvia.py:275`): l'allarme resta fino al giro riuscito dopo (sonda R). In un giorno
   corto, fino al giorno di borsa dopo.
3. `--prova` non dice se `FERMO` è presente sulla macchina (sonda T): «TUTTO A POSTO», e poi nessun ordine.
4. `trading-stock-demo2-allarme.service` usa le stesse librerie e lo stesso codice del giro: se sono quelle a rompersi, cade anche l'allarme. Resta l'avviso
   della pagina. Il commento in testa promette di più.
5. Tornando alla sessione, l'ultimo allarme resta su Firebase e la pagina continua a mostrarlo. Aggiungere un passo per cancellarlo.
6. `avvia.py:70` rifiuta ancora solo «AK»; l'installatore ora chiede «PK». Restano i testi «15:40» della pagina.

## Invarianti
* Nuovo: prima di ogni ordine il conto è quello del primo giro e la somma delle parti è la posizione vera, con tolleranza di 0,001 quote (`avvia.py:94-108`).
* Nuovo: al primo orario non si ordina se manca un dato (`avvia.py:153-157`).
* Nessuno cambiato in `esegui.py`.

## Da fare sulla macchina prima di accendere
1. La prova di installazione, nelle ore di borsa.
2. `sudo systemctl start trading-stock-demo2-allarme.service`: l'allarme deve comparire in dashboard. È l'unico modo per provare la chiave di Firebase e
   la catena degli allarmi prima del primo giro vero. Si spegne da solo al giro dopo, se va bene.

## Domande aperte
1. L'indice dell'incertezza risponde alla macchina? Lo dice la prova di installazione.
2. Con quale utente gira la cassetta delle richieste delle azioni? Deve essere diverso da `azioni-demo2`.
3. Quali regole di Firebase sono pubblicate per `/azioni`?

**Ultimo controllo, 23 dicembre: APPROVE.** Percorso degli ordini identico alla copia approvata (cambiano solo `ATTESE` e `prova_a_schermo` in `avvia.py`; installatore, servizi, librerie e gli altri file dell'elenco uguali); i tre Medi nuovi sono chiusi; 151 test e 34 scenari del revisore passati; fonte giù, calcolo rotto e `FERMO` danno «PROVA, PROBLEMI».
Bassi rimasti: `--prova` dice «TUTTO A POSTO» anche con Yahoo o la Cboe fermi da 20 giorni (la nota andrebbe limitata a un giorno di borsa); in «Ripassare alla macchina» mancano la prova e la riaccensione del timer, che per ora ricorda solo l'installatore.

---

# Chiusura della 56 (23 dicembre 2026, copia di lavoro sopra la versione 42a377d40)

## Verdetto
**APPROVE** per il codice degli ordini. Nessun Bloccante, nessun Alto. Un Medio, nella pagina, da chiudere prima del salvataggio: basta un comando.
Il «Togli la 56» del proprietario è riferito dalla sessione principale; da qui non si può controllare.

## Cosa è stato eseguito
* Il file di riferimento `esegui_prima.py` è identico, byte per byte, alla copia che avevo approvato. Dei file che vanno sulla macchina cambiano solo
  `esegui.py`, `demo2_dashboard.py` e `singole_leva2.csv`; `avvia.py` ha solo il cambio già approvato all'ultimo controllo.
* `python3 -B -m pytest stock/demo2 stock/servizio stock/test_demo2_dashboard.py -q`: **158 passed**.
* Vecchio contro nuovo, caricati insieme (`sonde4.py`, `sonde5.py`): 600 giri con parti, prezzi, pesi e fonti estratti a sorte, e 504 calcoli dei pesi,
  ogni giorno di borsa dal 21 dicembre al 12 marzo 2027 con ogni fonte mancante a turno. Dati finti.
* Il giro della macchina con lo stato vero del 22 dicembre, i pesi della 20 e della 50 calcolati davvero e SPY a 727 $.
* L'installatore rilanciato sulla macchina finta che aveva già stato, chiavi e codice approvato (`aggiorna_installato.py`). La pagina (`pagina3.mjs`).
* Cartella: `/tmp/claude-0/s/783908924507/scratchpad/rev_macchina/`.

**Non eseguito**: niente sulla macchina vera né sul conto; controllo dei tipi della dashboard; il ricalcolo dei numeri della prova 118 (le righe nuove del csv
coincidono con quelle scritte nel README, le vecchie non sono cambiate).

## I criteri
1. **Vende solo la 56: OK.** Un ordine, «sell 27,4287 SPY»: 27,3590 della 56 e 0,0697 del solito ritocco della leva di 20 e 50. Dopo: 20 e 50 con 27,3242
   quote, 56 a zero con 9.932,35 $ fermi, 88 e 96 uguali. Somma delle parti e posizione: 54,6484.
2. **Mai un riacquisto: OK.** Peso zero prima di guardare fonti o stato (`esegui.py`, `prova` dentro `quote_strategie`). In tutti i casi provati la 56
   resta a zero, anche se lo stato vecchio la voleva dentro.
3. **Fonti: OK.** L'incertezza e il VIX di Yahoo non si scaricano più; si scaricano SPY, IEF, VIX9D e VIX. Per le altre quattro gli stessi fermi di prima, con gli stessi motivi.
4. **Guasti: OK**, con il Basso 1.

| Caso | Alle 15:43 | Giorno dopo |
|---|---|---|
| risposta persa | nessun secondo ordine, parti giuste | niente da fare |
| eseguita in parte, finita dopo i 60 secondi | «gia_fatto», allarme | si chiude, parti giuste, nessun ordine |
| eseguita in parte e annullata (10 su 27) | «gia_fatto», allarme | vende le 17,44 rimaste |
| 50, 88 e 96 senza dati | la 56 vende lo stesso, le altre tengono | tutto come prima |
| giro ripetuto | nessun ordine | nessun ordine |

5. **Interessi: OK.** Al giro della vendita la 56 paga ancora la sua parte, 0,62 $ su 1,85. Poi è fuori: i suoi contanti non coprono più il debito delle altre.
   È il cambio voluto e segue il gruppo di quattro della prova 118. Effetto: quando 20, 50 e 88 sono dentro insieme il debito è di circa 20.000 $ invece di circa 10.000 $.
6. **Aggiornamento sulla macchina: OK.** L'installatore passa con lo stato già presente, sia prima sia dopo il giro di oggi; stato, giornale e chiavi
   intatti; il controllo dei pesi e della pagina riesce. Le parti restano cinque nello stato, quindi il formato e il controllo «somma = posizione» valgono come prima.
7. **Pagina: Medio 1** qui sotto. Con la macchina ancora sul codice vecchio dice «cinque» e la 56 è come prima; con quello nuovo «cinque» fino alla vendita, poi «quattro».
8. **Le altre quattro: OK.** 504 calcoli su 504 con gli stessi pesi. Nei 600 giri a sorte gli ordini e le parti sono identici, tranne 71 casi: tutti
   con la 56 già vuota, dove cambiano solo gli interessi (al massimo 1,16 $ di valore su una parte). In 2 casi cambia soltanto la frase «tutte ferme», senza ordini in nessuna delle due versioni.

## Problemi
### Medio 1. La pagina dice «Undefined strategie» con i dati salvati di oggi
* Dove: `SecondoDemo.tsx`, `const parole`, e `demo2.json`. Il file salvato non ha il campo nuovo `quante`; il ripiego c'è solo per i dati della macchina.
* Effetto: a ogni apertura, finché non arriva Firebase, e per sempre se Firebase non risponde: «Undefined strategie», «Le undefined parti».
* In più `strategie.json` dice ancora «Cinque parti» e 50.000 $.
* Correzione: prima di salvare, `python3 -m stock.demo2_dashboard`, che rifà tutti e due i file. Meglio anche il ripiego
  `c.quante ?? dati.parti.length` per i dati salvati.

### Bassi
1. Se la vendita si esegue in parte e si annulla, le quote non vendute finiscono a 20 e 50 per una notte (36,04 quote ciascuna, leva 2,6), e la 56 risulta già
   vuota. Il giorno dopo si vende l'eccesso. Vale per ogni uscita ed era già così nella versione approvata (`ripartisci`; è nel backlog). C'è l'allarme.
2. Dopo la vendita il totale della pagina perde la 56 e la sua perdita (circa 68 $ nella prova). La pagina non lo dice: aggiungere «la 56, chiusa, è fuori dal totale».
3. Testi con «cinque parti» in `INSTALLARE.md:51` e in testa a `esegui.py`.

## Invarianti modificati
* Nuovo: una strategia in `CHIUSE` ha peso zero, sempre.
* Cambiato: il prestito del gruppo conta solo le strategie aperte, più una chiusa finché ha quote.
* Nessun cambio a ordini, limiti, finestra, identificativi, interruttore e controllo del conto.

## Passi di oggi
1. Rifare i due file della pagina, salvare, poi sulla macchina `git pull` e l'installatore. Non chiede le chiavi. Evitare i minuti dei giri: 12:33 e 12:43, 15:33 e
   15:43 di New York.
2. Rilanciare la prova: deve finire con «PROVA, TUTTO A POSTO», con la nota «56: chiusa dal proprietario» e una vendita prevista di circa 27 SPY.
3. Se l'installazione arriva dopo le 15:33 non succede niente di male: la 56 resta com'è oggi e si vende il 24 dicembre alle 12:33.

---

# Seconda fonte per i buchi di Yahoo (23 dicembre 2026, copia di lavoro sopra la versione f8e49e098)

## Verdetto
**APPROVE.** Nessun Bloccante, nessun Alto. Due Medi e sei Bassi. Il criterio 2 regge **tranne in un caso**: se è sbagliata proprio la barra del giorno
mancante, nessuno se ne accorge (Medio 1). È improbabile e sono soldi finti, quindi non ferma il salvataggio; conviene chiuderlo prima
dell'installazione, che serve per il 28 dicembre.

## Cosa è stato eseguito
* `esegui.py` è identico alla versione con la 56 chiusa. `python3 -B -m pytest stock/demo2 stock/servizio stock/paper stock/test_demo2_dashboard.py -q`: **253 passed**.
* Sonde senza rete (`sonde6.py`, `sonde7.py`): SPY finto con dividendi trimestrali e con la 96 che entra ed esce, ogni giorno di borsa dal 22 dicembre 2026 al 29 ottobre 2027.
* Yahoo vero alle 09:50 di New York, senza chiavi (`yahoo_vero.py`). Nessuna chiamata ad Alpaca: le chiusure di Alpaca le ho lette in `STATO_PAPER.md`.
* L'installatore sulla macchina finta che aveva già stato e codice precedente.

**Non eseguito**: le barre di Alpaca dalla macchina vera e il suo limite sui dati recenti.

## I criteri
1. **Pesi giusti con il buco riempito: OK.** 860 buchi provati (ieri, 2, 5 e 14 giorni prima): negli 839 riempiti i pesi delle quattro strategie sono quelli
   senza buco. Gli altri 21 hanno un dividendo accanto: non si riempiono e i pesi sono quelli di oggi. Sui dati veri, le chiusure di Alpaca del 22 per
   SPY (728,70) e QQQ (669,19) danno gli stessi rendimenti delle righe che il paper aveva scritto prima della modifica.
2. **Dati sbagliati, parziali o lenti: OK, tranne il Medio 1.**

| Seconda fonte | Esito |
|---|---|
| giorni vicini diversi dell'1%, giorno assente, elenco vuoto o nullo, solo il giorno del buco | non si riempie, 88 e 96 ferme come oggi |
| chiusura nulla o zero, barra doppia, 302, 403, 500, tempo scaduto | idem |
| dividendo staccato accanto al buco | non si riempie, pesi come oggi |
| **sbagliata solo la barra del buco** | **si riempie: Medio 1** |

3. **Giorni non chiusi: OK.** Nessuna richiesta il 24 dicembre fino alle 16:14, a Natale, a Capodanno, nel fine settimana, né per il giorno stesso alle 15:33.
4. **Tempo: OK.** Con la 56 chiusa gli scarichi aspettano al massimo 240 secondi, più 60 di Alpaca: 300 contro un tempo massimo di 570. Una risposta che arriva a
   goccia può superarli, come già con Yahoo: ci pensano il tempo massimo e l'allarme.
5. **Chiavi: OK.** Con le chiavi partono solo le richieste a `data.alpaca.markets`, senza seguire rimandi; Yahoo, Cboe e il paper senza. Nelle note solo il tipo di errore.
6. **Paper: OK con riserve** (Medio 2, Bassi 1-4). Un giorno normale riempito dà la riga giusta e nessun avviso il giorno dopo. Le righe scritte non cambiano mai.
7. **Aggiornamento: OK.** L'installatore passa, stato e giornale intatti, codice nuovo in uso.

Il giro del 28 dicembre con il 24 mancante su Yahoo: con le barre buone la 88 compra l'IEF alle 15:33; con Alpaca a 500 resta ferma, con l'allarme, come oggi.

## Problemi
### Medio 1. La barra del giorno mancante non viene controllata
* Dove: `aggiorna.py`, `riempi_buchi`. Si confrontano i giorni vicini; del giorno che si usa si guarda solo che la chiusura sia sopra zero.
* Effetto, provato su 1.184 buchi riempiti nei 14 giorni prima di una decisione della 96 (serie finte):

| Errore nella sola barra del buco | Decisioni della 96 cambiate |
|---|---|
| nessuno | 0 |
| +0,2% | 6 |
| +2% | 93 |
| +5% | 750 |
| un decimo del prezzo | 970 |

  Una decisione sbagliata della 96 dura fino a un mese, con esito «fatto» e nessun allarme. La 88 non ne soffre: usa solo le date.
* Non è un rischio di tipo nuovo: anche una chiusura sbagliata di Yahoo oggi passa. Ma qui il controllo costa poco.
* Correzione: non riempire se il salto sul giorno prima, o sul giorno dopo quando c'è, supera una soglia, per esempio 5 volte la volatilità degli ultimi 60
  giorni. Meglio ancora anche un confronto con la stessa barra del circuito IEX. Test con +5% e un decimo.

### Medio 2. Paper: il dividendo si perde se è staccato proprio nell'ultimo giorno mancante
* Dove: `riempi_buchi`, fattore 1 quando dopo il buco non c'è ancora un giorno.
* Se Yahoo non ha ancora corretto i giorni prima, la riga si scrive senza il dividendo e resta sbagliata: nella prova −0,305% invece di −0,005%, con l'avviso
  il giorno dopo. Prima la linea aspettava. TLT e IEF staccano ogni mese, SPY e QQQ ogni trimestre.
* Sul demo l'effetto è piccolo: 0,3% su un giorno della volatilità, pesi uguali nei due casi provati.
* Correzione: chiedere ad Alpaca anche le barre corrette (`adjustment=all`) di quel giorno e del precedente. Se i due rendimenti differiscono, c'è un dividendo: non si riempie.

### Bassi
1. Paper: con l'ultimo giorno mancante e Alpaca che non risponde, `yahoo_intero` dà errore e si fermano tutte le linee di quel titolo. La sua descrizione dice il
   contrario («si aspetta il giro dopo»). Nessuna riga persa, solo un ritardo.
2. Paper: l'errore per un buco che non si riempie sparisce dopo 15 giorni di borsa, perché si guardano solo quelli. Dal sedicesimo la serie torna
   buona senza il giorno, e una riga unisce due giorni.
3. Paper: una chiusura della borsa fuori programma (lutto nazionale) ferma le linee per 15 giorni di borsa. Rimedio: aggiungere la data a `FESTIVI`.
4. Paper lanciato fra le 16:15 e le 16:31: il giorno di oggi conta come chiuso, ma la barra di Alpaca è intera solo dalle 16:31 (`RITARDO_ALPACA`, già nel file). Usarlo anche qui.
5. Un buco riempito si vede solo in `journalctl`: né nella pagina né in `ultimo_esito.json`.
6. Il fattore dei dividendi su Yahoo ha un rumore fino a 8,3e-7 contro la soglia di 1e-6: margine stretto, 1e-5 basterebbe. La tabella delle fonti nel README non nomina la seconda fonte.

## Invarianti
* Nuovo: un giorno di borsa già chiuso che manca a Yahoo si può prendere da Alpaca; mai il giorno in corso.
* Nessun cambio a ordini, limiti, finestra, controllo del conto e interruttore.

## Domande aperte
1. Le barre `sip` rispondono anche con le chiavi della macchina? Lo dice la prova di installazione, con la riga «dati: SPY: buco di Yahoo … riempito».
   Se Yahoo nel frattempo ha riempito il buco, la prova non lo mostra.

**Ricontrollo dei due Medi, 23 dicembre: APPROVE.** Medio 1 chiuso (con la IEX presente una barra sbagliata del 2% o più non si riempie mai, 0 decisioni della 96 cambiate su 1.232 buchi); Medio 2 chiuso (dividendo che Yahoo non ha ancora contato: non si riempie; se l'ha contato: si riempie giusto); sullo SPY 839 riempimenti su 860, gli stessi di prima; tempo massimo 330 secondi, 450 con due attese d'ordine, contro 570; `esegui.py` invariato, 255 test passati (`sonde8.py`).
Bassi rimasti: se la richiesta IEX dà errore non si riempie niente, anche se la regola prevede il ripiego (che vale solo con la risposta vuota, e lì con volatilità alta un +5% può ancora passare); con le corrette arrotondate al centesimo la soglia di 1e-4 rifiuta per errore 6 buchi su 839 a prezzi da IEF e 7 a prezzi da UUP, con un dividendo staccato nei giorni dopo: 5e-4 basterebbe. La versione nuova non è ancora stata provata con le barre vere: rilanciare il paper prima dell'installazione.
