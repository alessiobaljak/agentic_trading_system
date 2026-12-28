# Prova 307 (HL): il ribilanciamento dei fondi a leva sul Bitcoin all'ora di chiusura americana (idea 332)

Regole scritte da strategy-scout il 28 dicembre 2026 (giro delle 08:17), rilette e adottate dalla sessione principale **prima di ogni calcolo della prova**.

## Perché
I fondi quotati negli Stati Uniti che promettono il doppio (o il meno doppio) del rendimento **del giorno** devono, ogni sera, comprare dopo
un giorno di salita e vendere dopo un giorno di discesa, qualunque sia il prezzo, vicino alla chiusura delle 16:00 di New York (che è anche
l'ora del prezzo di regolamento del future sul Bitcoin di Chicago). Il primo sul Bitcoin, BITX, è quotato dal 27 giugno 2023; poi BITU e SBIT
(2024). Chi paga: chi tiene il fondo a leva. Nelle azioni e nei future il movimento in giornata si prolunga nell'ultima mezz'ora dove c'è
questa domanda obbligata (Baltussen, Da, Lammers, Martens, "Hedging demand and market intraday momentum", Journal of Financial Economics
2021; https://concretumgroup.com/do-leveraged-etfs-fuel-intraday-trends/). Sul Bitcoin non abbiamo trovato studi. Dubbi: la taglia dei fondi
rispetto al mercato è piccola (da misurare e scrivere nel rapporto, se i dati del patrimonio sono gratis) e il movimento atteso è poco sopra i costi.

## Parenti
Prova 102 (le prime 23 ore decidono l'ultima ora UTC, 14 monete: non passata; nessun compratore obbligato a quell'ora). Prova 99 (flussi degli
ETF a pronti, giorno dopo). Domanda nuova: l'ora della chiusura americana, solo nei giorni di grande movimento, con il confronto prima e dopo
la nascita dei fondi a leva.

## Regole
* Dati: candele a 1 ora di BTCUSDT (`research/src/vault.ore_sviluppo`), funding vero (tra le 20:00/21:00 non ci sono regolamenti: zero).
  Ora di New York con l'ora legale (`America/New_York`).
* Giorni: quelli di borsa aperta a New York (esclusi fine settimana, feste della borsa di New York e mezze giornate; elenco scritto nel codice).
* Segnale alle 15:00 di New York: r = apertura delle 15:00 / apertura delle 16:00 del giorno di borsa precedente - 1.
* Se |r| > soglia: entrata a mercato all'apertura delle 15:00 nel verso di r, uscita a mercato all'apertura delle 16:00. Esposizione 100% del conto.
* Costi: 0,05% per lato e scarto 0,01% per lato (0,12% a giro).
* Periodo di sviluppo: 28 giugno 2023 - 31 dicembre 2024. Il periodo chiuso non si tocca.
* **Due varianti**: A soglia 2% (principale: più casi), B soglia 3% (la domanda obbligata cresce con il movimento). Nessun'altra; i minuti e le
  uscite diverse non si provano.
* Casi contati prima di scrivere (solo il segnale, con le feste ancora dentro): sopra 2% 164 (38 nel 2023, 126 nel 2024; 98 in salita); sopra 3% 103.

## Cancelli e confronti (scritti prima)
* Cancello 0: almeno 100 operazioni per A e 60 per B.
* Confronto "senza fondi a leva": la stessa regola dal 1° luglio 2020 al 27 giugno 2023. La prova passa solo se il lordo per operazione dopo
  la nascita dei fondi è maggiore di quello di prima (se era uguale, il motivo dei fondi è falso e non si propone).
* Da scrivere accanto, senza decidere: lordo nell'ora dopo (16:00-17:00, atteso zero o contrario), solo salite e solo discese, correlazione
  dei rendimenti mensili con F5, quanto rende nei mesi in cui F5 perde.

## Esame
`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` di `research/programma6/asticella.py` (Sharpe corretto da 0,80 con le
famiglie, t robusto e settimane efficaci), ogni anno positivo (2023 dal 28 giugno, 2024), t da 3; accanto, non ufficiale, la regola fino al
27 novembre. Serie giornaliera con zero nei giorni senza operazioni. Con circa 160 operazioni serve un netto di circa 0,17% a operazione.

## Consegna
`programma7/trecentosettesima.py`, `RISULTATI_TRECENTOSETTESIMA.md`, `risultati_trecentosettesima/`, varianti in `trials/` con `prove.registra`.

## Chiuso prima del calcolo (28 dicembre 2026; verifica in `verifica_trecentosettesima.md`, nessun rendimento guardato)
* **Cancello 0 passato**: dopo i fondi A 159 operazioni (37 nel 2023, 122 nel 2024), B 103 (21 e 82); prima dei fondi A 395, B 271.
* **Segnale** con la chiusura della candela delle 14:00 di New York, **entrata** all'apertura delle 15:00: l'ordine parte dopo aver visto il prezzo.
* Il riferimento è l'ultima **seduta intera** alle 16:00 (dopo feste, fine settimana e mezze giornate).
* Confronto con prima dei fondi: media lorda per operazione, per ogni variante. Se è negativa la variante cade comunque sul netto.
* La taglia dei fondi non si misura in questa prova («non misurata», fuori dal verdetto).
* Serie giornaliera dal 28 giugno 2023 al 31 dicembre 2024 con zero nei giorni senza operazioni; settimane composte lunedì-domenica fino al 29 dicembre 2024; A e B insieme nel conto delle prove; F5 = la serie base della prova 24, stesse settimane.
