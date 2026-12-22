# Prova 289 — RT: la tendenza della moneta contro il Bitcoin e contro il mercato, come filtro del funding

Bozza di strategy-scout del 19 dicembre 2026 (giro delle 20:17), **scritta prima di ogni calcolo**: nessun rendimento, media o grafico guardato. La numera e la committa la sessione principale; la esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor se promettente.

## 1. Il perché
* **Fatto visto**: la prova 274 ha trovato che per G1 conta se Bitcoin è sopra la media dei 50 giorni; la tendenza T1 della singola moneta può quindi essere in gran parte **il clima del mercato** (quando Bitcoin sale quasi tutte le monete sono «su»). Non sappiamo se il vantaggio di T1_s (275, 278) viene dalla moneta o dal mercato.
* **Ragionamento**: se viene dalla moneta (la folla del funding intrappolata dal prezzo di quella moneta), il filtro deve reggere anche togliendo il mercato: la moneta contro Bitcoin e contro la media delle altre. Se cade, il filtro è un interruttore di mercato e va trattato come tale (come la 274).
* **Registro** (`--cerca residuo`, `Bitcoin`): 242 (inversione del residuo, segnale), 190 (momento residuo, segnale); nessuna prova usa il **residuo come filtro del funding**.
* **Stima**: soprattutto informativa: capire da dove viene il guadagno; se il relativo batte T1_s, +10% l'anno su F5 (circa 100 USDT), probabilità 0,10; **atteso circa 10 USDT l'anno**.

## Strategia e motore
G1 e F5 **al 300%** con lo stop del conto vero, nel motore orario della prova 257 (`research/programma7/duecentocinquantasettesima.py`, punti 1-15 della sua sezione «Chiuso prima del calcolo»; per F5 `periodi_F5`, per G1 `periodi_G`), copiato nel file della prova. Senza il filtro deve ridare `risultati_duecentocinquantasettesima/base_G1.csv.gz` e `base_F5.csv.gz` (capitale finale entro lo 0,1%). Il filtro T1_s è quello della prova 275/278 (`duecentosettantacinquesima.py`, `duecentosettantottesima.py`), importato e non modificato; ogni tendenza si legge solo con le righe del pannello prima del giorno (o del lunedì) di decisione.

## 2. Il segnale (fissato)
Nel modo «sempre» (s) e con la regola dei 5, come T1_s, ma lo stato della moneta si legge da:
* **RT-B**: rapporto `C_moneta / C_Bitcoin` sopra o sotto la media dei suoi 20 giorni (Bitcoin e Ether: contro Ether e Bitcoin; Bitcoin stesso: contro Ether);
* **RT-M**: rapporto `C_moneta / indice` con l'indice del mercato a pesi uguali delle monete dell'universo del giorno (rendimenti giornalieri medi, base 1 al primo giorno), sopra o sotto la media dei suoi 20 giorni.
Varianti: {RT-B, RT-M} × {G1, F5} = **4**, nessuna scelta; finestra solo 20 giorni (la sola già vista).

## 3. Cancello 0
Quota di giorni-moneta in cui lo stato è uguale a T1_s (a caso circa 50%): si riporta; **se sopra 0,90** si scrive che è T1_s con un altro nome. Si riporta anche il rendimento di T1_s e di RT dentro ai giorni con Bitcoin sopra e sotto la media dei 50 giorni (così si vede se il vantaggio è un interruttore di mercato).

## Esame (come la 275/278)
Cinque punti sul 2022-2024 contro la stessa strategia senza il filtro, stesso motore e stessi costi: (1) rendimento composto più alto e in almeno 2 anni su 3; (2) Sharpe non più basso; (3) somma dei giorni in perdita più piccola; (4) discesa oraria non più profonda di oltre 3 punti; (5) `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` con **tutte le varianti nel conto** (famiglia «la tendenza del prezzo come filtro delle scelte del funding», quella della 275) e nessun anno negativo. Si scrive accanto, senza peso, il confronto con T1_s. Rapporto: rendimento l'anno, Sharpe, discesa, spese, stop, settimane migliori tolte. Costi: 0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC/ETH/SOL e 0,02% sulle altre, funding vero.
Lettura finale (scritta prima): se RT regge ≥70% del vantaggio di T1_s, il filtro è della moneta; se perde più del 70%, è clima di mercato.

