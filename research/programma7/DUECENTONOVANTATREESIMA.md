# Prova 293 (IL): inclinare i due lati di F5 con il clima del mercato, senza cambiare le monete

Regole di strategy-scout del 22 dicembre 2026 (giro delle 20:17), **scritte prima di ogni calcolo**. Idea 302..

## 1. Il perché
* **Fatto visto**: la prova 289 dice che il vantaggio della tendenza su F5 non si ritrova con la tendenza relativa (quota 0,09 contro il Bitcoin, -0,39 contro il mercato): sembra legato al clima del mercato.
* **Precisazione**: F5 con la tendenza ha i due lati uguali in dollari (150% e 150%); quando il mercato sale tiene molte comprate e poche vendute, ciascuna pesante. Spostare i soldi fra i lati è quindi **una scommessa diversa**, non la stessa cosa scritta in altro modo. Il lunedì 21 dicembre (-5,2%) il peso doppio su metà delle monete ha fatto danno.
* **Ragionamento economico**: la tendenza del mercato intero a 1-4 settimane (Liu e Tsyvinski, «Risks and Returns of Cryptocurrency», Review of Financial Studies 2021; Moskowitz, Ooi e Pedersen 2012): l'attenzione e il denaro nuovo arrivano in ritardo. Chi perde dall'altra parte: chi compra tardi nei ribassi e vende presto nei rialzi. È anche una fonte di guadagno nei rialzi che F5 da sola non ha (proprietario, 12 dicembre).
* **Registro**: provate solo le riduzioni. 206 (venduto ridotto con il Bitcoin sopra la media dei 100 giorni: no, si perde la protezione), 274 (G1, venduto o tutto ridotto: no, instabile), 92 (punteggio di clima: no), 169 (scelta fra G1 e F5: no), 45 (funding medio, in avanti), 205 e 207 (quota comprata accanto a F5). **Mai provato**: spostare soldi da un lato all'altro a somma dei pesi fissa (300%), in tutti e due i versi, sulla tendenza delle monete a 20 giorni, senza azzerare un lato.
* **Contro**: 206 e 274 sono andate male; la finestra di 20 giorni è stata vista sul 2022-2024 (prove 275, 278).
* **Stima**: se riesce +10-20 punti l'anno (100-200 USDT su 1.000), probabilità 0,12; **atteso circa 15 USDT l'anno**.

## 2. Motore e dati
F5 al 300% con lo stop del conto vero nel motore orario della prova 257 (`duecentocinquantasettesima.py`, punti 1-15 di «Chiuso prima del calcolo», `periodi_F5`), copiato nel file della prova. Stesse monete, stessa banda, stessa decisione del lunedì. Il filtro di tendenza T1_s si importa dalle prove 275/278 senza modificarlo. Dati: `research/src/vault.py` (`pannello_sviluppo`, `ore_sviluppo`). Senza inclinazione il motore deve ridare `risultati_duecentocinquantasettesima/base_F5.csv.gz` e la F5 con la tendenza già salvata (`risultati_duecentottantanovesima/confronto_T1s_F5.csv.gz`), capitale finale entro lo 0,1%.
Costi: 0,05% a mercato, 0,02% con ordine limite (come il motore), scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre, funding vero.

## 3. Segnale (solo righe del pannello prima del lunedì)
`q` = quota del capitale lordo (300%) che va al lato comprato; il venduto ha `1-q`. Dentro ogni lato le proporzioni fra le monete restano quelle della strategia.
* **IL-A** (F5, tutte le monete): `a` = quota delle monete dell'universo del giorno con la chiusura di ieri sopra la media delle proprie ultime 20 chiusure (ieri compreso); `q = min(0,75; max(0,25; a))`.
* **IL-B** (F5, tutte le monete): indice a pesi uguali delle monete dell'universo (prodotto dei rendimenti medi di ogni giorno); sopra la media dei suoi 20 giorni `q = 2/3` (200% e 100%), altrimenti `q = 1/3`.
* **IL-C** (F5 con la tendenza, come nel paper): `q = nC/(nC+nV)`, limitata fra 0,25 e 0,75, con `nC` e `nV` le monete comprate e vendute dopo il filtro (così ogni moneta pesa più o meno uguale sui due lati).
Quota non calcolabile: `q = 0,5`. Esecuzione all'apertura dopo il segnale, come F5; pesi fermi fino al lunedì dopo.
**3 varianti, nessuna scelta**: finestra 20 giorni e limiti 25%-75% fissati ora, senza vicine.

