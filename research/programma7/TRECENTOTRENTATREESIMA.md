# Prova 333 (idea 378): la tendenza del rapporto Ether / Bitcoin (comprare uno, vendere l'altro)

Scritta da strategy-scout il 30 dicembre 2026, **prima di ogni calcolo di rendimento**. Richiesta del proprietario: «cerca subito strategie che guadagnano quando F5 perde».
Sigla della prova: **EB**. Famiglia: tendenza relativa fra le due monete grandi.

## Perché (scritto prima)
Il denaro nel mercato delle criptovalute si sposta lentamente dal Bitcoin alle altre monete e torna indietro: chi compra Ether o esce da lui (fondi, tesorerie, piccoli risparmiatori) lo fa per settimane, non in un giorno. Il rapporto fra i due prezzi ha quindi tratti lunghi nello stesso verso.
Chi perde dall'altra parte: chi ribilancia contro il movimento (vende il più forte e compra il più debole) durante un tratto lungo. F5 soffre quando le monete non Bitcoin salgono tutte più del Bitcoin: in quei momenti l'Ether tende a salire più del Bitcoin, e la regola, se ha già girato, è
comprata di Ether. Le altre volte guadagna o perde per conto suo. Fonti: Liu e Tsyvinski, «Risks and Returns of Cryptocurrency» (Review of Financial Studies, 2021: il momento da 1 a 4 settimane); Zarattini, Pagani e Barbon, Swiss Finance Institute 2025 (più orizzonti insieme; l'uso sul rapporto è nostro, non loro).

Parenti (solo nomi): 127 (rotazione fra indice delle altre monete e Bitcoin), 184 (tendenza a più orizzonti su monete), 288 e 295 (contratto sulla dominanza del Bitcoin), 289 (tendenza della moneta contro il Bitcoin come filtro), 40 (coppie che tornano indietro: qui il contrario).
La domanda diversa: **una sola coppia, Ether contro Bitcoin, seguita nel verso in cui va**, con due contratti liquidi.

## Dati
* 2021-2024: `research.src.vault.pannello_sviluppo()`, colonne `ETHUSDT` e `BTCUSDT`, apertura, massimo, minimo, chiusura e funding giornalieri dei contratti perpetui. Nessuno scarico.
* 2018-2020 (secondo controllo): `research/programma7/trecentotrentaduesima.py`, funzione `pannello()`, colonne `ETHUSDT` e `BTCUSDT` (a pronti). Il ricercatore verifica che il rapporto fra le due chiusure coincida con la coppia ETH/BTC e lo scrive. Nessuno scarico.

## Segnale
`r(d) = logaritmo(chiusura Ether / chiusura Bitcoin)` del giorno d (chiusura alle 00:00 UTC). La posizione `p` vale +1 (comprato Ether, venduto Bitcoin), -1 (il contrario) o una frazione. Si usa solo la storia fino a d.

Tre varianti fisse:
* **A, 4 settimane, decisa il lunedì**: `p = segno(r(domenica) - r(28 giorni prima))`, decisa sulla chiusura della domenica e tenuta fino alla successiva. Perché: 4 settimane è l'orizzonte del momento di Liu e Tsyvinski; una decisione a settimana spende poco.
* **B, più orizzonti, ogni giorno**: `p = media dei segni di r(d) - r(d-k)` per k = 10, 20, 40, 80 giorni (vale -1, -0,5, 0, 0,5 o 1). Perché: non si sceglie un solo orizzonte; 10-80 raddoppiando copre da due settimane a tre mesi.
* **C, rottura a 20 giorni**: `p = +1` se r(d) supera il massimo delle 20 chiusure precedenti (d escluso), `-1` se scende sotto il minimo; altrimenti resta com'era. Perché: la rottura a 20 giorni delle «tartarughe», regola pubblica e senza scelte nostre; entra una volta e cambia poco.

## Esecuzione, capitale, costi
* Ordine a mercato all'apertura del giorno d+1. Gambe: **50% del conto ciascuna** quando |p| = 1 (esposizione totale 100%), in proporzione a |p| altrimenti.
* Le gambe si riportano al peso ogni lunedì e a ogni cambio di `p`; fra un cambio e l'altro restano le quantità.
* Conto da **1.000 USDT**, minimo d'ordine 100 USDT sul contratto Bitcoin e 20 sull'Ether (il ricercatore controlla i valori di Binance e li scrive). Un aggiustamento sotto il minimo si salta, non si arrotonda in su, e si conta. Un'apertura si fa sulle due gambe o su nessuna.
* Costi: 0,05% a mercato, scarto 0,01% (tutte e due sono fra le monete con lo scarto basso), funding vero per giorno (chi è comprato paga il positivo). Nel 2018-2020 a pronti non c'è funding né vendita allo scoperto vera: stessi costi, funding zero, e accanto il conto con i costi «di allora»
  della 332 (0,10% e 0,05% di scarto); si dice che è un controllo del segnale, non di un conto che si poteva fare.

## Quanti casi (contati il 30 dicembre, senza rendimenti)
Giorni comprato / venduto Ether e numero di cambi di posizione, per anno:

| anno | A comprato/venduto, cambi | B comprato/venduto/piatto, cambi | C comprato/venduto, cambi |
|---|---|---|---|
| 2018 | 120/245, 8 | 93/216/56, 78 | 111/254, 6 |
| 2019 | 145/220, 11 | 83/207/75, 89 | 151/214, 11 |
| 2020 | 203/163, 12 | 170/118/78, 86 | 224/142, 10 |
| 2021 | 237/128, 11 | 210/81/74, 105 | 239/126, 10 |
| 2022 | 162/203, 11 | 125/170/70, 117 | 149/216, 10 |
| 2023 | 126/239, 18 | 54/222/89, 129 | 153/212, 15 |
| 2024 | 112/254, 18 | 89/231/46, 102 | 121/245, 15 |

## Controlli scritti prima
1. **Una barra di ritardo**: stessa posizione eseguita all'apertura di d+2.
2. **Il motivo è il rapporto?** Le stesse tre regole applicate al solo Bitcoin e al solo Ether (comprato o venduto, esposizione 100%): se il rapporto non fa meglio di quello che farebbe la tendenza di una delle due monete, va detto.
3. **Il caso**: 200 spostamenti circolari della serie di `p` dentro ogni anno (seme 378); si riporta in che percentile cade il netto vero.
4. Netto senza le 5 giornate migliori.
5. **Quando scatta tutto insieme / crolla il mercato**: peggiore giorno, settimana e calo massimo, anche ai prezzi peggiori della giornata (massimo di una gamba e minimo dell'altra); margine usato; con esposizione 100% non c'è liquidazione, lo si verifica.

## Esame
* Da sola: `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`, serie settimanale 2021-2024 (lunedì-domenica). Netto positivo, ogni anno positivo, t robusto da 3, probabilità da 0,80.
* Come compagna: 80% base e 20% strategia ogni lunedì, basi F5, F5 con la tendenza e G1, funzione `compagna` di `research/programma7/trecentocinquesima.py`, basi lette come in `research/programma7/trecentodiciottesima.py`. Si riporta il rendimento medio nelle settimane in cui F5 perde più del 5%, perde meno del 5% e nelle altre.
* Il 2018-2020 non entra nell'esame: **prima di proporre il periodo chiuso** la variante promossa deve avere netto positivo sul 2018-2020. Il 2025-2026 resta chiuso.

## Cosa si consegna
Per variante e per anno: netto, lordo, spese, funding, cambi, durata media di una posizione, quota di operazioni vinte, vincita e perdita medie, perdite peggiori, i cinque controlli, i due esami. Codice `research/programma7/trecentotrentatreesima.py`, risultati in `risultati_trecentotrentatreesima/`.

## Aggiunto dalla sessione principale prima di ogni calcolo
* **I tre gruppi di settimane**: F5 sotto −5%, da −5% a sotto 0, da 0 in su, con la serie settimanale della base F5 usata dalla funzione della compagna. Se nel primo gruppo la strategia non guadagna in media, come compagna è un no.
* **Il 2018-2020** si calcola nello stesso giro del 2021-2024 e si riporta accanto, con i costi di allora: una variante con il netto negativo su quegli anni non va verso il periodo chiuso, qualunque sia il resto.
* **Il periodo chiuso**: si apre solo se una variante passa (da sola, o come compagna di almeno una base), ha il 2018-2020 positivo e il revisore dà PASS; stesso codice, una volta sola, la variante con il guadagno di Sharpe più alto. Passa se il netto della strategia da sola è positivo nel 2025 e nel 2026 e, come compagna, se la miscela batte in Sharpe la base da sola e
  la base con il 20% di Bitcoin, con discesa non peggiore della base.
* **Buco del 2022** (backlog P72): pannello com'è; se una variante passa, o manca un solo criterio con una base, si rifà con i giorni pieni prima della revisione.

## Chiuso prima del calcolo
Verifica di strategy-researcher del 30 dicembre 2026, senza rendimenti; scelte adottate dalla sessione principale prima del calcolo. Dove precisano il testo sopra, valgono queste. Cancello: la tabella dei casi torna esatta (posizione contata sul giorno del segnale).

1. **Minimi**: 100 USDT Bitcoin e 20 Ether, anche nel 2018-2020; niente passo di quantità. Sotto il minimo si salta la gamba; aperture e inversioni su due gambe o nessuna; chiusure intere sempre eseguite.
2. **Capitale** composto, 1.000 USDT all'inizio di ognuno dei due periodi; gamba = 50% × |p| × capitale all'apertura; settimana = valore alla chiusura di domenica su quella prima; ultima posizione chiusa a fine periodo con le spese. 208 settimane dal 4 gennaio 2021, 156 dal 1° gennaio 2018.
3. **2018-2020** positivo = somma dei tre anni con i costi di allora; quelli normali accanto. Il conto ai prezzi peggiori lì non si calcola.
4. **Operazione** = tratto con `p` dello stesso verso e diverso da zero; «cambi» = ogni variazione di `p`. Segno zero: `p` = 0.
5. **Spostamenti circolari**: `p` giornaliero spostato di un numero intero di giorni estratto per anno, seme 378, conto rifatto con spese e funding.
6. **Solo Bitcoin e solo Ether**: stesse regole sul logaritmo della chiusura, esposizione 100% × |p|; il rapporto «fa meglio» con lo Sharpe più alto di tutte e due; solo informativo.
7. **Senza le 5 giornate migliori**: rendimenti azzerati e settimane rifatte. Prezzi peggiori: comprata al minimo e venduta al massimo.
8. **Esame** con `base=({}, [])`; **compagna** e basi come nella 318.
9. **Gruppi** su F5: media del primo pari o sotto zero = no come compagna.
10. **Variante per il periodo chiuso**: fra le promosse con il 2018-2020 positivo, il guadagno di Sharpe più alto fra le basi superate.
