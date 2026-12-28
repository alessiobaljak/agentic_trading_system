# Prova 307: il ribilanciamento dei fondi a leva sul Bitcoin nell'ultima ora americana (risultati, 28 dicembre 2026)

## Riepilogo
**Non promettente, tutte e due le varianti.** Nell'ora 15:00-16:00 di New York in media il movimento prosegue di poco (lordo A +0,087%, B +0,062% per operazione),
meno del costo del giro (0,12%): al netto si perde in tutti e due gli anni. Il lordo è più alto di prima della nascita dei fondi, ma la
differenza è dentro circa un errore o poco più (A +0,081% con errore 0,070%; B +0,054% con errore 0,091%): non è una prova che il motivo dei fondi sia vero.
Periodo di sviluppo soltanto; il periodo chiuso non è stato toccato.

## La prova come è scritta e scala di tempo
Scala: 1 ora. File `TRECENTOSETTESIMA.md`, commit e512256 (prime regole cf78644), citato per intero:

> # Prova 307 (HL): il ribilanciamento dei fondi a leva sul Bitcoin all'ora di chiusura americana (idea 332)
> 
> Regole scritte da strategy-scout il 28 dicembre 2026 (giro delle 08:17), rilette e adottate dalla sessione principale **prima di ogni calcolo della prova**.
> 
> ## Perché
> I fondi quotati negli Stati Uniti che promettono il doppio (o il meno doppio) del rendimento **del giorno** devono, ogni sera, comprare dopo
> un giorno di salita e vendere dopo un giorno di discesa, qualunque sia il prezzo, vicino alla chiusura delle 16:00 di New York (che è anche
> l'ora del prezzo di regolamento del future sul Bitcoin di Chicago). Il primo sul Bitcoin, BITX, è quotato dal 27 giugno 2023; poi BITU e SBIT
> (2024). Chi paga: chi tiene il fondo a leva. Nelle azioni e nei future il movimento in giornata si prolunga nell'ultima mezz'ora dove c'è
> questa domanda obbligata (Baltussen, Da, Lammers, Martens, "Hedging demand and market intraday momentum", Journal of Financial Economics
> 2021; https://concretumgroup.com/do-leveraged-etfs-fuel-intraday-trends/). Sul Bitcoin non abbiamo trovato studi. Dubbi: la taglia dei fondi
> rispetto al mercato è piccola (da misurare e scrivere nel rapporto, se i dati del patrimonio sono gratis) e il movimento atteso è poco sopra i costi.
> 
> ## Parenti
> Prova 102 (le prime 23 ore decidono l'ultima ora UTC, 14 monete: non passata; nessun compratore obbligato a quell'ora). Prova 99 (flussi degli
> ETF a pronti, giorno dopo). Domanda nuova: l'ora della chiusura americana, solo nei giorni di grande movimento, con il confronto prima e dopo
> la nascita dei fondi a leva.
> 
> ## Regole
> * Dati: candele a 1 ora di BTCUSDT (`research/src/vault.ore_sviluppo`), funding vero (tra le 20:00/21:00 non ci sono regolamenti: zero).
>   Ora di New York con l'ora legale (`America/New_York`).
> * Giorni: quelli di borsa aperta a New York (esclusi fine settimana, feste della borsa di New York e mezze giornate; elenco scritto nel codice).
> * Segnale alle 15:00 di New York: r = apertura delle 15:00 / apertura delle 16:00 del giorno di borsa precedente - 1.
> * Se |r| > soglia: entrata a mercato all'apertura delle 15:00 nel verso di r, uscita a mercato all'apertura delle 16:00. Esposizione 100% del conto.
> * Costi: 0,05% per lato e scarto 0,01% per lato (0,12% a giro).
> * Periodo di sviluppo: 28 giugno 2023 - 31 dicembre 2024. Il periodo chiuso non si tocca.
> * **Due varianti**: A soglia 2% (principale: più casi), B soglia 3% (la domanda obbligata cresce con il movimento). Nessun'altra; i minuti e le
>   uscite diverse non si provano.
> * Casi contati prima di scrivere (solo il segnale, con le feste ancora dentro): sopra 2% 164 (38 nel 2023, 126 nel 2024; 98 in salita); sopra 3% 103.
> 
> ## Cancelli e confronti (scritti prima)
> * Cancello 0: almeno 100 operazioni per A e 60 per B.
> * Confronto "senza fondi a leva": la stessa regola dal 1° luglio 2020 al 27 giugno 2023. La prova passa solo se il lordo per operazione dopo
>   la nascita dei fondi è maggiore di quello di prima (se era uguale, il motivo dei fondi è falso e non si propone).
> * Da scrivere accanto, senza decidere: lordo nell'ora dopo (16:00-17:00, atteso zero o contrario), solo salite e solo discese, correlazione
>   dei rendimenti mensili con F5, quanto rende nei mesi in cui F5 perde.
> 
> ## Esame
> `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` di `research/programma6/asticella.py` (Sharpe corretto da 0,80 con le
> famiglie, t robusto e settimane efficaci), ogni anno positivo (2023 dal 28 giugno, 2024), t da 3; accanto, non ufficiale, la regola fino al
> 27 novembre. Serie giornaliera con zero nei giorni senza operazioni. Con circa 160 operazioni serve un netto di circa 0,17% a operazione.
> 
> ## Consegna
> `programma7/trecentosettesima.py`, `RISULTATI_TRECENTOSETTESIMA.md`, `risultati_trecentosettesima/`, varianti in `trials/` con `prove.registra`.
> 
> ## Chiuso prima del calcolo (28 dicembre 2026; verifica in `verifica_trecentosettesima.md`, nessun rendimento guardato)
> * **Cancello 0 passato**: dopo i fondi A 159 operazioni (37 nel 2023, 122 nel 2024), B 103 (21 e 82); prima dei fondi A 395, B 271.
> * **Segnale** con la chiusura della candela delle 14:00 di New York, **entrata** all'apertura delle 15:00: l'ordine parte dopo aver visto il prezzo.
> * Il riferimento è l'ultima **seduta intera** alle 16:00 (dopo feste, fine settimana e mezze giornate).
> * Confronto con prima dei fondi: media lorda per operazione, per ogni variante. Se è negativa la variante cade comunque sul netto.
> * La taglia dei fondi non si misura in questa prova («non misurata», fuori dal verdetto).
> * Serie giornaliera dal 28 giugno 2023 al 31 dicembre 2024 con zero nei giorni senza operazioni; settimane composte lunedì-domenica fino al 29 dicembre 2024; A e B insieme nel conto delle prove; F5 = la serie base della prova 24, stesse settimane.

## Implementazione
`research/programma7/trecentosettesima.py` (**non ancora committato**; il registro porta il commit e512256 delle regole). Dati da
`vault.ore_sviluppo("BTCUSDT")`; dalla prova 102 (`quarantesima.py`, non modificata) il calcolo dell'intervallo con ricampionamento dei
giorni; esame `asticella.esame`. Uscite in `research/programma7/risultati_trecentosettesima/` (`risultati.json`, `operazioni_*`,
`operazioni_prima_*`, `giorni_*`, `settimane_*`). Il motore è il conto diretto (una posizione di un'ora, esposizione 100%, nessuna
liquidazione possibile a questa leva, nessun funding fra le 19 e le 21 UTC). Comando: `python3 -m research.programma7.trecentosettesima`
(rilanciarlo aggiunge righe al registro). Seme del ricampionamento: 2026 (quello della prova 102).

## Varianti provate
Due, A e B; nessun'altra; nessuna fallita. Registro: `research/trials/trecentosettesima.csv`.

## Risultati
### Dopo la nascita dei fondi (28 giugno 2023 - 31 dicembre 2024)
| | A (soglia 2%) | B (soglia 3%) |
|---|---|---|
| operazioni | 159 | 103 |
| media lorda per operazione (intervallo al 95%) | +0,087% (-0,007%; +0,181%) | +0,062% (-0,053%; +0,184%) |
| media netta (intervallo al 95%) | -0,033% (-0,127%; +0,061%) | -0,058% (-0,173%; +0,064%) |
| mediana lorda / netta | +0,035% / -0,085% | +0,003% / -0,117% |
| quota in guadagno lorda / netta | 54,7% / 45,9% | 51,5% / 44,7% |
| vincita media / perdita media (nette) | +0,464% / -0,455% | +0,477% / -0,489% |
| composto netto / lordo | -5,39% / +14,49% | -5,96% / +6,41% |
| netto medio senza le 5 migliori | -0,087% | -0,136% |
| ora dopo (16-17), nel verso del segnale, lorda | -0,154% (-0,246%; -0,064%) | -0,161% (-0,285%; -0,040%) |
| salite: operazioni, lordo, netto | 95, +0,092%, -0,028% | 61, +0,016%, -0,104% |
| discese: operazioni, lordo, netto | 64, +0,080%, -0,040% | 42, +0,129%, +0,009% |

| | A (soglia 2%) | B (soglia 3%) |
|---|---|---|
| discesa più grande (serie giornaliera) | -12,13% | -10,26% |
| rendimento composto annuo | -3,59% | -3,98% |
| Sharpe su 365 giorni / su 52 settimane | -0,57 / -0,54 | -0,78 / -0,76 |
| operazioni per seduta intera (376) | 0,42 | 0,27 |
| durata / costo per operazione | 1 ora / 0,12% | 1 ora / 0,12% |
| somma dei costi | 19,1% | 12,4% |

| variante | anno | operazioni | lordo medio | netto medio | composto netto |
|---|---|---|---|---|---|
| A | 2023 | 37 | +0,120% | -0,000% | -0,04% |
| A | 2024 | 122 | +0,077% | -0,043% | -5,36% |
| B | 2023 | 21 | +0,060% | -0,060% | -1,27% |
| B | 2024 | 82 | +0,063% | -0,057% | -4,75% |

### Prima dei fondi (1 luglio 2020 - 27 giugno 2023)
| | A (soglia 2%) | B (soglia 3%) |
|---|---|---|
| operazioni | 395 | 271 |
| media lorda per operazione (intervallo al 95%) | +0,006% (-0,097%; +0,104%) | +0,008% (-0,126%; +0,141%) |
| media netta (intervallo al 95%) | -0,114% (-0,217%; -0,016%) | -0,112% (-0,246%; +0,021%) |
| mediana lorda / netta | -0,014% / -0,134% | -0,010% / -0,130% |
| quota in guadagno lorda / netta | 48,9% / 41,5% | 49,4% / 42,4% |
| vincita media / perdita media (nette) | +0,621% / -0,636% | +0,699% / -0,710% |
| composto netto / lordo | -37,55% / +0,35% | -27,47% / +0,43% |
| netto medio senza le 5 migliori | -0,163% | -0,182% |
| ora dopo (16-17), nel verso del segnale, lorda | -0,016% (-0,104%; +0,073%) | +0,040% (-0,079%; +0,160%) |
| salite: operazioni, lordo, netto | 206, +0,015%, -0,105% | 142, +0,021%, -0,099% |
| discese: operazioni, lordo, netto | 189, -0,004%, -0,124% | 129, -0,007%, -0,127% |

| variante | anno | operazioni | lordo medio | netto medio | composto netto |
|---|---|---|---|---|---|
| A | 2020 | 50 | -0,066% | -0,186% | -8,93% |
| A | 2021 | 163 | -0,036% | -0,156% | -23,21% |
| A | 2022 | 130 | +0,034% | -0,086% | -11,14% |
| A | 2023 | 52 | +0,137% | +0,017% | +0,49% |
| B | 2020 | 30 | -0,089% | -0,209% | -6,10% |
| B | 2021 | 127 | -0,073% | -0,193% | -22,40% |
| B | 2022 | 85 | +0,105% | -0,015% | -1,75% |
| B | 2023 | 29 | +0,178% | +0,058% | +1,32% |

### Confronto richiesto dalle regole (lordo dopo maggiore di prima)
| | A (soglia 2%) | B (soglia 3%) |
|---|---|---|
| dopo meno prima, lordo per operazione | +0,081% | +0,054% |
| errore della differenza | 0,070% | 0,091% |
| maggiore (alla lettera) | sì | sì |

Alla lettera passato; non decide, perché il netto è negativo.

## Esame
Mazzo: 763 serie più 48 senza serie, 255 famiglie, 198 in V, deviazione 0,575. A e B stanno in una famiglia a sé.

| | A (soglia 2%) | B (soglia 3%) |
|---|---|---|
| cancello 0 (almeno 100 e 60 operazioni) | passato | passato |
| Sharpe annuo sulle settimane | -0,54 | -0,77 |
| settimane usate / efficaci | 77 / 80 | 77 / 85 |
| t robusto (serve 3) | -0,68 | -0,98 |
| probabilità che non sia fortuna (serve 0,80) | 0,0039 | 0,0012 |
| 2023 (media delle settimane per 52) | -0,04% | -2,64% |
| 2024 | -5,21% | -4,68% |
| non ufficiale: regola fino al 27 novembre, t / probabilità | -0,66 / 0,0009 | -0,93 / 0,0004 |
| non ufficiale: 13 ritardi, t / probabilità | -0,74 / 0,0018 | -0,95 / 0,0017 |
| non ufficiale: senza incasso fisso, probabilità | 0,0039 | 0,0012 |
| esito | non promettente | non promettente |

## Accanto, senza decidere: F5 (serie base della prova 24, stesse settimane)
| | A (soglia 2%) | B (soglia 3%) |
|---|---|---|
| mesi confrontati | 19 | 19 |
| correlazione mensile / settimanale | 0,41 / 0,21 | 0,54 / 0,34 |
| mesi in cui F5 perde (media di F5) | 9 (-5,72%) | 9 (-5,72%) |
| media mensile della prova in quei mesi | -0,67% | -0,99% |
| composto della prova in quei mesi | -5,98% | -8,61% |
| mesi positivi della prova fra quelli | 3 | 2 |
| media mensile della prova negli altri mesi | +0,08% | +0,29% |

La prova perde anche nei mesi in cui perde F5: non fa da compagna.

## Variante migliore e sensibilità
A (soglia 2%) perde un po' meno per operazione. Alzare la soglia non aumenta il lordo (B più basso di A), al contrario di quanto atteso
se la domanda obbligata crescesse con il movimento; la differenza però è piccola rispetto agli intervalli.

## Anomalie e possibili errori di motore o dati
Nessun errore di motore o di dati trovato: conteggi uguali alla verifica, nessuna candela mancante. Cose che non tornano con l'idea:
- L'ora dopo (16:00-17:00) va nel verso **contrario** al segnale più di quanto l'ora 15-16 vada a favore: A -0,154%, B -0,161%, con intervalli
  tutti sotto zero; prima dei fondi non si vedeva. Le regole lo prevedevano ("zero o contrario"). È una misura descrittiva, non provata.
- Il lordo positivo di A è piccolo e il suo intervallo comprende lo zero (-0,007%; +0,181%).
- Il 2023 di A è quasi a zero al netto (-0,0004% per operazione): resta non positivo.
- La taglia dei fondi rispetto al mercato: **non misurata** (deciso prima del calcolo).
- Il periodo "prima" potrebbe non essere del tutto senza fondi da ribilanciare (un inverso semplice negli Stati Uniti da giugno 2022 e
  fondi a leva in Canada dal 2021, per quanto ne so, non verificato).

## Varianti non previste che proporrei (non eseguite)
Nessuna. L'inversione nell'ora dopo è stata vista guardando i risultati e dopo i costi lascerebbe pochissimo: provarla qui sarebbe
adattare la regola ai dati.

## Domande aperte
Nessuna sulle regole. Per la sessione principale: registro condiviso, commit del codice e dei risultati, e (se si vuole) l'aggiunta di
"307 A" e "307 B" al mazzo dell'esame.

## Letture delle regole scelte
Quelle chiuse prima del calcolo (sezione nelle regole) e, in più: settimane composte (messaggio della sessione principale); anno di una
settimana = anno del lunedì; mesi per il confronto con F5 assegnati secondo il lunedì, con giugno 2023 (una settimana senza operazioni)
dentro; l'intervallo e l'errore della differenza ricampionando i giorni (errore semplice delle due medie, indipendenti); salite e discese
secondo il segno del segnale; "lordo" dell'ora dopo nel verso del segnale, senza costi; le settimane ferme iniziali tolte dall'esame come
per ogni prova (79 passate, 77 usate).