## 4. Controlli (scritti prima)
* **Cancello 0**: le monete sullo stesso lato sono quelle di F5 per costruzione, quindi si misura l'inclinazione: media di `|2q-1|` x 300%; **sotto 30 punti di esposizione netta** la variante è F5 con un altro nome. Si riportano la correlazione fra la differenza (variante meno base) e F5, e la correlazione per rango di `2q-1` con il rendimento di F5 della settimana dopo (descrittiva).
* **Inclinazione ferma**: la base con `q` sempre uguale alla media della variante (separa «stare più comprati» da «scegliere quando»).
* **Settimane spostate**: la serie di `q` spostata in giro di ogni numero di settimane da 4 a N-4 (tutti gli spostamenti, niente sorteggio), sul rendimento composto lineare settimanale dei pesi (senza stop, con spese); si scrive il percentile della variante vera.

## 5. Esame
Base: F5 per A e B, F5 con la tendenza per C. Sul 2022-2024: (1) rendimento composto più alto e in almeno 2 anni su 3; (2) Sharpe non più basso; (3) somma dei giorni in perdita più piccola; (4) discesa oraria 2021-2024 non più profonda di oltre 3 punti; (5) `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` con le 3 varianti nel conto e nessun anno negativo; (6) rendimento vero sopra il 90-esimo percentile delle settimane spostate e sopra l'inclinazione ferma.
**Lettura scritta prima**: per C, se passa 2 e 4 ma non 1, si scrive come «meno rischio», non come «più guadagno», e non va nel paper senza decisione della sessione.
Si riportano anche: rendimento nelle settimane con il Bitcoin oltre +5% e sotto -5%, senza le 5 settimane migliori, peso massimo di una moneta, stop, spese.

## 6. Periodo
Solo fino al 31 dicembre 2024 (`research/VAULT.md`). La famiglia della tendenza ha già aperto il periodo chiuso (275, 278): un'altra apertura la decide il proprietario.

## 7. Conto delle prove e consegna
Famiglia nuova «spostare i due lati del funding con il clima», 3 varianti. `duecentonovantatreesima.py`, `RISULTATI_DUECENTONOVANTATREESIMA.md`, `risultati_duecentonovantatreesima/` (serie di ogni variante e dei controlli), `research/trials/duecentonovantatreesima.csv`. A schermo al massimo 20 righe. Prima del calcolo la verifica di strategy-researcher chiude le ambiguità.

## Chiuso prima del calcolo (sessione principale, 22 dicembre 2026, 20:29 UTC; verifica in `verifica_duecentonovantatreesima.md`)
Le sedici scelte della verifica sono accettate tutte, prima di vedere qualunque rendimento. Le principali:
1. IL-A: tutte le monete dell'universo della settimana, senza 20 chiusure fuori dal conto, «sopra» in senso stretto. IL-B: l'indice della prova 289 con la media dei 20 giorni, domenica compresa; pari = 1/3.
   IL-C: nC e nV sono le monete con peso dopo il filtro; se la regola dei 5 spegne il filtro contano tutte.
2. Pesi: lato comprato × 2q, venduto × 2(1−q), poi × 1,5; le spese del cambio di q le conta il motore. Nessun taglio al 90% per moneta: si riporta quante volte succede.
3. Inclinazione ferma: q = la media del 2022-2024, motore con lo stop. Settimane spostate: le 156 del 2022-2024 ruotate da 4 a 152, netto settimanale senza stop, con la variante vera ricalcolata allo stesso modo.
4. I punti 1-5 dell'esame come nella prova 289; il motore si importa dalle prove 257 e 275.
Cancello 0 passato in verifica: esposizione netta media 129 punti (IL-A), 100 (IL-B), 62 (IL-C), soglia 30.
