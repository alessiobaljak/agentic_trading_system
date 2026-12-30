# Prova 315: ordine in attesa attorno al pagamento del funding estremo (solo 2021-2024)

## Riepilogo

**Nessuna delle tre varianti è promettente**: tutte perdono, tutte con netto non positivo, t robusto sotto 3 e probabilità sotto 0,80. Il periodo chiuso non va aperto.

| variante | netto 2021-2024 | 2021 | 2022 | 2023 | 2024 | t robusto | probabilità | discesa più grande | esame |
|---|---|---|---|---|---|---|---|---|---|
| A | -13.5% | -0.2% | -4.7% | -8.0% | -1.3% | -0.81 | 0.22 | -25.9% | non promettente |
| B | -45.0% | -32.1% | +1.6% | -5.3% | -15.8% | -3.45 | 0.00 | -45.0% | non promettente |
| C | -16.4% | -7.3% | +3.9% | -5.2% | -8.6% | -1.31 | 0.11 | -19.7% | non promettente |

Gli anni in tabella sono sul conto composto. L'esame usa le settimane (media per 52); il segno degli anni è lo stesso.

## La prova come è scritta, e scala di tempo

Regole: `research/programma7/TRECENTOQUINDICESIMA.md` (commit 3643bfa, punti chiusi in 5e3a147). Citate:

## Evento e ordine
`T` = ora del regolamento. `F_prima` = tasso del regolamento precedente della stessa moneta (già pagato, quindi noto). `F_T` = tasso pagato a `T` (noto solo a `T`).
Distanza `d = |F| + s`: un'ora normale non deve riempirci; serve un'ora normale più quello che chi scappa è disposto a perdere. `P0` = chiusura del minuto di riferimento.

| | A (prima, si tiene oltre il pagamento) | B (dopo) | C (prima, si chiude prima del pagamento) |
|---|---|---|---|
| Evento | `\|F_prima\|` ≥ 0,10% | `\|F_T\|` ≥ 0,10% | come A |
| `F` in `d` | `F_prima` | `F_T` | `F_prima` |
| `P0` | chiusura del minuto che finisce a T−60 | chiusura del minuto che finisce a T | come A |
| Ordine attivo | da T−60 a T | da T+1 minuto a T+60 | da T−60 a T−5 |
| Funding positivo | compra a `P0×(1−d)` | vende allo scoperto a `P0×(1+d)` | compra a `P0×(1−d)` |
| Funding negativo | vende allo scoperto a `P0×(1+d)` | compra a `P0×(1−d)` | vende allo scoperto a `P0×(1+d)` |
| Uscita a tempo (a mercato) | T+60 | T+120 | T−3 minuti |

