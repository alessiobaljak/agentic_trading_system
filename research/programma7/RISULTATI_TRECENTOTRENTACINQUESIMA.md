# Risultati della prova 335: il flusso degli acquisti a mercato di tutto il mercato, su Bitcoin ed Ether

### Riepilogo

**Non promettente: nessuna delle tre varianti passa l'esame, né da sola né come compagna di F5, F5 con la tendenza o G1. Il periodo chiuso non va aperto.**
Il 2025 non è stato letto. La variante C è negativa sul 2018-2020. Nessuna variante manca un solo criterio con una base (ne mancano tre su cinque), quindi il rifacimento con i giorni pieni del 2022 non serve.

### La prova come è scritta (citata, non riformulata) e scala di tempo

Regole committate (9abe1e3). Scala: giorno, segnale alla chiusura di d, ordine all'apertura di d+1.

> ## Dati
> * 2021-2024: `research.src.vault.pannello_sviluppo()`, `taker_buy_quote_volume` e `quote_volume` di **tutti i contratti perpetui** (lo studio usa i mercati a pronti: differenza dichiarata). Nessuno scarico.
> * 2018-2020 (secondo controllo): candele giornaliere a pronti di Binance (`data.binance.vision`, `data/spot/monthly/klines/`), colonne 8 (volume in valuta di scambio) e 11 (acquisti a mercato in valuta di scambio), per la coppia `BTCUSDT` e le coppie in Bitcoin delle 274 monete della 332, **dal 2017-10 al 2020-12, al massimo circa 9.000 file mensili piccoli**.
>   Li scarica la sessione principale (lo scarico della 332 non ha tenuto la colonna degli acquisti, da verificare). Il secondo controllo si fa quando ci sono; la prova 2021-2024 non li aspetta.
> 
> ## Segnale
> * Universo: tutte le monete del pannello comprese Bitcoin ed Ether, escluse le chiavi di `non_monete`, le monete stabili e i contratti su indici.
> * `F(d) = somma(2 × acquisti a mercato - volume) / somma(volume)` del giorno d, in dollari (fra -1 e +1).
> * `m(d)` = media di F negli ultimi k giorni; `z(d) = (m(d) - media di m negli ultimi 90 giorni) / deviazione standard di m negli ultimi 90 giorni`. I primi 90 giorni del 2021 servono solo a riempire la finestra (o si prendono da fine 2020 se il pannello li ha). Perché 90 giorni: un trimestre, toglie il livello medio degli acquisti che cambia con gli anni.
> * Posizione: +1 se `z > 0,5`, -1 se `z < -0,5`, **altrimenti resta com'era**. Perché la fascia: senza, il segno gira di continuo e le spese mangiano tutto; 0,5 deviazioni lascia fuori circa il 40% centrale dei casi.
> 
> Tre varianti fisse:
> * **A**: k = 1 giorno, deciso ogni giorno.
> * **B**: k = 7 giorni, deciso ogni giorno.
> * **C**: k = 7 giorni, deciso solo sulla chiusura della domenica.
> 
> ## Esecuzione, capitale, costi
> * Bitcoin 50% ed Ether 50% del conto, tutti e due nel verso della posizione (esposizione 100%). Ordini a mercato all'apertura del giorno d+1; pesi riportati ogni lunedì.
> * Conto da 1.000 USDT; minimi 100 USDT Bitcoin, 20 Ether (da controllare). Aggiustamenti sotto il minimo saltati e contati.
> * Costi: 0,05% a mercato, scarto 0,01%, funding vero. Nel 2018-2020 funding zero e accanto i costi «di allora» (0,10% e 0,05% di scarto).
> 
> ## Quanti casi (contati il 30 dicembre, senza rendimenti)
> Giorni comprato / venduto e cambi:
> 
> | anno | A | B | C |
> |---|---|---|---|
> | 2021 | 171/194, 35 | 159/206, 13 | 146/219, 7 |
> | 2022 | 213/152, 82 | 189/176, 12 | 239/126, 8 |
> | 2023 | 162/203, 89 | 171/194, 25 | 182/183, 9 |
> | 2024 | 179/187, 95 | 178/188, 27 | 185/181, 19 |
> 
> (contati con `z` calcolato dove la finestra c'è; il ricercatore li ricontrolla dopo aver fissato l'inizio.)
> 
> ## Controlli scritti prima
> 1. **Una barra di ritardo** (apertura di d+2).
> 2. **Il motivo è il flusso?** Stesse regole (medie su k giorni, `z` a 90, fascia 0,5) con al posto di F il rendimento medio giornaliero di Bitcoin ed Ether: se il prezzo da solo fa uguale o meglio, il flusso non aggiunge niente. Si riporta la quota di giorni con la stessa posizione.
> 3. **Il caso**: 200 spostamenti circolari della posizione dentro ogni anno (seme 380), percentile del netto vero.
> 4. Netto senza le 5 giornate migliori; netto del solo lato comprato e del solo lato venduto.
> 5. **Quando crolla il mercato**: peggiore giorno, settimana, calo massimo, anche ai prezzi peggiori; le due monete vanno insieme (è una scommessa sola, va scritto); margine usato.
> 
> ## Esame
> * Da sola: `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`, serie settimanale 2021-2024.
> * Come compagna: 80% base e 20% strategia ogni lunedì, basi F5, F5 con la tendenza e G1, funzione `compagna` di `research/programma7/trecentocinquesima.py`, basi lette come in `research/programma7/trecentodiciottesima.py`. Rendimento medio nelle settimane in cui F5 perde più del 5%, meno del 5% e nelle altre.
> * Prima di proporre il periodo chiuso la variante promossa deve avere netto positivo sul 2018-2020. Il 2025-2026 resta chiuso.
> 
> ## Cosa si consegna
> Per variante e per anno: netto, lordo, spese, funding, cambi, durata media, quota vinte, vincita e perdita medie, perdite peggiori, i cinque controlli, i due esami. Codice `research/programma7/trecentotrentacinquesima.py`, risultati in `risultati_trecentotrentacinquesima/`.
> 
> ## Aggiunto dalla sessione principale prima di ogni calcolo
> * **I tre gruppi di settimane**: F5 sotto −5%, da −5% a sotto 0, da 0 in su, con la serie settimanale della base F5 usata dalla funzione della compagna. Se nel primo gruppo la strategia non guadagna in media, come compagna è un no.
> * **Il 2018-2020** si calcola nello stesso giro del 2021-2024 e si riporta accanto, con i costi di allora: una variante con il netto negativo su quegli anni non va verso il periodo chiuso, qualunque sia il resto.
> * **Il periodo chiuso**: si apre solo se una variante passa (da sola, o come compagna di almeno una base), ha il 2018-2020 positivo e il revisore dà PASS; stesso codice, una volta sola, la variante con il guadagno di Sharpe più alto. Passa se il netto della strategia da sola è positivo nel 2025 e nel 2026 e, come compagna, se la miscela batte in Sharpe la base da sola e
>   la base con il 20% di Bitcoin, con discesa non peggiore della base.
> * **Buco del 2022** (backlog P72): pannello com'è; se una variante passa, o manca un solo criterio con una base, si rifà con i giorni pieni prima della revisione.
> 
> ## Chiuso prima del calcolo
> Verifica di strategy-researcher del 30 dicembre 2026, senza rendimenti; scelte adottate dalla sessione principale prima del calcolo. Dove precisano il testo sopra, valgono queste. Cancello: la tabella dei casi torna esatta.
> 
> 1. **Segnale**: finestra di 90 valori con il giorno d, deviazione campionaria; deviazione zero o finestra incompleta = nessun cambio; prima del primo superamento posizione zero; riscaldamento con il 2020, stato portato al 4 gennaio 2021. La C guarda solo lo `z` della domenica.
> 2. **Universo**: colonne di `non_monete` tolte per intero; rapporto delle somme sulle monete con il dato quel giorno.
> 3. **Minimi**: 50 USDT Bitcoin e 20 Ether (i valori veri del 6 novembre 2026), quantità arrotondata in giù al passo di 0,001.
> 4. **Conto**: metà e metà del capitale del momento a ogni cambio e il lunedì, quantità ferme gli altri giorni; funding del pannello sul valore all'apertura; settimana = conto all'apertura del lunedì dopo; 1.000 USDT all'inizio di ognuno dei due periodi. Ritardo = tutto un giorno dopo.
> 5. **Controlli**: spostamenti sulle posizioni tenute, uno per anno per giro (la C a settimane intere); riferimento sul prezzo = media su k giorni della media dei rendimenti di Bitcoin ed Ether; lato solo comprato o venduto con l'altro fermo; senza le 5 giornate migliori.
> 6. **Compagna**: media nelle settimane in cui F5 perde più del 5% sopra zero, altrimenti no per tutte e tre le basi.
> 7. **2018-2020**: tutti i file da agosto 2017 (`research/data/p335`, scaricati: elenco in `trecentotrentacinquesima_scarico.json`, 283 coppie), esclusioni e prezzi della 332, stessi minimi; decide il conto con i costi di allora. Si controllano le impronte; se la finestra non basta all'inizio del 2018, i giorni senza segnale restano fermi e si contano.
> 8. **Buco del 2022**: se serve rifare, i giorni pieni li dà la sessione principale.

