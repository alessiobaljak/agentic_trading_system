# Prova 70: copertura dei simboli (nessun rendimento calcolato)

Societa' con moduli scaricati: 601 con almeno un evento; eventi trovati 2016-2023 (regola dei 180 giorni di borsa applicata): **624**.
Eventi con simbolo valido (tutti i controlli a-e, prezzi presenti, nessun frazionamento): **264 = 42.3%** (soglia 60%).
Lettura piu' larga (solo simbolo, prezzi e controlli a, c, d; senza b ed e): 295 eventi.
Per forma del modulo (eventi trovati / validi): SC14D9C 59/27, SC 14D9 32/15, PREM14A 325/137, DEFM14A 208/85
Per anno (trovati / validi): 2016 106/26, 2017 108/44, 2018 90/36, 2019 82/25, 2020 48/18, 2021 83/55, 2022 56/33, 2023 51/27

Scartati per motivo (primo motivo che scatta):
* senza simbolo: prefisso di un fornitore di documenti: 152
* senza prezzi Alpaca: 62
* senza simbolo: documento principale senza simbolo valido: 45
* (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa': 38
* nessun prezzo nel giorno D: 24
* (e) prezzo di chiusura non aggiustato sotto 3 dollari: 22
* (b) meno di 60 giorni di prezzo prima: 11
* senza simbolo: nessun 10-K o 10-Q prima dell'evento: 4
* frazionamento o dividendo straordinario fra D-1 e D+5: 2

Diagnostica (non usata per scegliere): per le societa' ancora quotate oggi il simbolo dal documento coincide con un simbolo di oggi in 30 casi su 48.

## Scartati per simbolo riusato (a, c, d) con il simbolo, la societa' e il giorno D
* COHR | COHERENT INC | 2021-05-07 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* CTO | CTO Realty Growth, Inc. | 2020-10-20 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* CUB | CUBIC CORP /DE/ | 2021-03-09 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* DOW | DOW CHEMICAL CO /DE/ | 2016-06-10 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* DD | EIDP, Inc. | 2016-06-10 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* FHN | FIRST HORIZON CORP | 2022-04-13 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* AVHI | AV Homes, Inc. | 2018-08-27 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* HBAN | HUNTINGTON BANCSHARES INC /MD/ | 2021-02-18 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* IFF | INTERNATIONAL FLAVORS & FRAGRANCES INC | 2020-05-08 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* PHH | PHH CORP | 2017-03-16 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* PHH | PHH CORP | 2018-04-06 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* YUMA | Yuma Energy, Inc. | 2016-09-23 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* VAL | VALSPAR CORP | 2016-04-18 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* XRX | XEROX CORP | 2019-03-18 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* ZION | ZIONS BANCORPORATION, NATIONAL ASSOCIATI | 2018-07-16 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* MEG | MEDIA GENERAL INC | 2016-05-09 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* SCHW | SCHWAB CHARLES CORP | 2020-05-06 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* QDEL | QUIDEL CORP /DE/ | 2022-04-12 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* CA | CA, INC. | 2018-07-25 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* PKY | PARKWAY PROPERTIES INC | 2016-07-25 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* ECOL | US Ecology Holdings, Inc. | 2019-09-19 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* USG | USG CORP | 2018-07-23 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* GCI | GRIZZLY MERGER SUB 1, LLC | 2018-02-26 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* LION | FIDELITY SOUTHERN CORP | 2019-03-26 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* RPT | RPT Realty | 2023-11-10 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* CNR | Cornerstone Building Brands, Inc. | 2022-04-07 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* PX | LINDE INC | 2017-08-17 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* BGC | GENERAL CABLE CORP /DE/ | 2017-12-26 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* HR | HRTI, LLC | 2022-06-13 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* ANAT | AMERICAN NATIONAL INSURANCE CO | 2020-02-12 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* BBX | BBX CAPITAL CORP | 2016-11-09 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* ADTN | ADTRAN Holdings, Inc. | 2021-12-03 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* AZPN | ASPENTECH Corp | 2022-04-19 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* CLB | CORE LABORATORIES N V | 2023-03-01 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* ETP | Energy Transfer, LP | 2017-03-27 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* NCI | NAVIGANT CONSULTING INC | 2019-08-30 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* SBAC | SBA COMMUNICATIONS CORP | 2016-12-09 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* LLL | L3 TECHNOLOGIES, INC. | 2019-02-25 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'

## Scartati perche' il simbolo non si ricava o e' il prefisso di un fornitore (primi 60)
* AMERICAN SCIENCE & ENGINEERING, INC. | 2016-07-05 | senza simbolo: simbolo «A» derivato da 974 societa' diverse: prefisso di un fornitore di documenti
* AVON PRODUCTS INC | 2019-10-07 | senza simbolo: simbolo «A» derivato da 974 societa' diverse: prefisso di un fornitore di documenti
* Protective Insurance Corp | 2021-03-16 | senza simbolo: simbolo «FORM» derivato da 856 societa' diverse: prefisso di un fornitore di documenti
* BARD C R INC /NJ/ | 2017-07-03 | senza simbolo: documento senza simbolo valido (d356292d10q.htm)
* EARTHSTONE ENERGY INC | 2018-10-29 | senza simbolo: simbolo «A» derivato da 974 societa' diverse: prefisso di un fornitore di documenti
* TCF FINANCIAL CORP | 2021-02-18 | senza simbolo: documento senza simbolo valido (tcffinancial9302010-q.htm)
* CSS INDUSTRIES INC | 2020-01-21 | senza simbolo: simbolo «FY» derivato da 48 societa' diverse: prefisso di un fornitore di documenti
* EL PASO ELECTRIC CO /TX/ | 2019-07-17 | senza simbolo: simbolo «A» derivato da 974 societa' diverse: prefisso di un fornitore di documenti
* EMPIRE DISTRICT ELECTRIC CO | 2016-03-30 | senza simbolo: simbolo «A» derivato da 974 societa' diverse: prefisso di un fornitore di documenti
* FIRST REAL ESTATE INVESTMENT TRUST OF NE | 2020-02-14 | senza simbolo: simbolo «FORM» derivato da 856 societa' diverse: prefisso di un fornitore di documenti
* Gas Natural Inc. | 2016-11-10 | senza simbolo: simbolo «V» derivato da 465 societa' diverse: prefisso di un fornitore di documenti
* CRAWFORD UNITED Corp | 2016-02-10 | senza simbolo: simbolo «R» derivato da 34 societa' diverse: prefisso di un fornitore di documenti
* ID SYSTEMS INC | 2019-07-26 | senza simbolo: simbolo «FORM» derivato da 856 societa' diverse: prefisso di un fornitore di documenti
* INTERNATIONAL SPEEDWAY CORP | 2019-07-08 | senza simbolo: simbolo «A» derivato da 974 societa' diverse: prefisso di un fornitore di documenti
* JOHNSON CONTROLS INC | 2016-07-07 | senza simbolo: simbolo «Q» derivato da 285 societa' diverse: prefisso di un fornitore di documenti
* FURMANITE CORP | 2016-01-20 | senza simbolo: simbolo «FRM» derivato da 10 societa' diverse: prefisso di un fornitore di documenti
* Soluna Holdings, Inc | 2021-08-31 | senza simbolo: simbolo «G» derivato da 118 societa' diverse: prefisso di un fornitore di documenti
* SIEBERT FINANCIAL CORP | 2016-09-02 | senza simbolo: simbolo «N» derivato da 10 societa' diverse: prefisso di un fornitore di documenti
* MONMOUTH REAL ESTATE INVESTMENT CORP | 2021-07-26 | senza simbolo: simbolo «FORM» derivato da 856 societa' diverse: prefisso di un fornitore di documenti
* P&F INDUSTRIES INC | 2023-11-06 | senza simbolo: simbolo «TMB» derivato da 41 societa' diverse: prefisso di un fornitore di documenti
* PARADISE INC | 2019-05-06 | senza simbolo: simbolo «TV» derivato da 116 societa' diverse: prefisso di un fornitore di documenti
* QUAKER CHEMICAL CORP | 2017-06-06 | senza simbolo: simbolo «FORM» derivato da 856 societa' diverse: prefisso di un fornitore di documenti
* NEW RITE AID, LLC | 2017-03-03 | senza simbolo: simbolo «A» derivato da 974 societa' diverse: prefisso di un fornitore di documenti
* NEW RITE AID, LLC | 2018-06-26 | senza simbolo: simbolo «A» derivato da 974 societa' diverse: prefisso di un fornitore di documenti
* SECURITY LAND & DEVELOPMENT CORP | 2017-04-24 | senza simbolo: simbolo «FORM» derivato da 856 societa' diverse: prefisso di un fornitore di documenti
* SL INDUSTRIES INC | 2016-04-07 | senza simbolo: documento senza simbolo valido (d101836d10k.htm)
* Champion Homes, Inc. | 2018-02-28 | senza simbolo: documento senza simbolo valido (d507728d10q.htm)
* OBH Inc. | 2018-04-02 | senza simbolo: simbolo «FORM» derivato da 856 societa' diverse: prefisso di un fornitore di documenti
* STEWART INFORMATION SERVICES CORP | 2018-08-02 | senza simbolo: simbolo «A» derivato da 974 societa' diverse: prefisso di un fornitore di documenti
* ELIZABETH ARDEN INC | 2016-07-11 | senza simbolo: documento senza simbolo valido (10q_3qtrfy16.htm)
* SUPERVALU INC | 2018-08-21 | senza simbolo: simbolo «Q» derivato da 285 societa' diverse: prefisso di un fornitore di documenti
* TRINITY CAPITAL CORP | 2019-01-31 | senza simbolo: simbolo «FORM» derivato da 856 societa' diverse: prefisso di un fornitore di documenti
* WSI INDUSTRIES, INC. | 2018-09-24 | senza simbolo: simbolo «FORM» derivato da 856 societa' diverse: prefisso di un fornitore di documenti
* NEWPORT CORP | 2016-03-15 | senza simbolo: simbolo «A» derivato da 974 societa' diverse: prefisso di un fornitore di documenti
* NEVADA GOLD & CASINOS INC | 2018-12-03 | senza simbolo: simbolo «TV» derivato da 116 societa' diverse: prefisso di un fornitore di documenti
* Aon plc | 2020-05-11 | senza simbolo: simbolo «Q» derivato da 285 societa' diverse: prefisso di un fornitore di documenti
* ENZO BIOCHEM INC | 2023-04-13 | senza simbolo: simbolo «F» derivato da 336 societa' diverse: prefisso di un fornitore di documenti
* UNIFIED GROCERS, INC. | 2017-04-27 | senza simbolo: simbolo «CK» derivato da 19 societa' diverse: prefisso di un fornitore di documenti
* SUPREME INDUSTRIES INC | 2017-08-10 | senza simbolo: simbolo «A» derivato da 974 societa' diverse: prefisso di un fornitore di documenti
* SOFTECH INC | 2016-09-12 | senza simbolo: simbolo «F» derivato da 336 societa' diverse: prefisso di un fornitore di documenti
* CVB FINANCIAL CORP | 2018-05-08 | senza simbolo: documento senza simbolo valido (d496441d10k.htm)
* FIRSTMERIT CORP /OH/ | 2016-04-29 | senza simbolo: simbolo «A» derivato da 974 societa' diverse: prefisso di un fornitore di documenti
* EMC INSURANCE GROUP INC | 2019-06-24 | senza simbolo: simbolo «A» derivato da 974 societa' diverse: prefisso di un fornitore di documenti
* Xcerra Corp | 2017-08-07 | senza simbolo: documento senza simbolo valido (d374787d10q.htm)
* Xcerra Corp | 2018-07-31 | senza simbolo: documento senza simbolo valido (d572465d10q.htm)
* Cigna Holding Co | 2018-07-17 | senza simbolo: simbolo «A» derivato da 974 societa' diverse: prefisso di un fornitore di documenti
* MENTOR GRAPHICS CORP | 2016-12-05 | senza simbolo: simbolo «A» derivato da 974 societa' diverse: prefisso di un fornitore di documenti
* BANCORPSOUTH INC | 2017-08-16 | senza simbolo: simbolo «C» derivato da 414 societa' diverse: prefisso di un fornitore di documenti
* AARON'S INC | 2020-04-14 | senza simbolo: simbolo «A» derivato da 974 societa' diverse: prefisso di un fornitore di documenti
* NEOGEN CORP | 2022-03-21 | senza simbolo: documento senza simbolo valido (d221995d10q.htm)
* Gadsden Properties, Inc. | 2016-10-18 | senza simbolo: simbolo «S» derivato da 48 societa' diverse: prefisso di un fornitore di documenti
* SORL Auto Parts, Inc. | 2020-01-02 | senza simbolo: simbolo «F» derivato da 336 societa' diverse: prefisso di un fornitore di documenti
* NEWBRIDGE BANCORP | 2016-01-13 | senza simbolo: simbolo «V» derivato da 465 societa' diverse: prefisso di un fornitore di documenti
* ISRAMCO INC | 2019-09-06 | senza simbolo: documento senza simbolo valido (isramco20190630_10q.htm)
* ARCTIC CAT INC | 2017-01-25 | senza simbolo: documento senza simbolo valido (d442642d10q.htm)
* PANERA BREAD CO | 2017-05-12 | senza simbolo: simbolo «A» derivato da 974 societa' diverse: prefisso di un fornitore di documenti
* TRIBUNE MEDIA CO | 2017-09-07 | senza simbolo: simbolo «A» derivato da 974 societa' diverse: prefisso di un fornitore di documenti
* TRIBUNE MEDIA CO | 2019-01-10 | senza simbolo: simbolo «A» derivato da 974 societa' diverse: prefisso di un fornitore di documenti
* ELECTRO SCIENTIFIC INDUSTRIES INC | 2018-11-20 | senza simbolo: simbolo «FY» derivato da 48 societa' diverse: prefisso di un fornitore di documenti
* LiveRamp Holdings, Inc. | 2018-08-06 | senza simbolo: simbolo «A» derivato da 974 societa' diverse: prefisso di un fornitore di documenti

**NON MISURABILE**: la copertura e' sotto il 60% (REGOLE): nessun rendimento calcolato.