## Uscita (uguale nelle tre)
* **Obiettivo**: ordine limite al prezzo `P0` (si torna dov'era il prezzo), contato **al livello**, mai a un'apertura più favorevole; riempito solo se il prezzo passa oltre.
* **Stop a mercato** a distanza `d` oltre il prezzo d'entrata, con scarto; se il minuto apre già oltre lo stop, al prezzo d'apertura.
* **A tempo**: all'apertura del minuto che comincia all'ora scritta sopra.

Scala: candele da 1 minuto. Valgono i 15 punti di «Chiuso prima del calcolo» del file di regole.

## Implementazione

* Codice: `research/programma7/trecentoquindicesima.py` (non ancora committato; `scarica`, `calcola`, `registra`).
* Dati: `vault.pannello_sviluppo()`, regolamenti dell'archivio mensile tagliati al 31 dicembre 2024, 4.894 file al minuto su 4.896 (222 monete) in `research/data/p315`. Nessun file dal 2025 scaricato. Nessuna estrazione a caso nel calcolo (seme 0).
* Cancello (`risultati_trecentoquindicesima/cancello.json`): conteggi identici a quelli scritti (scarto 0); eventi senza candele al massimo 0,63% in un anno (limite 5%).
* Controllo a campione con codice separato: 300 operazioni per variante, nessuna differenza in minuto d'entrata, uscita, prezzo e tipo (controlla il percorso dei prezzi, non costi e funding).
* Risultati completi: `research/programma7/risultati_trecentoquindicesima/` (`misure.json`, `settimane_*.csv.gz`, `giorni_*.csv.gz`, `entrate_*.csv.gz`).

## Varianti provate

Tre (A, B, C), registrate in `research/trials/trecentoquindicesima.csv`. Ritardo, riempimento severo e riferimento sono controlli, non varianti.

## Risultati

Lordo, spese (commissioni e scarto) e funding sono somme dei contributi giornalieri sul capitale: non si sommano esattamente al netto composto.

### Variante A

| anno | netto | lordo | spese | funding | messi | riempiti | durata media (minuti) | vinte | vincita media | perdita media | obiettivo / stop / tempo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -0.2% | +19.1% | 7.6% | -11.1% | 2082 | 564 | 35 | 53.7% | 1.8% | -2.1% | 258 / 232 / 74 |
| 2022 | -4.7% | +5.8% | 4.7% | -5.5% | 1267 | 339 | 35 | 50.1% | 1.7% | -1.8% | 142 / 145 / 52 |
| 2023 | -8.0% | +6.1% | 3.6% | -10.6% | 1107 | 261 | 34 | 48.3% | 1.3% | -1.5% | 108 / 111 / 42 |
| 2024 | -1.3% | +4.5% | 3.0% | -2.8% | 821 | 220 | 32 | 50.5% | 1.6% | -1.7% | 99 / 96 / 25 |

Tutto il periodo: netto -13.5%; 5277 ordini messi, 1385 riempiti; uscite obiettivo 608, stop 584, tempo 193; Sharpe annuo su 52 settimane -0.41; netto annuo -3.5%; costo medio per operazione 0.068% del valore dell'ordine.
Discesa più grande: -25.9% sui giorni, -25.0% sulle settimane, -26.4% ai prezzi peggiori. Esposizione massima 1.00 volte il capitale. Ordini sotto il minimo: 0. Saltati: {'manca s': 10, 'manca il minuto di riferimento': 10}. Regolamenti attraversati: 675.

Perdite peggiori (sul valore dell'ordine; sul conto è un quinto): SRMUSDT 2022-11-14 23:06 -7.3% (stop); DOGEUSDT 2021-02-04 15:21 -6.9% (stop); BELUSDT 2022-05-30 07:45 -6.6% (stop); OMGUSDT 2021-11-11 13:53 -5.7% (stop); SOLUSDT 2022-11-10 03:06 -5.0% (stop).

Funding positivo e negativo (somma dei contributi sul conto): negativo (venduto): 934 operazioni, -23.2%; positivo (comprato): 451 operazioni, +10.0%. Lato e segno del funding coincidono per costruzione.

### Variante B

| anno | netto | lordo | spese | funding | messi | riempiti | durata media (minuti) | vinte | vincita media | perdita media | obiettivo / stop / tempo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -32.1% | -26.2% | 11.5% | +0.0% | 2078 | 796 | 38 | 46.2% | 1.8% | -2.0% | 284 / 353 / 159 |
| 2022 | +1.6% | +8.3% | 6.3% | +0.0% | 1273 | 451 | 43 | 50.6% | 1.7% | -1.7% | 173 / 166 / 112 |
| 2023 | -5.3% | +0.2% | 5.4% | +0.0% | 1105 | 377 | 42 | 49.6% | 1.5% | -1.6% | 137 / 151 / 89 |
| 2024 | -15.8% | -12.1% | 4.8% | +0.0% | 808 | 336 | 35 | 44.6% | 1.6% | -1.8% | 120 / 155 / 61 |

Tutto il periodo: netto -45.0%; 5264 ordini messi, 1960 riempiti; uscite obiettivo 714, stop 825, tempo 421; Sharpe annuo su 52 settimane -1.76; netto annuo -13.8%; costo medio per operazione 0.071% del valore dell'ordine.
Discesa più grande: -45.0% sui giorni, -41.4% sulle settimane, -45.0% ai prezzi peggiori. Esposizione massima 1.00 volte il capitale. Ordini sotto il minimo: 0. Saltati: {'manca s': 10, 'manca il minuto di riferimento': 5}. Regolamenti attraversati: 0.

Perdite peggiori (sul valore dell'ordine; sul conto è un quinto): LUNAUSDT 2022-05-12 08:02 -11.6% (stop); STORJUSDT 2021-01-10 00:01 -11.0% (stop); REEFUSDT 2024-10-16 00:03 -7.5% (stop); SRMUSDT 2022-11-14 08:17 -7.3% (stop); DOGEUSDT 2021-02-04 08:01 -7.0% (stop).

Funding positivo e negativo (somma dei contributi sul conto): negativo (comprato): 1379 operazioni, -29.9%; positivo (venduto): 581 operazioni, -27.9%. Lato e segno del funding coincidono per costruzione.

### Variante C

| anno | netto | lordo | spese | funding | messi | riempiti | durata media (minuti) | vinte | vincita media | perdita media | obiettivo / stop / tempo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -7.3% | +1.2% | 8.3% | +0.0% | 2082 | 530 | 20 | 50.2% | 1.3% | -1.4% | 120 / 141 / 269 |
| 2022 | +3.9% | +9.1% | 4.9% | +0.0% | 1267 | 322 | 19 | 52.5% | 1.4% | -1.5% | 88 / 89 / 145 |
| 2023 | -5.2% | -1.3% | 4.0% | +0.0% | 1107 | 247 | 17 | 49.0% | 0.9% | -1.1% | 48 / 71 / 128 |
| 2024 | -8.6% | -5.6% | 3.3% | +0.0% | 821 | 212 | 18 | 42.9% | 1.2% | -1.3% | 48 / 70 / 94 |

Tutto il periodo: netto -16.4%; 5277 ordini messi, 1312 riempiti; uscite obiettivo 305, stop 371, tempo 636; Sharpe annuo su 52 settimane -0.63; netto annuo -4.4%; costo medio per operazione 0.078% del valore dell'ordine.
Discesa più grande: -19.7% sui giorni, -18.8% sulle settimane, -20.3% ai prezzi peggiori. Esposizione massima 1.00 volte il capitale. Ordini sotto il minimo: 0. Saltati: {'manca s': 10, 'manca il minuto di riferimento': 10}. Regolamenti attraversati: 0.

Perdite peggiori (sul valore dell'ordine; sul conto è un quinto): SRMUSDT 2022-11-14 23:06 -7.3% (stop); SOLUSDT 2022-11-10 03:06 -5.0% (stop); SOLUSDT 2022-11-10 13:30 -5.0% (stop); SOLUSDT 2022-11-10 11:20 -5.0% (stop); ANCUSDT 2022-05-12 15:09 -4.4% (stop).

Funding positivo e negativo (somma dei contributi sul conto): negativo (venduto): 883 operazioni, -16.9%; positivo (comprato): 429 operazioni, -0.2%. Lato e segno del funding coincidono per costruzione.

## Controlli scritti prima

| variante | controllo | netto | 2021 | 2022 | 2023 | 2024 | riempiti | Sharpe | discesa |
|---|---|---|---|---|---|---|---|---|---|
| A | base | -13.5% | -0.2% | -4.7% | -8.0% | -1.3% | 1385 | -0.41 | -25.9% |
| A | un minuto di ritardo | -18.0% | -2.7% | -5.2% | -11.2% | -0.1% | 1413 | -0.59 | -29.8% |
| A | riempimento severo | -26.4% | -7.9% | -8.1% | -9.9% | -3.7% | 1338 | -0.96 | -32.3% |
| A | riferimento spostato di 2 ore | -26.8% | -13.2% | +0.6% | -2.4% | -14.0% | 1319 | -1.00 | -28.8% |
| B | base | -45.0% | -32.1% | +1.6% | -5.3% | -15.8% | 1960 | -1.76 | -45.0% |
| B | un minuto di ritardo | -51.4% | -36.5% | +2.3% | -6.3% | -20.1% | 1966 | -2.06 | -51.4% |
| B | riempimento severo | -54.3% | -37.4% | -1.6% | -8.3% | -19.1% | 1900 | -2.28 | -54.3% |
| B | riferimento spostato di 2 ore | -23.3% | +0.1% | -12.1% | -1.8% | -11.2% | 1224 | -0.99 | -29.7% |
| C | base | -16.4% | -7.3% | +3.9% | -5.2% | -8.6% | 1312 | -0.63 | -19.7% |
| C | un minuto di ritardo | -20.1% | -8.0% | +0.6% | -6.7% | -7.5% | 1321 | -0.86 | -22.2% |
| C | riempimento severo | -28.3% | -12.6% | +0.3% | -8.8% | -10.4% | 1270 | -1.26 | -29.0% |
| C | riferimento spostato di 2 ore | -17.3% | -6.8% | +3.1% | -0.6% | -13.4% | 1256 | -0.68 | -22.4% |

Dal riferimento si tolgono le monete con regolamenti ogni 2 ore (A e C: 67 eventi; B: 66). Anche il riferimento perde.

## Variante migliore e sensibilità

La meno peggio è la A (netto più alto, t meno negativo), comunque in perdita. Peggiora con un minuto di ritardo e ancora di più con il riempimento severo; lo stesso vale per B e C.
Fatto descrittivo della A: il lordo è positivo in tutti e quattro gli anni, ma funding pagato e spese lo superano ogni anno.

## Anomalie e possibili errori di motore o dati

* Nessun errore di caricatore o dati trovato. Mancano in archivio `1000BTTCUSDT` 2022-04-12 e `DOTECOUSDT` 2021-02-20.
* Il primo calcolo è stato fermato dal limite di 10 minuti durante i controlli della C (risultati di A e B già salvati). La C è stata rifatta da sola con lo stesso calcolo; al codice sono stati aggiunti solo la ripresa per variante e il blocco delle righe doppie nel registro.
* Le righe del registro portano il commit 5e3a147: il codice non era ancora committato.
* Le perdite oltre la distanza dello stop (fino a circa 12% del valore dell'ordine in B) sono minuti che aprono già oltre lo stop: si esce all'apertura, come da regole.
* Prezzi e quantità senza arrotondamento: i passi storici di Binance non sono nei dati.

## Varianti non previste che proporrei

Nessuna.

## Domande aperte

Nessuna.

## Letture delle regole scelte durante il calcolo (oltre ai 15 punti chiusi)

1. Funding in B e riferimento: un regolamento che cade nel minuto di un'uscita a tempo (o di un obiettivo contato all'apertura) non si paga; nel minuto di uno stop sì («se la moneta ne ha uno prima di T+120»).
2. Monete a 2 ore tolte dal riferimento: si toglie l'evento se il regolamento precedente o quello successivo dista 2 ore.
3. Ultima chiusura quando l'uscita a tempo non trova volume: si cerca fino a un giorno dopo (nessun caso).
4. Discesa ai prezzi peggiori: per ogni regolamento, tutte le posizioni insieme al loro prezzo peggiore (mai oltre lo stop di uscita), rispetto al massimo del capitale chiuso.
5. Serie settimanale: 208 settimane dal 4 gennaio 2021 al 29 dicembre 2024; le operazioni fuori da queste date contano nel capitale e negli anni della tabella sul conto, non nell'esame.
6. Spese: commissione sul valore di uscita; lo scarto è contato nelle spese e il lordo è al prezzo senza scarto.
