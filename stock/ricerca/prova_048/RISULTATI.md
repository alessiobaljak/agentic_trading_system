# Prova 48: le «migliori idee» dei gestori dai 13F, risultati (22 dicembre 2026)

## Riepilogo
**Non promettente.** Comprare le idee migliori dei gestori concentrati e vendere lo SPY ha reso fra -4,4% e +1,4% l'anno sul conto, contro +14,5% dello
SPY (2016-2024). Nessuna variante passa l'esame né il criterio del proprietario. Per la regola dei 105 mesi nessuna è nemmeno «giudicabile»
(V1-V3: 101 mesi; V4-V6: 92), ma i numeri sono lontani dalla soglia. **Il periodo chiuso non è stato aperto** (la V1, fissata prima del calcolo,
non passa il criterio).

Storia: il 14 dicembre la prova si fermò perché la SEC rispondeva 403. Oggi lo scarico è riuscito.

## La prova come è scritta e scala di tempo
`REGOLE.md`: «Un trimestre T diventa noto il 46° giorno dopo la fine»; «Ordine al prezzo d'asta di chiusura del primo giorno di borsa aperto dopo il
46° giorno; tenuta fino alla stessa data del trimestre dopo»; sei varianti «tutte coperte con lo SPY venduto per lo stesso valore comprato; pesi
uguali». Quattro ribilanci l'anno; esame sui rendimenti giornalieri; 2016-2024.

## Implementazione (file, commit)
Tutto in `stock/ricerca/prova_048/`, non committato: `scarica.py`, `prova.py`, `p48_esame.py`, `verifiche_prova048.py` (7 verifiche, passano;
sostituisce `test_prova048_conto.py`), `AMBIGUITA.md`, `VERIFICA.md`. Seme: nessun caso nel calcolo (0). Dati in `dati/` (365 MB, ignorati da git);
si leggono anche il pannello di prezzi della prova 134, i fatti EDGAR della 31 e i costi della 30.

## Varianti provate
6, tutte e sole quelle delle regole. `varianti.csv` ha **12 righe**: le prime 6 sono del primo calcolo, con un errore mio sui valori di borsa
(AMBIGUITA A17); le ultime 6 sono quelle buone.

## Risultati (dopo la correzione)
| Variante | Mesi | Conto, annuo | Discesa | Sharpe oltre i contanti (252) | t robusto | Probabilità | Costo medio annuo | Primo calcolo (errato) |
|---|---|---|---|---|---|---|---|---|
| V1 20 idee | 101 | -1,2% | -21,7% | -0,60 | -1,83 | 0,03 | 0,05% | -2,1% |
| V2 50 idee | 101 | -1,0% | -13,6% | -0,88 | -3,04 | 0,00 | 0,05% | -1,7% |
| V3 20 idee nuove | 101 | -1,3% | -20,6% | -0,48 | -1,54 | 0,06 | 0,12% | -1,0% |
| V4 20 idee dei bravi | 92 | +0,9% | -23,4% | -0,10 | -0,31 | 0,38 | 0,07% | +1,1% |
| V5 50 idee dei bravi | 92 | +1,4% | -18,6% | -0,07 | -0,19 | 0,42 | 0,08% | +1,1% |
| V6 20 acquisti dei bravi | 92 | -4,4% | -42,7% | -0,59 | -1,70 | 0,04 | 0,17% | -4,4% |

SPY negli stessi giorni: +14,5% l'anno (+14,6% per V4-V6), discesa -33,7%. Probabilità di battere lo SPY: al massimo 0,016. Ogni variante ha diversi
anni non positivi. Margine mai sotto il minimo (conto almeno 1,5 volte il richiesto). Volatilità 3,5-10%, beta fra -0,01 e 0,07.

**Criterio del proprietario (sviluppo)**: non passa nessuna (rendimento molto sotto lo SPY; la discesa è migliore, ma non basta).
**Periodo chiuso**: non aperto; `aperture.json` non toccato.

**Lettura delle regole del 14 dicembre** (mensile, sconto N = 6): non passa nessuna; stesso esito dell'esame ufficiale.

