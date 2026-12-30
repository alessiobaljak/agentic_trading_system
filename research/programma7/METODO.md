# Programma 7 — trading ogni giorno

Scritto il 23 ottobre 2026, prima di qualunque calcolo. Il proprietario: «io voglio anche fare trading tutti i giorni non solo
tenere una settimana (non te l'ho mai chiesto, anche se lo posso accettare come alternativa se è profittevole) [...] ti ho chiesto
di fare trading tutti i giorni».

**Chi scrive o calcola una prova nuova legge solo la sezione 3** (regola di pietra, 29 dicembre 2026): le sezioni 2 e 4 contengono risultati di prove vecchie e restano come storia.

## 1. Cosa si cerca

Strategie che **ogni giorno** aprono e chiudono posizioni, con regole d'entrata e d'uscita (stop, obiettivo, tempo massimo o cambio
del segnale), sui perpetui USDT-M di Binance, su più monete, che guadagnano dopo i costi in modo ripetibile. F5 (una settimana di
tenuta) resta un'alternativa accettata dal proprietario, non la risposta.

## 2. Cosa sappiamo già (programmi 5 e 6, `research/REGISTRO.md`)

* Gli indicatori da soli, a 5 minuti, 15 minuti, 1 ora, 4 ore e 1 giorno, perdono dopo i costi (prove 1, 2, 34-39, 46, 54): in un
  giorno il prezzo si muove soprattutto per caso, e il costo di ogni operazione è sicuro.
* Il vantaggio che regge è **fra le monete**: chi ha il funding alto (la leva cara) rende meno, chi lo ha basso di più (F5); e
  alcuni **eventi** (le monete al 7° giorno di vita, il funding che tocca il tetto).
* **I costi decidono**: a mercato un giro costa 0,12-0,14%, a limite 0,04% (prove 51, 54, 56).

## 3. Come si lavora (le regole del programma 6 restano)

*Dal 30 dicembre 2026 chi scrive o calcola una prova nuova legge `METODO_PROVE.md` (senza risultati). L'esame scritto qui sotto, con le famiglie di prove, è quello fino al 29 dicembre: oggi vale `research/programma6/ASTICELLA.md`, sezione 8.*

**OGNI STRATEGIA È INDIPENDENTE** (il proprietario, 29 dicembre 2026: «voglio che questo sia scritto nella pietra»; prima richiesta l'11 dicembre 2026):
1. una strategia nuova si scrive e si prova **senza vedere né gli anni né i risultati delle altre**;
2. vede per la prima volta il **2021-2024**: calcolo, esame, revisione;
3. solo se passa vede per la prima volta il **2025-2026**, con lo stesso codice e il criterio scritto prima;
4. solo se passa anche quello va nel **paper**. L'ordine non si salta, nemmeno se il revisore o le regole della prova dicono che aprire è inutile: in quel caso si chiede al proprietario.

(Testo intero: `research/VAULT.md`. La sezione 2 qui sopra è storia: chi scrive un'idea nuova non la usa.)

* Regole scritte prima del calcolo (un file per prova, la riga nel registro), una prova per volta, nel conto unico delle prove.
* Le idee partono dai vantaggi che reggono (la direzione dal funding, gli eventi) e usano gli indicatori per **scegliere il
  momento** dell'entrata e dell'uscita dentro la giornata; le entrate e gli obiettivi a **ordine limite** dove si può.
* Esame (*27 novembre 2026*: qui c'era ancora l'esame di ottobre, `terza.esito` con la soglia 0,95, che resta solo per le prove già
  fatte con lui). Le misure sulle settimane con `terza.esame`; il verdetto con **`asticella.esame(nuove, candidate)`**, parte
  `in_vigore` (`research/programma6/ASTICELLA.md`, sezione 7), l'esame in vigore **dal 27 novembre 2026, decisione del proprietario**:
  netto positivo, **ogni anno solare positivo**, **t robusto da 3** (Newey e West, 4 settimane di ritardo) e **probabilità che non sia
  fortuna da 0,80** (lo Sharpe corretto sulle **settimane efficaci**, con N = le famiglie di prove simili del mazzo di oggi e la **V
  simmetrica**: senza le famiglie con il t sotto −3 e sopra +3 e senza le serie bocciate dal revisore). Una candidata senza serie nel
  mazzo si giudica sulle settimane semplici, e il risultato lo dice. Una strategia già scelta si giudica con lo sconto una volta sola,
  con il mazzo di quando è stata scelta (G1: prova 57, 0,945 con la regola di allora), poi in avanti. La funzione scrive accanto,
  **non ufficiali**, la regola fino al 27 novembre (V senza le sole perdenti, t e settimane semplici: `corretto_famiglie`, che non si usa
  più per le prove nuove), i numeri senza le serie a incasso quasi fisso (157, 159, 161), il controllo con 13 ritardi e gli anni sul
  conto composto: vanno nel risultato di ogni prova accanto al verdetto. Si riportano sempre quante operazioni al giorno, la durata
  media, la quota vinte, vincita e perdita medie, i costi.
* **Prove che scompongono o ritoccano una strategia già scelta** (dal 26 dicembre 2026, revisione della prova 302): accanto ai punti dell'esame si scrive la differenza dall'originale in logaritmo **con il suo errore** (blocchi di 4 settimane) e quanto
  ne fa la settimana più grande; sotto un errore si dice «pari», anche se il composto è più alto. Le soglie dell'esame non cambiano.
* Ogni strategia promettente passa da un **revisore separato** prima di andare nel paper.

## 4. La coda delle idee (in quest'ordine; i dettagli si fissano nel file di ogni prova, prima del calcolo)

1. ~~**G1 — F5 ogni giorno**~~ → prova 57: opera ogni giorno (3 entrate e 3 uscite), Sharpe 1,96, corretto 0,94; ma le posizioni
   durano in media 17,5 giorni: non è trading «in giornata».
2. ~~**G2 — lo short del giorno sulle monete con la leva più cara**~~ → prova 58: −0,123 R a operazione, già negativo prima dei
   costi (−0,022 R): il vantaggio del funding è uno scivolamento di più giorni, dentro la giornata domina il rumore.
3. ~~**G3 — il long del giorno sulle monete con il funding più negativo**~~ → prova 60: −0,164 R a operazione, negativo già prima
   dei costi (−0,059 R). Con G2: **la rottura dell'apertura del giorno, nelle due direzioni, perde prima dei costi** (dopo la prima
   ora che chiude oltre l'apertura il prezzo tende a tornare indietro, e lo stop al massimo o al minimo del giorno è troppo vicino:
   scatta nel 58-59% dei casi).
4b. ~~**G4 — le monete nuove dal 1° giorno**~~ → prova 59: +3,68% a evento (p 0,0093), meno di N3 dal 7° giorno sulle stesse monete.
4. ~~**G4 — le monete nuove al 7° giorno con l'entrata scelta dentro la giornata**~~ → prova 65 (G8): vendere dopo la prima ora
   che chiude sopra l'apertura rende +2,83% a evento contro +4,29% di N3 all'apertura: sulle monete nuove la forza dentro la
   giornata continua. Il funding al tetto con l'entrata dentro la giornata resta da fare (pochi eventi: 62).
