# Prova 281 (MF): F5 con il filtro di tendenza riguardato ogni giorno, non solo il lunedì

Regole di strategy-scout del 19 dicembre 2026 (giro delle 20:17; bozza `research/programma7/bozze/regole_f5_filtro_ogni_giorno_2026-12-19.md`), **scritte prima di ogni calcolo**: nessun rendimento, media o grafico guardato. Numerate e committate dalla sessione principale; le esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor se promettente.

## 1. Il perché
* **Fatto visto**: la prova 277 (G1 con la tendenza, deciso a un'altra ora) e la revisione della 275 dicono che l'informazione della tendenza **vale poco se arriva tardi**: entrando un'ora dopo il vantaggio cala del 41%. F5 decide il lunedì e tiene i pesi una settimana (prova 278): la tendenza di una moneta può girare martedì e F5 resta dentro fino al lunedì dopo.
* **Ragionamento (chi perde dall'altra parte)**: il filtro funziona perché toglie le posizioni dalla parte sbagliata della folla (il comprato che sta scendendo, il venduto che sta salendo: la folla del funding intrappolata dal lato giusto). Quando una moneta tenuta passa dalla parte sbagliata a metà settimana, la posizione diventa proprio il caso che il filtro vuole evitare, ma F5 la tiene fino a lunedì.
* **Registro** (`--cerca uscita`, `a metà settimana`, `F5`): la 272 mette presa di guadagno e stop su G1 (non la tendenza); la 45 filtra F5 solo il lunedì; la 188 divide F5 in sette parti (ritmo, non filtro); la 278 filtra il lunedì. Nessuna prova guarda la tendenza ogni giorno su F5.
* **Stima**: se riesce +15% l'anno in più di F5 con filtro (circa 150 USDT su 1.000, stima mia); probabilità 0,15 (il filtro già prende la parte grossa; più giri costano spese); **atteso circa 22 USDT l'anno**.

## Strategia e motore
G1 e F5 **al 300%** con lo stop del conto vero, nel motore orario della prova 257 (`research/programma7/duecentocinquantasettesima.py`, punti 1-15 della sua sezione «Chiuso prima del calcolo»; per F5 `periodi_F5`, per G1 `periodi_G`), copiato nel file della prova. Senza il filtro deve ridare `risultati_duecentocinquantasettesima/base_G1.csv.gz` e `base_F5.csv.gz` (capitale finale entro lo 0,1%). Il filtro T1_s è quello della prova 275/278 (`duecentosettantacinquesima.py`, `duecentosettantottesima.py`), importato e non modificato; ogni tendenza si legge solo con le righe del pannello prima del giorno (o del lunedì) di decisione.

## 2. Le regole (fissate)
F5 con il filtro T1_s del lunedì (prova 278) **più** un controllo ogni giorno alle 00:00 UTC (stessa lettura T1 con le righe prima del giorno):
* **MF-u (solo uscita)**: se una moneta tenuta passa dalla parte sbagliata (comprata sotto la media dei 20 giorni, venduta sopra) il suo peso va a zero fino al lunedì dopo (il peso tolto resta in contanti, non si ridistribuisce); il lunedì si rifà tutto come la 278.
* **MF-r (uscita e rientro)**: come MF-u, e se la moneta torna dalla parte giusta rientra con il peso del lunedì (quantità del lunedì).
Esecuzione all'apertura della candela oraria dopo le 00:00 come il resto del motore, costi veri per ogni giro. Nessuna altra regola, nessun ritardo di un giorno scelto sui dati.
Varianti: **2** (MF-u, MF-r) sul filtro T1_s, **senza scelta**: si misurano tutte e due.

## 3. Cancello 0
Prima dei rendimenti: quanti giri in più rispetto alla 278 (uscite e rientri a settimana), le spese in più in punti l'anno; si ferma la variante se le spese in più superano 8 punti l'anno (stima del guadagno non salverebbe).

## Esame (come la 275/278)
Cinque punti sul 2022-2024 contro la stessa strategia senza il filtro, stesso motore e stessi costi: (1) rendimento composto più alto e in almeno 2 anni su 3; (2) Sharpe non più basso; (3) somma dei giorni in perdita più piccola; (4) discesa oraria non più profonda di oltre 3 punti; (5) `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` con **tutte le varianti nel conto** (famiglia «la tendenza del prezzo come filtro delle scelte del funding», quella della 275) e nessun anno negativo. Si scrive accanto, senza peso, il confronto con T1_s. Rapporto: rendimento l'anno, Sharpe, discesa, spese, stop, settimane migliori tolte. Costi: 0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC/ETH/SOL e 0,02% sulle altre, funding vero.
Contro **F5 T1_s** (la 278 sul 2022-2024: +2.441%, Sharpe 2,43): MF deve battere T1_s (non solo F5 senza filtro) in rendimento e in discesa, in almeno 2 anni su 3.

## Periodo di sviluppo e periodo chiuso
Solo fino al 31 dicembre 2024 (`research/VAULT.md`, `vault.pannello_sviluppo`). **Avviso**: il periodo chiuso è già stato aperto per T1_s di G1 (prova 275) e di F5 (prova 278) la finestra di 20 giorni è stata proposta guardando il 2022-2024; ogni prova di questa famiglia sul chiuso è quindi una **seconda apertura** della stessa idea: la decide il proprietario, non si fa in automatico. La scelta fra varianti, quando c'è, si fa sul 2021 e si prova sul 2022-2024.

## Consegna
`research/programma7/duecentottantunesima.py`, `RISULTATI_DUECENTOTTANTUNESIMA.md`, `risultati_duecentottantunesima/` e `research/trials/duecentottantunesima.csv`. A schermo al massimo 20 righe. Il file di verifica di strategy-researcher chiude le ambiguità prima del calcolo.

## Conto delle prove
2 varianti nella famiglia della 275.

## Riga del registro proposta
`MF: F5 con il filtro di tendenza T1_s controllato ogni giorno e non solo il lunedì (prova 277: la tendenza vale poco se arriva tardi): MF-u uscita sola, MF-r uscita e rientro; 2 varianti; sviluppo fino al 31 dicembre 2024.`

## Chiuso prima del calcolo (verifica di strategy-researcher, 19 dicembre 2026; letture della sessione principale)
Si accettano **tutte le 19 proposte** di `verifica_duecentottantunesima.md`, così come sono scritte lì (quel file fa parte delle regole). Le risposte alle
quattro domande aperte:
1. «Batte F5 T1_s in rendimento e in discesa, in almeno 2 anni su 3» è **una condizione in più** per dire la variante promettente, insieme ai 5 punti;
   senza margine di 3 punti sulla discesa.
2. Il lunedì si usa T1_s della 278 così com'è (con la ridistribuzione sulle monete d'accordo e la regola dei 5); a metà settimana il peso tolto resta in
   contanti, senza ridistribuzione e senza regola dei 5: la differenza è voluta (è quello che le regole dicono).
3. Confermato: il rientro è con la **quantità del lunedì**; le monete tolte dal filtro del lunedì non rientrano mai a metà settimana.
4. Cancello 0: 8 **punti percentuali del capitale l'anno**, sul conto al 300%, **in più rispetto a F5 T1_s**; si decide senza stop e con il capitale a 1.
