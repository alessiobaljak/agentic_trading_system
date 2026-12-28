# Prova 307: verifica delle regole prima del calcolo (28 dicembre 2026)

Regole: `research/programma7/TRECENTOSETTESIMA.md`, commit `cf78644` (28 dicembre 2026, 08:25 UTC). Calcolati **solo il segnale e i
conteggi**: nessun rendimento dell'ora 15:00-16:00 di New York calcolato né guardato. Nessun dato dopo il 31 dicembre 2024 usato nei conti.
Nessuna variante registrata, nessun commit, motori e caricatori non toccati.

## Esito

Le regole sono eseguibili dopo la chiusura delle quattro domande in fondo (tutte con una scelta proposta; nessuna cambia in modo
apprezzabile il numero di operazioni). Il cancello 0 è superato.

## Cancello 0 (feste e mezze giornate già tolte, lettura letterale)

| periodo | soglia | operazioni | in salita | per anno | giorni con segnale calcolabile |
|---|---|---|---|---|---|
| dopo (28/6/2023 - 31/12/2024) | A 2% | **159** (serve 100) | 95 | 2023: 37; 2024: 122 | 376 |
| dopo | B 3% | **103** (serve 60) | 61 | 2023: 21; 2024: 82 | 376 |
| prima (1/7/2020 - 27/6/2023) | A 2% | 395 | 206 | 50, 163, 130, 52 (2020-2023) | 748 |
| prima | B 3% | 271 | 142 | 30, 127, 85, 29 | 748 |

Prima operazione dopo la nascita dei fondi: 13 luglio 2023 (A e B). Nessuna operazione il 30 e 31 dicembre 2024. Delle operazioni "dopo",
47 (A) e 35 (B) hanno come riferimento un giorno che non è il giorno di calendario precedente (fine settimana o festa).

## Controlli chiusi

1. **Ora di New York e candele UTC.** Con `America/New_York` le 15:00 sono le 19:00 UTC (ora legale) o le 20:00 UTC (ora solare); l'uscita
   alle 20:00 o 21:00 UTC. Le candele orarie UTC cadono esattamente su queste ore. Ogni ora si converte dal giorno locale, senza scarti fissi.
2. **Feste della borsa di New York 2020-2024** (47, da scrivere nel codice):
   - 2020: 01-01, 01-20, 02-17, 04-10, 05-25, 07-03, 09-07, 11-26, 12-25
   - 2021: 01-01, 01-18, 02-15, 04-02, 05-31, 07-05, 09-06, 11-25, 12-24
   - 2022: 01-17, 02-21, 04-15, 05-30, 06-20, 07-04, 09-05, 11-24, 12-26
   - 2023: 01-02, 01-16, 02-20, 04-07, 05-29, 06-19, 07-04, 09-04, 11-23, 12-25
   - 2024: 01-01, 01-15, 02-19, 03-29, 05-27, 06-19, 07-04, 09-02, 11-28, 12-25
3. **Mezze giornate** (chiusura alle 13:00, 9): 2020-11-27, 2020-12-24, 2021-11-26, 2022-11-25, 2023-07-03, 2023-11-24, 2024-07-03,
   2024-11-29, 2024-12-24.
   Fonte e controllo: l'elenco viene dal calendario pubblicato dalla borsa di New York, scritto a memoria (la pagina della borsa non ha
   risposto da qui). Le sedute risultanti (1.258) coincidono **data per data** con i giorni di SPY in
   `stock/ricerca/prova_111/risultati/serie_SPY.csv` (solo la colonna delle date, letta e non modificata), e le 9 mezze giornate compaiono
   fra quelle di `stock/ricerca/prova_038/risultati/risultati.json`. Restano 1.249 sedute intere.
4. **Dopo un fine settimana o una festa**: il riferimento è l'apertura delle 16:00 dell'ultima seduta intera (venerdì 16:00 per il lunedì),
   quindi il segnale copre anche il fine settimana. È la lettura letterale ed è coerente con un fondo che misura il giorno di borsa.
5. **Funding.** Archivio di BTCUSDT, luglio 2020 - dicembre 2024: 4.935 regolamenti, tutti alle 00, 08 e 16 UTC. Nessuno fra le 19 e le 21
   UTC, né in ora legale né in ora solare. Funding della prova: zero.
6. **Buchi delle candele.** `vault.ore_sviluppo("BTCUSDT")`, luglio 2020 - dicembre 2024: **zero ore mancanti**. I buchi del backlog P65
   (26-27 febbraio e 1-2 aprile 2022) non toccano il Bitcoin in questa serie. Nessun giorno senza segnale, nessuna uscita mancante.
