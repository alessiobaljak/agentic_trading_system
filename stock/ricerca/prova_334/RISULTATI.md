# Prova 334 — Il rimbalzo prima dei conti: risultati sul 2016-2024

## Riepilogo
**La versione fissata (V1) non passa. Esame intero: no** (4 anni in perdita: 2016, 2017, 2019, 2021; t robusto 0,83; probabilità con lo sconto 0,59). Nessuna nota informativa cambia l'esito. Il 2025-2026 non è stato aperto.

| Condizione (V1) | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | 4,98% contro 14,41% l'anno; discesa −35,4% contro −33,7% | no |
| 2. Due probabilità almeno 0,80 | Sharpe sopra lo SPY 0,08; differenza con lo sconto per 3 versioni 0,05 | no |
| 3. Rimescolato: il punto 1 passa al massimo 5 volte su 100 | 0 su 100 | sì |
| 4. Esame intero | 4 anni in perdita; t robusto 0,83 (serve 3); probabilità 0,59 (serve 0,80) | no |

Giorni efficaci 2.262 su 2.264 veri: contandoli mai sopra i veri, t e probabilità non cambiano per la V1. Anni in perdita col guadagno composto oltre gli interessi: gli stessi quattro.

## La prova come è scritta
`REGOLE.md`: comprati i titoli che nei tre giorni prima della data prevista dei conti sono andati peggio dello SPY (ultimo quinto), venduti quelli andati meglio (primo quinto); entrata all'asta d'apertura di P−1, uscita all'asta di chiusura di P+2; 5% a posizione, al massimo 20 per lato, differenza pareggiata con lo SPY.

## Implementazione (file e commit)
`segnali.py` (universo, previsioni, segnale, aste), `conto.py` (conto giorno per giorno, esame, rimescolato), `AMBIGUITA.md` (letture chiuse alle 09:19 del 1° gennaio 2027, prima di ogni rendimento), `numeri.json`, `varianti.csv`. Nessun salvataggio in git da parte del ricercatore. Dati in `dati/p334/` (45 MB). Seme 334.

Rifare: `python3 -m stock.ricerca.prova_334.segnali candidati`, poi `... segnali aste`, poi `... conto`. Dopo il calcolo il file dei prezzi di passaggio è stato ristretto ai soli titoli candidati (`dati/p334/prezzi_casi.parquet`); i tre rendimenti annui rifatti da quel file coincidono.

## Versioni provate
Tre, quelle scritte: V1 (fissata), V2 (posti 501-2.000, con 0,05% di scarto), V3 (con la data vera: guarda avanti, non può far passare). Più dodici righe di sola informazione. Registro: `varianti.csv` (15 righe).

## Risultati per versione
| | V1 | V2 | V3 | SPY stessi giorni |
|---|---|---|---|---|
| Operazioni | 7.261 (3.604 comprate, 3.657 vendute) | 8.168 | 8.257 | 1 |
| Rendimento l'anno | 4,98% | −1,86% | 5,09% | 14,41% |
| Discesa più grande | −35,4% | −53,2% | −42,2% | −33,7% |
| Sharpe su 252 giorni, oltre i contanti | 0,28 | −0,15 | 0,26 | 0,73 |
| Sharpe semplice | 0,42 | −0,03 | 0,37 | 0,84 |
| Sharpe sopra lo SPY, probabilità | 0,08 | 0,01 | 0,07 | |
| Differenza con lo sconto, probabilità | 0,05 | 0,01 | 0,07 | |
| t robusto (con giorni mai sopra i veri) | 0,83 | −0,43 | 0,80 (0,78) | |
| Anni in perdita, somma | 2016, 2017, 2019, 2021 | 2016, 2017, 2019, 2023, 2024 | 2016-2019, 2021 | |
| Anni in perdita, composto | gli stessi | più il 2021 | più il 2023 | |
| Rimescolato: passa / rendimento medio l'anno / versione vera meglio di | 0 su 100 / 0,16% / 95 | 0 / −3,03% / 66 | 0 / −0,55% / 91 | |
| Conto finale da 10.000 $ | 15.481 $ | 8.447 $ | 15.618 $ | |

**Spese l'anno, in percentuale del conto**

| | V1 | V2 | V3 |
|---|---|---|---|
| Commissioni e tasse | 1,05% | 1,80% | 1,23% |
| Scarto | 0,02% | 4,43% | 0,02% |
| Prestito | 0,87% | 0,98% | 0,97% |
| Debito | 0,00% | 0,00% | 0,00% |
| Interessi incassati | +1,37% | +1,30% | +1,30% |

In dollari, V1 in nove anni: commissioni e tasse 970, scarto 19, prestito 816, interessi incassati 1.482.