### Implementazione (file, commit)

- Codice: `research/programma7/trecentotrentacinquesima.py` (non committato; `python3 -W ignore -m research.programma7.trecentotrentacinquesima`, circa 6 minuti, un processo).
- Regole: commit 9abe1e3. Seme 380. Funzione della compagna della prova 305, basi lette come nella 318.
- Cancello passato: la tabella dei casi torna esatta prima di ogni rendimento. Impronte dei 283 file a pronti controllate. `tests/test_vault.py`: 4 passati; in più ogni serie 2021-2024 è controllata dal codice.
- Uscite in `research/programma7/risultati_trecentotrentacinquesima/`: `risultati.json` (tutto), `settimane_<variante>.csv.gz`, `operazioni_<variante>.csv.gz`, e i file `controllo_*` per il 2018-2020.

### Varianti provate (numero totale, elenco, percorso del registro)

Tre: A (media 1 giorno), B (7 giorni), C (7 giorni, deciso la domenica). Registro `research/trials/trecentotrentacinquesima.csv`: tre righe più **una riga di errore** (primo lancio interrotto, vedi Anomalie). Nessuna variante in più.

### Risultati

Netto = somma dei rendimenti settimanali in percento; composto = conto da 1.000 USDT. Funding positivo = pagato, negativo = incassato. 2018-2020 a pronti, funding zero, costi di allora.