7. **Costi.** 0,06% per lato (uguale a `seconda.costi_moneta` per BTCUSDT); netto = verso per lordo meno 0,12%.
8. **Parente 102** (`programma7/quarantesima.py`): si riusano `bootstrap_giorni` e lo schema della serie giornaliera e settimanale
   (`prima.per_settimana`, somma dei giorni). `operazioni_moneta` è fatta per le 23 ore UTC e va riscritta in `trecentosettesima.py`.
9. **"Lordo maggiore di prima"**: si legge alla lettera, media del lordo per operazione (con il verso del segnale) dopo strettamente
   maggiore di quella di prima, **per ogni variante con la sua soglia**. Se sono tutti e due negativi e "dopo" è meno negativo, il
   confronto risulta formalmente passato, ma la prova è bocciata comunque perché il netto non è positivo. La condizione è necessaria, mai
   sufficiente. Accanto, senza decidere, si scrive la differenza con il suo errore.

## Esame con una storia corta

`asticella.esame` **accetta** la serie. Provato con una serie finta (rumore casuale, seme 307) sulle settimane dal 26 giugno 2023 al 23
dicembre 2024: 79 settimane passate, 77 usate (le settimane ferme iniziali vengono tolte da `asticella.periodo`), 81 efficaci (rapporto
1,06: possono superare quelle vere), 255 famiglie, 198 in V, deviazione di V 0,579. La correlazione fra serie chiede 52 settimane in
comune: ci sono.

Quanto è alta l'asticella con 77 settimane (rapporto 1, rendimenti normali): Sharpe annuo almeno **2,47** per il t da 3 e **2,36** per la
probabilità 0,80. Decide il t.

La settimana di lunedì 30 dicembre 2024 finisce nel 2025 e `vault.controlla_serie` la rifiuta: la serie settimanale si ferma alla settimana
del 23 dicembre (29 dicembre), come nelle prove 257, 259 e 262. Il 30 e 31 dicembre non hanno operazioni, quindi non si perde niente.
L'anno di una settimana è quello del lunedì; nessuna settimana della serie sposta operazioni da un anno all'altro.

## Note (non bloccanti)

- Il confronto "prima dei fondi a leva" potrebbe non essere del tutto senza fondi a leva: per quanto ne so (non verificato qui) un fondo
  inverso semplice sul Bitcoin esiste negli Stati Uniti da giugno 2022 (BITI), anch'esso da ribilanciare ogni giorno, e fondi a leva in
  Canada dal 2021. Non cambia la regola; va scritto nel rapporto.
- I casi scritti nelle regole (164, con le feste dentro) diventano 159 senza feste e mezze giornate.

## Domande aperte, con la scelta proposta

1. **Segnale ed entrata allo stesso prezzo.** Le regole dicono segnale calcolato con l'apertura delle 15:00 ed entrata alla stessa
   apertura: non è eseguibile alla lettera (il prezzo si conosce quando è già passato). **Proposta (severa):** segnale con la **chiusura
   della candela delle 14:00** (l'ultimo prezzo noto alle 15:00) ed entrata all'apertura delle 15:00. Sul periodo dopo e su quello prima,
   A e B: stessi giorni e stessi versi della lettura letterale (zero differenze). Il ritardo di un minuto non si propone: userebbe i minuti,
   che le regole escludono.
2. **Giorno precedente dopo una mezza giornata.** Il riferimento è l'ultima seduta **intera** alle 16:00, oppure la mezza giornata (alle
   16:00 o alle 13:00, ora della sua chiusura vera)? **Proposta:** la lettera delle regole, ultima seduta intera alle 16:00. Le altre due
   letture cambiano al massimo un'operazione "dopo" per variante (due giorni in tutto per A con la mezza giornata alle 16:00).
3. **Taglia dei fondi rispetto al mercato.** Le regole chiedono di misurarla "se i dati del patrimonio sono gratis": chi esegue la prova
   non scarica dati. **Proposta:** nel rapporto "non misurata"; se serve, la procura la sessione principale senza che conti nel verdetto.
4. **Serie per l'esame e confronto con F5.** **Proposta:** serie giornaliera su tutti i giorni di calendario dal 28 giugno 2023 al 31
   dicembre 2024 (zero senza operazioni); settimanale = somma dei giorni, fino al 29 dicembre 2024; A e B passate insieme a
   `esame` come "307 A" e "307 B"; per F5 la serie "24 F5" del mazzo tagliata al 29 dicembre 2024, mesi assegnati secondo il lunedì della
   settimana, per tutte e due le serie.