## Risultati per anno (rendimento composto del conto, %)
| Anno | V1 | V2 | V3 | SPY | Contanti | V1: operazioni | media comprata | media venduta |
|---|---|---|---|---|---|---|---|---|
| 2016 | −11,7 | −19,7 | −10,5 | 12,0 | 0,3 | 671 | +0,48 | −1,32 |
| 2017 | −5,2 | −15,3 | −17,6 | 21,7 | 0,9 | 822 | −0,32 | +0,09 |
| 2018 | 19,5 | 5,0 | −1,4 | −4,6 | 1,9 | 856 | +0,35 | +0,38 |
| 2019 | −18,8 | −21,2 | −2,2 | 31,2 | 2,1 | 838 | −0,10 | −0,84 |
| 2020 | 29,2 | 48,8 | 28,1 | 18,3 | 0,4 | 848 | +1,56 | −0,25 |
| 2021 | −14,3 | −1,2 | −9,7 | 28,7 | 0,0 | 760 | −0,29 | −0,36 |
| 2022 | 39,9 | 29,0 | 51,6 | −18,2 | 2,0 | 807 | +1,78 | +0,80 |
| 2023 | 6,2 | −9,4 | 5,0 | 26,2 | 5,2 | 815 | +0,35 | −0,08 |
| 2024 | 16,0 | −12,6 | 19,2 | 24,9 | 5,1 | 844 | +1,29 | −0,58 |

«Media» = guadagno medio per operazione prima delle spese, in %, positivo se la posizione ha guadagnato. Su tutti gli anni la V1 fa +0,58% per le comprate e −0,23% per le vendute, senza togliere il mercato: circa 0,17% a operazione, contro lo 0,3% supposto nelle regole.

## Sensibilità (versioni vicine e note informative)
| Rendimento l'anno | V1 | V2 | V3 |
|---|---|---|---|
| Come da regole | 4,98% | −1,86% | 5,09% |
| Prestito zero | 5,58% | −1,20% | 7,00% |
| Prestito 15% | 2,04% | −6,10% | 2,09% |
| Senza i titoli non facili da prestare | 4,06% | −1,35% | 2,19% |
| 0,05% di scarto in più per lato | 1,48% | −6,44% | 1,32% |

In tutti i casi il punto 1 e l'esame restano no. Il debito non si forma quasi mai, quindi la variante col debito compensato non serve.

## Quanto è piena davvero
* Comprato medio 24% del conto, venduto medio 22% (26% e 24% nei giorni con posizioni); SPY di copertura in media −2%. Giorni senza posizioni: 8%.
* Posizioni non aperte nella V1: 2.893 perché i 20 posti (o il 100% del lato) erano pieni, 68 vendite con un'azione più cara della quota, 2 per la regola 201, 3 senza prezzo, 0 doppie. V2: 6.539 / 26 / 5 / 3 / 0. V3: 4.195 / 85 / 4 / 2 / 0.
* La data vera dei conti cade fra P−1 e P+2 nel 69% delle operazioni della V1 (70% dei casi; 66% nella V2).
* Previsioni annullate: 30.429 su 147.071 (tutte le società). Candidati: V1 10.227, V2 14.741, V3 12.543.

## Anomalie e possibili errori
* Lordo massimo a fine giornata 207% (V1), 218% (V2), 213% (V3): all'entrata ogni lato sta entro il 100%, poi i prezzi si muovono. Mai sotto il margine minimo.
* Gli ordini comprati con frazioni di azione, come scritto nelle regole, per quanto ne so Alpaca non li accetta all'asta d'apertura (solo ordini del giorno): **non verificato**.
* Prezzi presi dalla barra invece che dall'asta (con 0,05% di scarto): V1 49 operazioni, V2 68, V3 50. Uscite senza barra, all'ultimo prezzo noto: 2, 3, 1. Su tutti i candidati un solo caso in cui asta e barra differiscono di oltre 5 punti nella tenuta. SPY: tutte le aste presenti.
* 5 tenute con un salto di rettifica oltre il 5% (BLUE, AIV, DOC, CADE, AM), non controllate una per una.
* Operazioni oltre il 50%: V1 9, V2 15, V3 16. La più grande (V2) è una vendita su FLNA il 31/7/2024, −98%: asta e barra coincidono.
* 255 righe mese-società tolte dall'universo perché fondi.

## Versioni non previste che proporrei (non eseguite)
Nessuna: ogni ritocco che mi viene in mente (per esempio la sola gamba comprata) nascerebbe dall'aver visto questi numeri.

## Domande aperte
Nessuna che cambi l'esito.

## Che cosa non è verificato
* Nessuna revisione indipendente. Il 2025-2026 non è stato guardato.
* Non si sa quali titoli fossero prestabili allora (si usa la lista di oggi, solo come informazione).
* La regola 201 è approssimata con le chiusure (mancano i minimi).
* L'accettazione delle frazioni all'asta e l'eseguibilità reale degli ordini.
* Il testo dello studio di So e Wang non è stato letto numero per numero.

## Letture delle regole
Tutte in `AMBIGUITA.md` (21 punti, con la tabella di dove sta ogni costo). Le più pesanti: annullamento guardando fino alle 09:28 di P−1; soglie con i soli casi prima del giorno del segnale; a lato pieno la posizione si riduce o non si apre; interessi sul conto meno i comprati.
