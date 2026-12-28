# Azioni: confronto fra conto finto, prova a tavolino e ricerca (28 dicembre 2026, il primo)

## Riepilogo e verdetto
**Verdetto: INCONCLUSIVE** (nessuna soglia approvata per le azioni; 5 giorni di borsa, 4 sul conto finto). Misure: nessuna divergenza
senza causa; il conto si ricostruisce al centesimo (100.688,05 $ al 24/12); nessun problema Bloccante né Alto aperto; nessun costo sopra
quello assunto. Questi giorni non dicono niente sul guadagno, solo sulla fedeltà dell'esecuzione (e, sul conto finto, solo su quattro ordini).

## Oggetto (strategie, versione del codice, regole, periodo)
Secondo conto finto Alpaca (`stock/demo2/`): 20, 50, 88, 96 a leva 2, 56 fino al 23/12. Prova a tavolino (`stock/paper/`). Dal 16 al
24 dicembre 2026. Codice: quello nel repository il 28/12 (storia di git non letta). Regole: `ricerca/prova_NNN/REGOLE.md` e `VERIFICA.md`.
**La 153 non è sul conto finto**: `STRATEGIE` in `demo2/esegui.py` non la contiene, `STATO.md` del 23/12 la dice non proposta, e il solo
ordine del 24/12 è di 0,52 quote. Il brief la dava sul conto dal 24/12: da correggere (o, se si credeva accesa, da chiarire).
La corrispondenza fra il codice installato sulla macchina e quello del repository non è verificabile da qui.

## Limiti del confronto
* Prezzi ed esecuzioni del conto finto sono simulati: non misurano il costo di un conto con soldi veri.
* Giornale e stato del 23 e 24/12 stanno sulla macchina: ricostruiti dalla foto del conto (`ricerca/dati/demo2_foto_20261228.json`);
  la divisione fra le strategie dal 23/12 è una ricostruzione (torna al totale del conto).
* La prova a tavolino è a leva 1, il conto finto a leva 2: il confronto del conto finto è con un ricalcolo a leva 2 alle chiusure.
* 88 e 96: righe ferme al 23/12 (manca il tasso dei buoni del Tesoro). 13: nessun ordine vero, i costi d'asta non sono verificati.
  176: nessuna notte, normale. 56: segnale non ricalcolato (solo posizione e rendimento). 60, 61: solo ordine di grandezza.

## Confronto
Ricalcolo con codice mio: `confronto_20261228/scarica.py`, `ricalcola.py`, `demo.py`.

### Conto finto contro ricerca (chiusura 18/12 → chiusura 24/12; SPY +1,77%)
| Strategia | Conto finto | Ricerca a leva 2 dal 18/12 | Ricerca con le date delle decisioni (entrata 18/12, leva 2 dal 22/12) | Tavolino (leva 1) |
|---|---|---|---|---|
| 20 | +2,96% | +3,51% | +3,36% | +1,75% |
| 50 | +2,96% | +3,51% | +3,36% | +1,75% |
| 56 (chiusa il 23/12) | +0,95% | +1,90% | +1,75% | +1,76% (resta) |
| 88 | 0 | 0 | 0 | +0,05% (interessi sul contante) |
| 96 | 0 | 0 | 0 | +0,05% (interessi sul contante) |
| Le quattro aperte | +1,48% | +1,76% | +1,68% | |
Conto intero: +0,69% su 100.000 $ (di cui usati 50.000). Segnali: identici tutti i giorni fra conto finto, tavolino e ricalcolo.