#### Variante A

| anno | netto | composto | lordo | spese | funding | cambi | operazioni | durata (giorni) | vinte | vincita media | perdita media | operazione peggiore | settimana peggiore |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2018 | +116.1 | +114.2 | +129.4 | +13.2 | +0.0 | 44 | 45 | 8.3 | 42% | +14.9 | -6.5 | -17.1 | -21.6 |
| 2019 | -16.5 | -31.9 | +10.4 | +26.9 | +0.0 | 87 | 87 | 4.1 | 41% | +6.1 | -4.2 | -19.0 | -20.0 |
| 2020 | -49.3 | -53.7 | -21.8 | +27.5 | +0.0 | 95 | 95 | 3.8 | 36% | +5.8 | -4.2 | -37.0 | -21.1 |
| 2021 | -24.2 | -41.9 | -35.5 | +4.3 | -15.6 | 35 | 36 | 10.2 | 42% | +9.5 | -8.4 | -39.0 | -32.9 |
| 2022 | +19.5 | +4.1 | +30.9 | +9.5 | +1.9 | 82 | 82 | 4.6 | 43% | +7.1 | -4.0 | -18.9 | -14.4 |
| 2023 | +43.6 | +40.1 | +52.4 | +10.4 | -1.5 | 89 | 89 | 3.9 | 36% | +4.1 | -2.1 | -7.9 | -15.3 |
| 2024 | +45.0 | +31.0 | +53.7 | +10.7 | -2.0 | 93 | 93 | 3.9 | 44% | +5.2 | -3.2 | -13.3 | -27.6 |

