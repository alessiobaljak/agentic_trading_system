# Prova 70: copertura dei simboli (nessun rendimento calcolato)

Societa' con moduli scaricati: 2143 con almeno un evento; eventi trovati 2016-2023 (regola dei 180 giorni di borsa applicata): **2260**.
Eventi con simbolo valido (tutti i controlli a-e, prezzi presenti, nessun frazionamento): **931 = 41.2%** (soglia 60%).
Lettura piu' larga (solo simbolo, prezzi e controlli a, c, d; senza b ed e): 1069 eventi.
Per forma del modulo (eventi trovati / validi): SC14D9C 242/120, SC 14D9 150/34, PREM14A 1082/473, DEFM14A 786/304
Senza il rifiuto dei prefissi dei fornitori (simbolo accettato com'e' se 1-5 lettere e non d + cifre): 1535 eventi al massimo (alcuni cadrebbero ai controlli successivi; i simboli sarebbero di societa' sbagliate).
Diagnostica di riserva (non scritta nelle regole, non usata per decidere): risalendo ai 10-K e 10-Q precedenti per il simbolo, eventi con simbolo valido 1010 su 2260 = 44.7% (di cui 79 dal simbolo di riserva).
Per anno (trovati / validi): 2016 303/80, 2017 283/107, 2018 293/113, 2019 266/88, 2020 214/76, 2021 344/186, 2022 292/152, 2023 265/129

Scartati per motivo (primo motivo che scatta):
* senza simbolo: prefisso di un fornitore di documenti: 604
* senza simbolo: documento principale senza simbolo valido: 215
* (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa': 131
* (e) prezzo di chiusura non aggiustato sotto 3 dollari: 119
* senza prezzi Alpaca: 112
* nessun prezzo nel giorno D: 81
* senza simbolo: nessun 10-K o 10-Q prima dell'evento: 28
* (b) meno di 60 giorni di prezzo prima: 25
* frazionamento o dividendo straordinario fra D-1 e D+5: 9
* (a) vuoto di prezzo oltre 20 giorni nei 252 prima: 3
* (c) il primo giorno del simbolo senza volume: 2

Diagnostica (non usata per scegliere): per le societa' ancora quotate oggi il simbolo dal documento coincide con un simbolo di oggi in 76 casi su 159.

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
* NILE | BLUE NILE INC | 2016-11-30 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* SONS | Sonus, Inc. | 2017-09-22 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* ARB | AMERICAN RIVER BANKSHARES | 2021-06-28 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* MON | MONSANTO CO /NEW/ | 2016-05-25 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* ATHN | ATHENAHEALTH INC | 2018-12-06 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* FMC | FMC TECHNOLOGIES INC | 2016-10-26 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* STX | Seagate Technology Holdings plc | 2021-03-03 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* GXP | GREAT PLAINS ENERGY INC | 2016-08-26 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* BG | BUNGELTD | 2023-07-27 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* FNB | FNB BANCORP/CA/ | 2018-04-23 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* DCT | DCT Industrial Trust Inc. | 2018-07-11 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* AMTD | TD AMERITRADE HOLDING CORP | 2020-05-06 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* EEM | ENBRIDGE ENERGY MANAGEMENT L L C | 2018-11-12 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* NSH | NuStar GP Holdings, LLC | 2018-06-25 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* CMPR | CIMPRESS plc | 2019-08-22 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* NSR | NEUSTAR INC | 2017-01-17 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* CATM | CARDTRONICS PLC | 2016-05-20 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* STON | STONEMOR PARTNERS LP | 2019-11-18 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* MIC | Macquarie Infrastructure Corp | 2021-04-05 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* NATL | National Interstate CORP | 2016-08-16 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* EDR | Education Realty Trust, Inc. | 2018-07-26 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* FOX | TWENTY-FIRST CENTURY FOX, INC. | 2018-05-30 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* AMBR | Amber Road, Inc. | 2019-05-14 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* LOV | SPARK NETWORKS INC | 2017-10-04 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* BV | Bazaarvoice Inc | 2017-12-18 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* LQDA | Liquidia Technologies Inc | 2020-09-17 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* TAL | TAL International Group, Inc. | 2016-05-09 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* FNF | Fidelity National Financial, Inc. | 2017-10-19 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* VIA | Viacom Inc. | 2019-10-28 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* AVDR | AVEDRO INC | 2019-10-18 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* XERS | XERIS PHARMACEUTICALS INC | 2021-07-30 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* DK | Delek US Energy, Inc. | 2017-05-30 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* INST | INSTRUCTURE INC | 2019-12-23 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* CBNK | CHICOPEE BANCORP, INC. | 2016-08-12 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* LGCY | LEGACY RESERVES LP | 2018-08-06 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* PRMW | Primo Water Holdings LLC | 2020-01-29 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* OB | OneBeacon Insurance Group, Ltd. | 2017-05-25 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* SE | Spectra Energy Corp. | 2016-11-15 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* FIG | Fortress Investment Group LLC | 2017-04-26 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* HF | HFF, Inc. | 2019-06-03 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* ZYME | Zymeworks BC Inc. | 2022-09-06 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* KW | Kennedy-Wilson Holdings, Inc. | 2017-06-27 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* APO | Apollo Asset Management, Inc. | 2021-11-05 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* WES | Western Midstream Operating, LP | 2019-01-28 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* VRS | Billerud Americas Corp | 2019-12-11 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* ECHO | Echo Global Logistics, Inc. | 2021-10-06 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* RDUS | Radius Health, Inc. | 2022-06-24 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* NE | Noble Corp | 2022-04-11 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* JIVE | Jive Software, Inc. | 2017-05-02 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* CLNY | Colony Capital, Inc. | 2016-11-21 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* ST | Sensata Technologies Holding plc | 2018-01-22 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* CAPN | SOLENO THERAPEUTICS INC | 2017-01-06 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* SPB | Spectrum Brands Legacy, Inc. | 2018-06-12 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* HCOM | Hawaiian Telcom Holdco, Inc. | 2017-10-06 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* COR | CoreSite Realty Corp | 2021-11-16 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* EVER | TIAA FSB Holdings, Inc. | 2016-09-09 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* NTRP | Neurotrope, Inc. | 2020-11-03 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* RATE | Bankrate, Inc. | 2017-07-31 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* RESI | Front Yard Residential Corp | 2020-03-12 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* AAMC | Front Yard Residential Corp | 2020-12-08 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* RXDX | Ignyta, Inc. | 2017-12-22 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* XONE | ExOne Co | 2021-10-11 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* PFSI | PNMAC Holdings, Inc. | 2018-09-19 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* LBTYA | Liberty Global Ltd. | 2023-04-24 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* MTCH | Match Group Holdings II, LLC | 2020-05-01 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* EVHC | Envision Healthcare Holdings, Inc. | 2016-10-21 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* PBF | PBF Logistics LP | 2022-10-25 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* SSL | SunEdison Semiconductor Ltd | 2016-09-19 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* FTAI | FTAI Aviation Ltd. | 2022-10-12 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* INFO | IHS Markit Ltd. | 2021-01-25 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* WTRE | Watford Holdings Ltd. | 2021-01-04 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* DM | Dominion Energy Midstream Partners, LP | 2019-01-25 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* AINC | Ashford Inc. | 2019-09-06 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* CIVI | Civitas Solutions, Inc. | 2019-01-23 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* CADE | Cadence Bancorporation | 2021-05-28 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* INOV | Inovalon Holdings, Inc. | 2021-09-17 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* GLBL | TERRAFORM GLOBAL, INC. | 2017-09-12 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* STE | STERIS Ltd | 2019-01-31 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* GCI | Gannett Media Corp. | 2019-10-11 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* HZN | Horizon Global Corp | 2023-01-04 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* VSM | Versum Materials, Inc. | 2019-03-21 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* LOGC | LogicBio Therapeutics, Inc. | 2022-10-04 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* WRD | Brazos Valley Longhorn, L.L.C. | 2018-12-26 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* BHVN | Biohaven Pharmaceutical Holding Co Ltd. | 2022-07-05 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* XPER | Xperi Corp | 2020-04-23 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* SWX | Southwest Gas Holdings, Inc. | 2021-10-15 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* STR | STR Sub Inc. | 2022-11-25 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* LIN | LINDE PLC | 2022-11-23 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* BRAC | All In FutureTech Alliance, Inc. | 2019-02-15 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* DM | Desktop Metal, Inc. | 2023-08-28 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* BRBR | BELLRING BRANDS, INC. | 2022-02-04 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* SKIL | Skillsoft Corp. | 2022-02-14 | (c) il primo giorno del simbolo senza volume
* OUST | Ouster, Inc. | 2022-12-15 | (c) il primo giorno del simbolo senza volume
* DD | Codere Online U.S. Corp. | 2021-10-28 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* AMAM | Ambrx Biopharma Cayman, Inc. | 2023-09-18 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* SPAQ | Spartan Acquisition Corp. III | 2022-02-11 | (d) barre con volume oltre 30 giorni dopo il 25-NSE: simbolo passato a un'altra societa'
* TPBA | TPB Acquisition Corp I | 2023-02-06 | (a) vuoto di prezzo oltre 20 giorni nei 252 prima
* BSGAU | Blue Safari Group Acquisition Corp | 2022-11-02 | (a) vuoto di prezzo oltre 20 giorni nei 252 prima
* CLINU | Aedis Energy Inc. | 2023-11-14 | (a) vuoto di prezzo oltre 20 giorni nei 252 prima

## Scartati perche' il simbolo non si ricava o e' il prefisso di un fornitore (primi 60)
* AMERICAN SCIENCE & ENGINEERING, INC. | 2016-07-05 | senza simbolo: simbolo «A» derivato da 2033 societa' diverse: prefisso di un fornitore di documenti
* AVON PRODUCTS INC | 2019-10-07 | senza simbolo: simbolo «A» derivato da 2033 societa' diverse: prefisso di un fornitore di documenti
* Protective Insurance Corp | 2021-03-16 | senza simbolo: simbolo «FORM» derivato da 2449 societa' diverse: prefisso di un fornitore di documenti
* BARD C R INC /NJ/ | 2017-07-03 | senza simbolo: documento senza simbolo valido (d356292d10q.htm)
* EARTHSTONE ENERGY INC | 2018-10-29 | senza simbolo: simbolo «A» derivato da 2033 societa' diverse: prefisso di un fornitore di documenti
* TCF FINANCIAL CORP | 2021-02-18 | senza simbolo: documento senza simbolo valido (tcffinancial9302010-q.htm)
* CSS INDUSTRIES INC | 2020-01-21 | senza simbolo: simbolo «FY» derivato da 65 societa' diverse: prefisso di un fornitore di documenti
* SUNation Energy, Inc. | 2021-06-07 | senza simbolo: simbolo «CSI» derivato da 5 societa' diverse: prefisso di un fornitore di documenti
* EL PASO ELECTRIC CO /TX/ | 2019-07-17 | senza simbolo: simbolo «A» derivato da 2033 societa' diverse: prefisso di un fornitore di documenti
* EMPIRE DISTRICT ELECTRIC CO | 2016-03-30 | senza simbolo: simbolo «A» derivato da 2033 societa' diverse: prefisso di un fornitore di documenti
* FIRST REAL ESTATE INVESTMENT TRUST OF NE | 2020-02-14 | senza simbolo: simbolo «FORM» derivato da 2449 societa' diverse: prefisso di un fornitore di documenti
* Gas Natural Inc. | 2016-11-10 | senza simbolo: simbolo «V» derivato da 1379 societa' diverse: prefisso di un fornitore di documenti
* CRAWFORD UNITED Corp | 2016-02-10 | senza simbolo: simbolo «R» derivato da 66 societa' diverse: prefisso di un fornitore di documenti
* ID SYSTEMS INC | 2019-07-26 | senza simbolo: simbolo «FORM» derivato da 2449 societa' diverse: prefisso di un fornitore di documenti
* INTERNATIONAL SPEEDWAY CORP | 2019-07-08 | senza simbolo: simbolo «A» derivato da 2033 societa' diverse: prefisso di un fornitore di documenti
* JOHNSON CONTROLS INC | 2016-07-07 | senza simbolo: simbolo «Q» derivato da 484 societa' diverse: prefisso di un fornitore di documenti
* FURMANITE CORP | 2016-01-20 | senza simbolo: simbolo «FRM» derivato da 21 societa' diverse: prefisso di un fornitore di documenti
* Soluna Holdings, Inc | 2021-08-31 | senza simbolo: simbolo «G» derivato da 340 societa' diverse: prefisso di un fornitore di documenti
* SIEBERT FINANCIAL CORP | 2016-09-02 | senza simbolo: simbolo «N» derivato da 43 societa' diverse: prefisso di un fornitore di documenti
* MONMOUTH REAL ESTATE INVESTMENT CORP | 2021-07-26 | senza simbolo: simbolo «FORM» derivato da 2449 societa' diverse: prefisso di un fornitore di documenti
* P&F INDUSTRIES INC | 2023-11-06 | senza simbolo: simbolo «TMB» derivato da 182 societa' diverse: prefisso di un fornitore di documenti
* PARADISE INC | 2019-05-06 | senza simbolo: simbolo «TV» derivato da 382 societa' diverse: prefisso di un fornitore di documenti
* QUAKER CHEMICAL CORP | 2017-06-06 | senza simbolo: simbolo «FORM» derivato da 2449 societa' diverse: prefisso di un fornitore di documenti
* NEW RITE AID, LLC | 2017-03-03 | senza simbolo: simbolo «A» derivato da 2033 societa' diverse: prefisso di un fornitore di documenti
* NEW RITE AID, LLC | 2018-06-26 | senza simbolo: simbolo «A» derivato da 2033 societa' diverse: prefisso di un fornitore di documenti
* SECURITY LAND & DEVELOPMENT CORP | 2017-04-24 | senza simbolo: simbolo «FORM» derivato da 2449 societa' diverse: prefisso di un fornitore di documenti
* SL INDUSTRIES INC | 2016-04-07 | senza simbolo: documento senza simbolo valido (d101836d10k.htm)
* Champion Homes, Inc. | 2018-02-28 | senza simbolo: documento senza simbolo valido (d507728d10q.htm)
* OBH Inc. | 2018-04-02 | senza simbolo: simbolo «FORM» derivato da 2449 societa' diverse: prefisso di un fornitore di documenti
* STEWART INFORMATION SERVICES CORP | 2018-08-02 | senza simbolo: simbolo «A» derivato da 2033 societa' diverse: prefisso di un fornitore di documenti
* ELIZABETH ARDEN INC | 2016-07-11 | senza simbolo: documento senza simbolo valido (10q_3qtrfy16.htm)
* SUPERVALU INC | 2018-08-21 | senza simbolo: simbolo «Q» derivato da 484 societa' diverse: prefisso di un fornitore di documenti
* TRINITY CAPITAL CORP | 2019-01-31 | senza simbolo: simbolo «FORM» derivato da 2449 societa' diverse: prefisso di un fornitore di documenti
* WSI INDUSTRIES, INC. | 2018-09-24 | senza simbolo: simbolo «FORM» derivato da 2449 societa' diverse: prefisso di un fornitore di documenti
* NEWPORT CORP | 2016-03-15 | senza simbolo: simbolo «A» derivato da 2033 societa' diverse: prefisso di un fornitore di documenti
* NEVADA GOLD & CASINOS INC | 2018-12-03 | senza simbolo: simbolo «TV» derivato da 382 societa' diverse: prefisso di un fornitore di documenti
* Aon plc | 2020-05-11 | senza simbolo: simbolo «Q» derivato da 484 societa' diverse: prefisso di un fornitore di documenti
* ENZO BIOCHEM INC | 2023-04-13 | senza simbolo: simbolo «F» derivato da 1908 societa' diverse: prefisso di un fornitore di documenti
* UNIFIED GROCERS, INC. | 2017-04-27 | senza simbolo: simbolo «CK» derivato da 153 societa' diverse: prefisso di un fornitore di documenti
* SUPREME INDUSTRIES INC | 2017-08-10 | senza simbolo: simbolo «A» derivato da 2033 societa' diverse: prefisso di un fornitore di documenti
* SOFTECH INC | 2016-09-12 | senza simbolo: simbolo «F» derivato da 1908 societa' diverse: prefisso di un fornitore di documenti
* CVB FINANCIAL CORP | 2018-05-08 | senza simbolo: documento senza simbolo valido (d496441d10k.htm)
* FIRSTMERIT CORP /OH/ | 2016-04-29 | senza simbolo: simbolo «A» derivato da 2033 societa' diverse: prefisso di un fornitore di documenti
* CA, INC. | 2018-07-25 | senza simbolo: simbolo «CA» derivato da 5 societa' diverse: prefisso di un fornitore di documenti
* EMC INSURANCE GROUP INC | 2019-06-24 | senza simbolo: simbolo «A» derivato da 2033 societa' diverse: prefisso di un fornitore di documenti
* Xcerra Corp | 2017-08-07 | senza simbolo: documento senza simbolo valido (d374787d10q.htm)
* Xcerra Corp | 2018-07-31 | senza simbolo: documento senza simbolo valido (d572465d10q.htm)
* Cigna Holding Co | 2018-07-17 | senza simbolo: simbolo «A» derivato da 2033 societa' diverse: prefisso di un fornitore di documenti
* MENTOR GRAPHICS CORP | 2016-12-05 | senza simbolo: simbolo «A» derivato da 2033 societa' diverse: prefisso di un fornitore di documenti
* BANCORPSOUTH INC | 2017-08-16 | senza simbolo: simbolo «C» derivato da 736 societa' diverse: prefisso di un fornitore di documenti
* AARON'S INC | 2020-04-14 | senza simbolo: simbolo «A» derivato da 2033 societa' diverse: prefisso di un fornitore di documenti
* NEOGEN CORP | 2022-03-21 | senza simbolo: documento senza simbolo valido (d221995d10q.htm)
* Gadsden Properties, Inc. | 2016-10-18 | senza simbolo: simbolo «S» derivato da 272 societa' diverse: prefisso di un fornitore di documenti
* SORL Auto Parts, Inc. | 2020-01-02 | senza simbolo: simbolo «F» derivato da 1908 societa' diverse: prefisso di un fornitore di documenti
* NEWBRIDGE BANCORP | 2016-01-13 | senza simbolo: simbolo «V» derivato da 1379 societa' diverse: prefisso di un fornitore di documenti
* ISRAMCO INC | 2019-09-06 | senza simbolo: documento senza simbolo valido (isramco20190630_10q.htm)
* ARCTIC CAT INC | 2017-01-25 | senza simbolo: documento senza simbolo valido (d442642d10q.htm)
* PANERA BREAD CO | 2017-05-12 | senza simbolo: simbolo «A» derivato da 2033 societa' diverse: prefisso di un fornitore di documenti
* TRIBUNE MEDIA CO | 2017-09-07 | senza simbolo: simbolo «A» derivato da 2033 societa' diverse: prefisso di un fornitore di documenti
* TRIBUNE MEDIA CO | 2019-01-10 | senza simbolo: simbolo «A» derivato da 2033 societa' diverse: prefisso di un fornitore di documenti

**NON MISURABILE**: la copertura e' sotto il 60% (REGOLE): nessun rendimento calcolato.