## Periodo di sviluppo e periodo chiuso
Solo fino al 31 dicembre 2024 (`research/VAULT.md`, `vault.pannello_sviluppo`). **Avviso**: il periodo chiuso è già stato aperto per T1_s di G1 (prova 275) e di F5 (prova 278) la finestra di 20 giorni è stata proposta guardando il 2022-2024; ogni prova di questa famiglia sul chiuso è quindi una **seconda apertura** della stessa idea: la decide il proprietario, non si fa in automatico. La scelta fra varianti, quando c'è, si fa sul 2021 e si prova sul 2022-2024.

## Consegna
`research/programma7/duecentottantanovesima.py`, `RISULTATI_DUECENTOTTANTANOVESIMA.md`, `risultati_duecentottantanovesima/` e `research/trials/duecentottantanovesima.csv`. A schermo al massimo 20 righe. Il file di verifica di strategy-researcher chiude le ambiguità prima del calcolo.

## Conto delle prove
4 varianti nella famiglia della 275.

## Riga del registro proposta
`RT: la tendenza relativa (moneta contro Bitcoin e contro il mercato a pesi uguali, media dei 20 giorni) come filtro delle scelte di G1 e F5, per capire se il vantaggio di T1_s è della moneta o del clima; 4 varianti; sviluppo fino al 31 dicembre 2024.`

## Aggiunto prima di ogni calcolo (sessione principale, 22 dicembre 2026, 08:22 UTC)
* **Un fatto nuovo in più nel perché**: lunedì 21 dicembre le monete piccole sono scese tutte insieme. Con la tendenza assoluta, in quei giorni quasi tutte le monete diventano «giù»: il
  lato comprato si svuota (G1 con la tendenza il 22 dicembre: 8 comprate e 16 vendute) e i pesi si concentrano. La tendenza relativa tiene i due lati pieni anche quando scende tutto.
* Il confronto con T1_s (la versione nel paper e sul secondo demo) si scrive con gli stessi numeri dell'esame: rendimento, Sharpe, discesa, giorni sotto −4,5%, anni positivi, numero medio di
  monete per lato e peso massimo per moneta.
* Le quattro varianti e i cinque punti restano quelli scritti sopra.

## Chiuso prima del calcolo (sessione principale, 22 dicembre 2026, 08:29 UTC; verifica in `verifica_duecentottantanovesima.md`)
Le scelte della verifica (punti 1-17 del rapporto) sono accettate tutte, prima di vedere qualunque rendimento. Le principali:
1. Bitcoin si confronta con Ether, Ether con Bitcoin, le altre con Bitcoin; un segno zero o un dato mancante vale «d'accordo».
2. L'indice è la media dei rendimenti chiusura su chiusura delle monete dell'universo del giorno (Bitcoin ed Ether compresi), concatenati; una moneta senza dato esce dalla media di quel giorno.
3. Banda, regola dei 5 e F5 come nelle prove 275 e 278, con le funzioni importate; le due basi e la tendenza assoluta devono ridare le serie salvate entro lo 0,1%.
4. Il cancello 0 si scrive e non ferma il calcolo (in verifica nessuna variante è sopra 0,90).
5. La discesa sul 2021-2024 come nelle prove 275 e 278; l'esame con una chiamata sola e le 4 serie candidate.
6. «Il 70% del vantaggio»: logaritmo del capitale variante su base nel 2022-2024 diviso quello della tendenza assoluta; da 0,70 in su è la moneta, sotto 0,30 è il clima, in mezzo è misto.