| misura | 2021-2024 | 2018-2020 |
|---|---|---|
| netto | +83.9 | +50.4 |
| composto | +11.1 | -32.5 |
| lordo | +101.6 | +118.0 |
| spese | +34.9 | +67.7 |
| funding | -17.2 | +0.0 |
| calo massimo a fine giornata | -68.3 | -85.6 |
| calo massimo settimanale | -62.5 | -83.2 |
| giorno peggiore | -20.6 | -20.0 |
| Sharpe su 52 settimane | 0.35 | 0.21 |
| cambi | 299 | 226 |
| aggiustamenti sotto il minimo saltati | 120 | 125 |
| esposizione media sul conto | 97% | 99% |
| esposizione massima sul conto | 163% | 157% |
| spese per operazione | 0.116% | 0.298% |

Ai prezzi peggiori del giorno, le due monete insieme (solo 2021-2024): giorno -45.1, settimana -48.8, calo massimo -69.6. Bitcoin ed Ether vanno sempre nello stesso verso: è una scommessa sola.
2018-2020 con i costi di oggi (accanto): netto +91.5 (+124.0, -0.3, -32.2).

#### Variante B

| anno | netto | composto | lordo | spese | funding | cambi | operazioni | durata (giorni) | vinte | vincita media | perdita media | operazione peggiore | settimana peggiore |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2018 | +92.3 | +62.8 | +95.3 | +3.1 | +0.0 | 8 | 9 | 47.1 | 56% | +29.8 | -18.7 | -38.9 | -24.3 |
| 2019 | +53.7 | +39.0 | +61.7 | +7.9 | +0.0 | 25 | 25 | 12.5 | 52% | +11.2 | -7.4 | -30.5 | -25.2 |
| 2020 | -17.6 | -34.7 | -10.6 | +6.9 | +0.0 | 21 | 21 | 16.9 | 33% | +14.7 | -8.1 | -32.6 | -17.1 |
| 2021 | +49.5 | +23.1 | +37.3 | +1.9 | -14.1 | 13 | 14 | 30.6 | 43% | +19.3 | -12.6 | -35.0 | -22.9 |
| 2022 | -18.4 | -36.1 | -16.8 | +1.5 | +0.1 | 12 | 12 | 26.8 | 50% | +13.0 | -8.1 | -26.4 | -21.2 |
| 2023 | +23.0 | +16.8 | +24.1 | +3.0 | -1.9 | 25 | 25 | 14.8 | 40% | +6.4 | -4.7 | -18.8 | -10.4 |
| 2024 | -20.1 | -31.3 | -18.2 | +3.3 | -1.3 | 27 | 27 | 12.5 | 37% | +9.4 | -7.0 | -22.4 | -22.3 |

| misura | 2021-2024 | 2018-2020 |
|---|---|---|
| netto | +34.0 | +128.4 |
| composto | -36.8 | +47.9 |
| lordo | +26.4 | +146.4 |
| spese | +9.7 | +18.0 |
| funding | -17.3 | +0.0 |
| calo massimo a fine giornata | -67.7 | -65.9 |
| calo massimo settimanale | -64.9 | -65.4 |
| giorno peggiore | -20.8 | -20.0 |
| Sharpe su 52 settimane | 0.13 | 0.55 |
| cambi | 77 | 54 |
| aggiustamenti sotto il minimo saltati | 138 | 136 |
| esposizione media sul conto | 98% | 100% |
| esposizione massima sul conto | 163% | 171% |
| spese per operazione | 0.124% | 0.327% |