Anni del conto (V1): 2016 -0,9%, 2017 +5,5%, 2018 +1,5%, 2019 -0,7%, 2020 -2,5%, 2021 -1,4%, 2022 -6,5%, 2023 -4,5%, 2024 +0,5%.

## Conti accanto (non varianti)
| Controllo | V1 | V2 | V3 | V4 | V5 | V6 |
|---|---|---|---|---|---|---|
| Costi doppi, annuo | -1,2% | -1,1% | -1,5% | +0,8% | +1,4% | -4,6% |
| Ritardo di un trimestre, annuo | +1,1% | -0,8% | +1,9% | +1,9% | +3,2% | +5,3% |
| Correlazione mensile con la prova 47 (M1, V-A) | -0,12 | -0,13 | -0,16 | -0,10 | 0,00 | -0,41 |

* V1 **senza copertura**: +13,2% l'anno, discesa -31,2%, Sharpe 0,63, t 2,16: rende meno dello SPY (+14,5%).
* Gestori ammessi per trimestre: 1.125-2.623. Quota mappata: 84-99% (`mappa_quota.csv`).
* Il ritardo di un trimestre non peggiora: non c'è un segnale che «sparisce»; non c'è proprio un segnale.

## Variante migliore e sensibilità
V5 (+1,4% l'anno, Sharpe -0,07): sono rumore intorno a zero. La vicina V4 fa +0,9%, stesso segnale con 20 titoli. V4 e V5 guadagnano nel 2020 e
2022 e perdono nel 2021 (-16% e -14%).

## Anomalie e possibili errori di motore o dati
1. **Pannello della prova 134: Fiserv manca dal 2016 al 2022** (fusa sotto il simbolo FI con Frank's International). Da controllare per la 134 e per
   chi usa quel pannello. Qui pesa poco: la società resta fuori.
2. Le regole dicono «prezzi ... già in `stock/ricerca/dati/` (come la prova 31)»: quel gruppo di 1.472 titoli guarda nel futuro se si scelgono «le
   prime 1.000» (entrano solo quelli che prima o poi sono stati fra i primi 500). Ho usato il pannello della 134 (A1). La prova 31 e chi usa quel
   gruppo hanno lo stesso limite, da loro dichiarato.
3. Il valore di borsa copre solo il 61-78% del valore dei gestori (più classi e società estere, `VERIFICA.md`). Visa, Berkshire e Alibaba non
   possono mai essere «idea migliore» per il peso in eccesso.
4. Senza A14/A15 (depositi con valori assurdi), giugno 2020 (74%) e giugno 2021 (78%) risulterebbero non mappati, e i trimestri saltati sarebbero 4 (quote misurate prima di completare la mappa con A16).
5. La chiusura delle barre giornaliere non è il prezzo d'asta ufficiale (trappola 43).
6. Il conto non riceve interessi sul ricavato della vendita dello SPY: con i contanti a circa 1-2% di media il rendimento sul conto salirebbe di
   quell'ordine, ma lo Sharpe oltre i contanti li sottrae comunque. L'esito non cambia.
7. L'errore A17 l'ho trovato dopo aver visto i primi numeri: le righe vecchie restano.

## Varianti non previste che proporrei (non eseguite)
Nessuna. Il lato comprato rende meno dello SPY e la copertura dà circa zero: non vedo un perché forte per insistere.

## Domande aperte
1. La riga 48 di `stock/REGISTRO.md` va aggiornata dalla sessione principale (non l'ho toccata).
2. Fiserv nel pannello della 134: la prova 134 (e le altre che lo usano) va rivista?
3. Le regole non fissavano una versione per il periodo chiuso: ho preso la V1 prima del calcolo (A10). Non ha avuto effetto, perché nessuna variante
   passa il criterio.

## Letture delle regole che ho dovuto scegliere
Le 25 di `VERIFICA.md` (parte A) e le 17 di `AMBIGUITA.md` (A1-A17), che dove lo dicono le sostituiscono. A13-A16 sono state decise guardando la
quota mappata (controllo dei dati), prima di ogni rendimento; A17 dopo i primi numeri.