### Tavolino contro ricerca (rifatte da zero)
| Linea | Tavolino | Ricalcolo | SPY stessi giorni | Nota |
|---|---|---|---|---|
| 20 | +1,752% | +1,745% | +3,27% (dal 17/12) | differenza 0,007 punti, sotto |
| 50 | +1,750% | +1,750% | +3,27% | uguale |
| 96 | +0,052% (al 23) | +0,060% | +0,97% | solo convenzione degli interessi |
| 116 | +1,168% | +1,169% | +1,77% (dal 18/12) | quote 100/125/100/100 confermate |
| 13 | -3,411% | -3,411% | +1,77% | uguale; a leva 2 -6,752% (scritto -6,75%) |
Altre: 56 +1,755% torna; 35 sempre fuori (nessun IBS sotto 0,1): torna; 153 = SPY +0,79%: torna; 88 torna; 60 coerente (quota × SPY
dall'apertura); 61 coerente (+5,9%: SPY circa +7, altre posizioni e costi circa -1).

## Divergenze per categoria
| # | Categoria | Cosa | Valore (tre parti del conto finto, 30.000 $) | Tipo |
|---|---|---|---|---|
| 1 | tempo | 18/12 il giro non è partito: entrata il 21/12 invece che alla chiusura del 18/12 | -172 $ (-0,58 punti per parte, a parità di leva) | **errore** di funzionamento (il giro ora è sulla macchina, con allarme) |
| 2 | dimensione | leva 2 solo dal 22/12 (decisa il 21/12) | -47 $ (-0,16 punti per parte) | scelta dichiarata |
| 3 | prezzo | ordine verso le 15:33 (24/12: 12:33) invece della chiusura | +12 $ sui quattro ordini (21/12 -6,3, 22/12 -11,3, 23/12 +20,3, 24/12 -4,2 centesimi di punto; positivo = costo) | caso (scelta l'ora) |
| 4 | dimensione | prezzi alle chiusure contro eseguiti, più interessi finti (1,89 $): insieme alla riga 3 | +13 $ netti | caso |
| 5 | segnale | 56 chiusa il 23/12, nel tavolino resta | 0,8 punti fra conto finto e tavolino a leva 2 | scelta del proprietario |
| 6 | dati | interessi sul contante: il tavolino e le prove li danno a 88 e 96, il conto finto no | 0,05 punti (10 $ a parte) | scelta dichiarata |
| 7 | dati | motore della 20: quantità ferme riferite al capitale iniziale e poi composte (esposizione = prezzo di ieri / prezzo d'entrata) | +0,007 punti | stesso motore della prova: non è un difetto di parità (Basso: cresce se lo SPY si muove molto dentro una finestra) |
Somma 1+2+3/4: -206 $ fra conto finto (+687 $) e ricerca a leva 2 dal 18/12 (+893 $), tre parti. Residuo non spiegato: zero.
Segnalate dal tavolino: «4 righe scritte differiscono dal ricalcolo» (l'esempio mostrato è 0,003 centesimi di punto); le altre tre non le ho viste.

## Costi osservati e costi assunti
| Voce | Assunto (`stock/README.md`) | Osservato | Esito |
|---|---|---|---|
| Commissione | 0 | 0 | confermato |
| Tassa sulle vendite (autorità di borsa) | 20,60 $ per milione | 0,41 $ su 19.779 $ (20,7, arrotondata al centesimo) | confermato |
| Tassa dell'associazione dei broker | circa 0,000166 $ a quota | nessuna voce (27 quote: meno di 1 centesimo) | non verificabile |
| Spesa del registro unico degli scambi (voce «CAT») | **non scritta** | 0,01 $ per giorno con ordini (0,04 $) | da aggiungere (Basso) |
| Scarto e slittamento | 0,02% per lato | contro l'apertura del minuto: da 0 a 0,014% | dentro, ma simulato |
| Interessi sul debito | 6,75% l'anno su 360 | il conto non ha mai preso in prestito: nessun addebito; finti 1,89 $ | non verificabile |
| Prestito dei titoli venduti allo scoperto, aste | 3%; costo d'asta misurato | nessun ordine | non verificabile |
**Dividendo dello SPY**: stacco venerdì 18/12, 2,336525 $ a quota (0,32%), pagamento 29/1/2027 (calendario societario di Alpaca).
Il confronto «SPY dal 17/12» del tavolino lo contiene (senza sarebbe +2,93% invece di +3,27%); 20, 50 e 56 hanno comprato alla chiusura
del 18/12 o dopo e non lo incassano, né a tavolino né sul conto finto: contati allo stesso modo. Differenza futura (nota dal 21/12): il
tavolino conta il dividendo il giorno dello stacco dentro il rendimento; sul conto finto arriva in contanti al pagamento e **non** entra
nelle parti delle strategie. Primo caso: stacco di marzo 2027.

## Scomposizione della differenza di rendimento (per parte da 10.000 $)
20 e 50: ricerca +351 $ → leva ritardata -16 → entrata ritardata -58 → ora ed esecuzione +18 → conto finto +296.
56: ricerca +190 → -15 → -57 → -23 (vendita del 23/12 sotto la chiusura) → +95.

## Decisioni per Alessio
1. Soglie proposte (da approvare): stessi segnali tutti i giorni; differenza giornaliera per strategia, spiegata la parte di ora ed
   esecuzione, al massimo 0,10 punti per unità di leva nel resto; differenza cumulata non spiegata al massimo 0,25 punti; costo medio di
   esecuzione contro il minuto dell'ordine al massimo 0,02% per lato; almeno 20 giorni di borsa sul conto finto e 10 ordini.
2. Nient'altro da decidere: nessuna strategia da toccare.

## Domande aperte
1. «La 153 doveva essere sul secondo conto finto dal 24/12? Nel codice del repository non c'è e il conto non ne mostra traccia.»
2. «La sessione principale può esportare ogni lunedì giornale.csv e stato.json della macchina (senza chiavi) in stock/demo2/?»
3. «Si aggiunge a tavolino una linea a leva 2 con le regole del conto finto, così il confronto non va ricostruito a mano?»