Ai prezzi peggiori del giorno, le due monete insieme (solo 2021-2024): giorno -45.5, settimana -41.3, calo massimo -69.4. Bitcoin ed Ether vanno sempre nello stesso verso: è una scommessa sola.
2018-2020 con i costi di oggi (accanto): netto +138.5 (+94.0, +58.3, -13.7).

#### Variante C

| anno | netto | composto | lordo | spese | funding | cambi | operazioni | durata (giorni) | vinte | vincita media | perdita media | operazione peggiore | settimana peggiore |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2018 | +76.6 | +22.8 | +79.1 | +2.5 | +0.0 | 6 | 7 | 61.0 | 57% | +19.9 | -17.2 | -36.1 | -37.0 |
| 2019 | -104.0 | -73.1 | -100.0 | +4.0 | +0.0 | 11 | 11 | 41.4 | 36% | +9.0 | -25.1 | -60.0 | -27.3 |
| 2020 | -31.8 | -42.7 | -28.4 | +3.3 | +0.0 | 9 | 9 | 23.3 | 56% | +17.2 | -9.8 | -21.3 | -20.4 |
| 2021 | -40.0 | -50.8 | -59.8 | +1.2 | -21.0 | 7 | 8 | 56.9 | 38% | +6.9 | -16.1 | -44.2 | -31.2 |
| 2022 | +52.9 | +36.4 | +56.0 | +1.0 | +2.1 | 8 | 8 | 36.8 | 62% | +24.0 | -11.1 | -23.3 | -22.3 |
| 2023 | +47.1 | +44.2 | +46.2 | +1.2 | -2.0 | 9 | 9 | 41.2 | 56% | +10.6 | -9.7 | -16.9 | -18.9 |
| 2024 | +53.7 | +47.1 | +56.4 | +2.3 | +0.4 | 18 | 18 | 18.7 | 61% | +12.0 | -10.3 | -22.6 | -23.0 |

| misura | 2021-2024 | 2018-2020 |
|---|---|---|
| netto | +113.7 | -59.2 |
| composto | +42.5 | -81.1 |
| lordo | +98.8 | -49.3 |
| spese | +5.7 | +9.9 |
| funding | -20.5 | +0.0 |
| calo massimo a fine giornata | -66.1 | -92.7 |
| calo massimo settimanale | -64.7 | -92.3 |
| giorno peggiore | -19.5 | -20.0 |
| Sharpe su 52 settimane | 0.46 | -0.24 |
| cambi | 42 | 26 |
| aggiustamenti sotto il minimo saltati | 146 | 147 |
| esposizione media sul conto | 97% | 101% |
| esposizione massima sul conto | 163% | 185% |
| spese per operazione | 0.132% | 0.366% |

Ai prezzi peggiori del giorno, le due monete insieme (solo 2021-2024): giorno -42.5, settimana -46.1, calo massimo -68.9. Bitcoin ed Ether vanno sempre nello stesso verso: è una scommessa sola.
2018-2020 con i costi di oggi (accanto): netto -47.9 (+78.1, -101.8, -24.2).

#### I controlli scritti prima

| controllo | A 2021-24 | A 2018-20 | B 2021-24 | B 2018-20 | C 2021-24 | C 2018-20 |
|---|---|---|---|---|---|---|
| netto vero | +83.9 | +50.4 | +34.0 | +128.4 | +113.7 | -59.2 |
| 1. un giorno di ritardo | +130.1 | +156.0 | +98.2 | +81.2 | +118.4 | -127.8 |
| 2. stessa regola sul prezzo | -79.1 | -99.7 | -29.2 | +161.2 | +132.9 | +129.7 |
| 2. giorni con la stessa posizione | 68% | 62% | 62% | 57% | 60% | 50% |
| 3. percentile del netto vero fra 200 spostamenti | 86.5 | 88.0 | 68.5 | 93.0 | 91.5 | 63.5 |
| 3. netto medio degli spostamenti | -52.6 | -86.5 | -30.3 | -56.6 | -56.0 | -87.6 |
| 4. senza le 5 giornate migliori | +7.0 | -48.2 | -41.9 | +28.9 | +39.3 | -149.2 |
| 4. solo comprato | +114.5 | +102.7 | +90.4 | +142.9 | +136.7 | +52.8 |
| 4. solo venduto | -33.1 | -45.1 | -60.7 | -2.6 | -21.2 | -99.3 |

5. Crolli: giorno, settimana e calo massimo sono nelle tabelle sopra; l'esposizione massima (163-185% del conto, fra un lunedì e l'altro) richiede leva almeno 2 sul conto. Il dettaglio per anno dei controlli e le 5 giornate sono in `risultati.json`.

#### Esame da sola (2021-2024)

| variante | esito | t robusto | probabilità | anni |
|---|---|---|---|---|
| A | NON PROMETTENTE | 0.84 | 0.798 | -24.2, +19.5, +43.6, +45.0 |
| B | NON PROMETTENTE | 0.28 | 0.610 | +49.5, -18.4, +23.0, -20.1 |
| C | NON PROMETTENTE | 0.92 | 0.818 | -40.0, +52.9, +47.1, +53.7 |

#### I tre gruppi di settimane di F5 (rendimento medio settimanale)

| variante | F5 sotto -5% (21) | da -5% a 0 (57) | da 0 in su (130) |
|---|---|---|---|
| A | -3.51% | -0.91% | +1.61% |
| B | -0.50% | -1.53% | +1.02% |
| C | +0.28% | -0.19% | +0.91% |

#### Come compagna (80% base, 20% strategia)

Criteri: a Sharpe almeno +0,10; b discesa non peggiore; c anni negativi non di più; d meglio di base più 20% Bitcoin; e contro il caso.

| variante | base | a | b | c | d | e | Sharpe base / con Bitcoin / miscela | discesa base / con Bitcoin / miscela | guadagno di Sharpe (soglia del caso) | correlazione |
|---|---|---|---|---|---|---|---|---|---|---|
| A | F5 | no | sì | sì | no | no | 2.04 / 2.20 / 1.95 | -40.5 / -26.1 / -33.5 | -0.090 (0.085) | +0.18 |
| A | F5T | no | sì | sì | no | no | 2.19 / 2.32 / 2.07 | -33.7 / -21.8 / -30.6 | -0.115 (0.082) | +0.28 |
| A | G1 | no | sì | sì | no | no | 1.79 / 1.93 / 1.73 | -43.8 / -28.3 / -38.2 | -0.066 (0.080) | +0.17 |
| B | F5 | no | sì | sì | no | no | 2.04 / 2.20 / 1.94 | -40.5 / -26.1 / -30.6 | -0.099 (0.011) | +0.06 |
| B | F5T | no | sì | sì | no | no | 2.19 / 2.32 / 2.14 | -33.7 / -21.8 / -31.8 | -0.042 (0.024) | +0.01 |
| B | G1 | no | sì | sì | no | no | 1.79 / 1.93 / 1.72 | -43.8 / -28.3 / -33.7 | -0.070 (0.007) | +0.03 |
| C | F5 | no | sì | sì | no | no | 2.04 / 2.20 / 2.07 | -40.5 / -26.1 / -29.7 | +0.026 (0.120) | +0.03 |
| C | F5T | no | sì | sì | no | no | 2.19 / 2.32 / 2.21 | -33.7 / -21.8 / -27.3 | +0.026 (0.111) | +0.04 |
| C | G1 | no | sì | sì | no | no | 1.79 / 1.93 / 1.87 | -43.8 / -28.3 / -29.6 | +0.078 (0.120) | -0.05 |

Veto sul gruppo delle perdite di F5: A e B perdono in media (no come compagne a prescindere); C guadagna poco (+0,28%) ma manca tre criteri.

### Variante migliore e sua sensibilità alle varianti vicine

C per netto (+113,7%), Sharpe (0,46) e probabilità (0,818, unica sopra 0,80), ma t 0,92, 2021 a -40,0% e 2018-2020 a -59,2%. Le vicine non la confermano: B (stessa media, decisa ogni giorno) fa +34,0% nel 2021-2024 e +128,4% nel 2018-2020. Cambiare solo il giorno della decisione rovescia il segno sugli anni vecchi: il risultato dipende dal momento in cui si guarda, non è solido. A migliora con un giorno di ritardo (da +83,9% a +130,1%, sul 2018-2020 da +50,4% a +156,0%), segno che il momento d'ingresso non porta informazione.

### Anomalie e possibili errori di motore o dati

- **Primo lancio interrotto** (riga di errore nel registro): negli spostamenti a caso sul 2018-2020 il conto scendeva sotto zero. Difetto del mio codice, non dei motori: a un cambio di verso, se la posizione nuova era sotto il minimo, saltava anche la chiusura della vecchia. Corretto (la vecchia si chiude sempre) e rilanciato tutto; i risultati qui sopra sono del codice corretto. Il primo lancio non aveva mostrato né salvato alcun risultato.
- Il netto (somma delle settimane) è molto più alto del conto composto: A +83,9% contro +11,1% (2021-2024), +50,4% contro -32,5% (2018-2020).
- QNT, 20 settembre 2023: acquisti a mercato (2,60 milioni) sopra il volume (2,42). Dato lasciato com'è; peso trascurabile sulla somma del mercato.
- Conto indipendente e semplificato (posizione per rendimento, funding e costi sui perpetui): torna con lordo, funding e spese del codice a meno dell'effetto delle quantità e del capitale del momento.

### Varianti non previste che proporrei (non eseguite)

Nessuna.

### Domande aperte

1. Il criterio del 2018-2020 e quello dell'esame usano il netto come somma delle settimane: con oscillazioni così grandi il conto composto può avere il segno opposto (segno opposto per B nel 2021-2024: +34,0% di somma, -36,8% composto; per A nel 2018-2020: +50,4% contro -32,5%). Vale la pena scrivere nelle regole future quale dei due decide?

### Letture delle regole scelte

Le scelte della verifica sono in «Chiuso prima del calcolo» (citate sopra). In più, scritte nel codice prima di vedere i risultati:
1. Esposizione a un cambio di verso: la chiusura è sempre ammessa anche sotto il minimo; il minimo vale per aperture e aggiustamenti (precisata dopo il primo lancio fallito, vedi Anomalie).
2. Nessuna spesa di chiusura alla fine del periodo (posizione valutata al prezzo di apertura).
3. Operazione = tratto con lo stesso verso; rendimento sul conto all'entrata, aggiustamenti del lunedì compresi; anno = anno dell'entrata. Uscite: solo cambio di verso o fine periodo.
4. Spostamenti a caso: ampiezza uniforme fra 1 e il massimo dell'anno; per C si spostano le settimane nell'anno del lunedì.
5. Cambi per anno nelle tabelle: contati sui giorni tenuti (dal 4 gennaio 2021 e dal 1° gennaio 2018).
6. Esame da sola con la chiamata ufficiale `asticella.esame(nuove, candidate)`; letto solo il blocco in vigore della prova.
7. Nella verifica avevo contato le settimane nei tre gruppi leggendo la serie di F5 (21, 57, 130).
