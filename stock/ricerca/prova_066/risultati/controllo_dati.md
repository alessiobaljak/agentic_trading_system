# Prova 66: controllo dei dati (eventi e date; nessun rendimento di strategia)

Simboli con raw e all: 2354; righe con volume 0 o prezzo non positivo tolte: 33238; calendario 2016-01-04 - 2024-12-31 (2264 giorni).
Eventi con salto >= 15% e volume >= 5 volte la mediana che superano prezzo >= 3 $, frazionamenti e simbolo riusato: 2965.
Scartati (per motivo, ogni giorno D con salto >= 15%):
* volume sotto 5 volte la mediana: 5789
* prezzo prima del salto sotto 3 dollari: 1362
* meno di 60 giorni di prezzo prima: 477
* simbolo riusato: primo giorno senza volume: 19 (DJT 2022-01-18, DJT 2022-07-11, DJT 2022-11-07, DJT 2023-07-05, DJT 2023-07-21, DJT 2024-01-16, DJT 2024-01-22, DJT 2024-02-05, DJT 2024-02-15, DJT 2024-03-25, DJT 2024-03-26, DJT 2024-04-18, DJT 2024-07-15, DJT 2024-10-08, DJT 2024-10-10, DJT 2024-10-14, DJT 2024-10-16, DJT 2024-10-28, DJT 2024-11-08)
* frazionamento o dividendo straordinario: 8

Di cui con prezzo inchiodato (filtro base): 71; filtro largo: 152; salto >= 25% e base: 43.

Posizioni per variante (solo date):
* V1: {'eventi': 71, 'senza_barra_D6': 0, 'fine_dati': 0, 'simbolo_aperto': 1, 'posti_pieni': 0, 'tenute': 70}; massimo insieme 9; uscite {'uscito dalla borsa': 49, 'tenuta': 20, 'fine del periodo di sviluppo': 1}
* V2: {'eventi': 71, 'senza_barra_D6': 0, 'fine_dati': 0, 'simbolo_aperto': 1, 'posti_pieni': 0, 'tenute': 70}; massimo insieme 11; uscite {'uscito dalla borsa': 60, 'tenuta': 9, 'fine del periodo di sviluppo': 1}
* V3: {'eventi': 71, 'senza_barra_D6': 0, 'fine_dati': 0, 'simbolo_aperto': 1, 'posti_pieni': 0, 'tenute': 70}; massimo insieme 9; uscite {'uscito dalla borsa': 48, 'tenuta': 17, 'stop': 4, 'fine del periodo di sviluppo': 1}
* V4: {'eventi': 152, 'senza_barra_D6': 0, 'fine_dati': 0, 'simbolo_aperto': 3, 'posti_pieni': 0, 'tenute': 149}; massimo insieme 14; uscite {'tenuta': 71, 'uscito dalla borsa': 70, 'fine del periodo di sviluppo': 8}
* V5: {'eventi': 43, 'senza_barra_D6': 0, 'fine_dati': 0, 'simbolo_aperto': 0, 'posti_pieni': 0, 'tenute': 43}; massimo insieme 6; uscite {'uscito dalla borsa': 31, 'tenuta': 11, 'fine del periodo di sviluppo': 1}
* V6: {'eventi': 2965, 'senza_barra_D6': 22, 'fine_dati': 37, 'simbolo_aperto': 205, 'posti_pieni': 2344, 'tenute': 357}; massimo insieme 20; uscite {'tenuta': 318, 'uscito dalla borsa': 23, 'fine del periodo di sviluppo': 16}

Elenco degli eventi di ogni variante (simbolo, D, ingresso, uscita, motivo di uscita): `eventi_v1.csv` ... `eventi_v6.csv`. Elenco della V1:

simbolo | D | ingresso | uscita | uscita per
CLC | 2016-12-01 | 2016-12-09 | 2017-02-27 | uscito dalla borsa
MBLY | 2017-03-13 | 2017-03-21 | 2017-09-19 | tenuta
KS | 2018-01-29 | 2018-02-06 | 2018-08-07 | tenuta
PHH | 2018-02-28 | 2018-03-08 | 2018-09-06 | tenuta
XL | 2018-03-05 | 2018-03-13 | 2018-09-11 | tenuta
CA | 2018-07-12 | 2018-07-20 | 2019-01-22 | tenuta
SVU | 2018-07-26 | 2018-08-03 | 2018-10-19 | uscito dalla borsa
DNB | 2018-08-09 | 2018-08-17 | 2019-02-20 | tenuta
RHT | 2018-10-29 | 2018-11-06 | 2019-05-10 | tenuta
EQGP | 2018-11-30 | 2018-12-11 | 2019-01-10 | uscito dalla borsa
ELLI | 2019-02-12 | 2019-02-21 | 2019-04-16 | uscito dalla borsa
CTRL | 2019-05-09 | 2019-05-17 | 2019-07-31 | uscito dalla borsa
BPL | 2019-05-10 | 2019-05-20 | 2019-10-31 | uscito dalla borsa
OMN | 2019-07-03 | 2019-07-12 | 2020-01-10 | tenuta
CBM | 2019-08-07 | 2019-08-15 | 2019-12-03 | uscito dalla borsa
DRYS | 2019-08-19 | 2019-08-27 | 2019-10-10 | uscito dalla borsa
EEI | 2019-08-28 | 2019-09-06 | 2019-12-30 | uscito dalla borsa
SEMG | 2019-09-16 | 2019-09-24 | 2019-12-04 | uscito dalla borsa
AYR | 2019-11-06 | 2019-11-14 | 2020-03-27 | uscito dalla borsa
BREW | 2019-11-12 | 2019-11-20 | 2020-05-22 | tenuta
TCO | 2020-02-10 | 2020-02-19 | 2020-08-18 | tenuta
LM | 2020-02-18 | 2020-02-26 | 2020-07-31 | uscito dalla borsa
GCAP | 2020-02-27 | 2020-03-06 | 2020-07-30 | uscito dalla borsa
PTLA | 2020-05-05 | 2020-05-13 | 2020-07-01 | uscito dalla borsa
VAR | 2020-08-03 | 2020-08-11 | 2021-02-10 | tenuta
MNTA | 2020-08-19 | 2020-08-27 | 2020-09-30 | uscito dalla borsa
VRTU | 2020-09-10 | 2020-09-18 | 2021-02-10 | uscito dalla borsa
HDS | 2020-11-16 | 2020-11-24 | 2020-12-23 | uscito dalla borsa
MTSC | 2020-12-09 | 2020-12-17 | 2021-04-06 | uscito dalla borsa
RP | 2020-12-21 | 2020-12-30 | 2021-04-21 | uscito dalla borsa
CHNG | 2021-01-06 | 2021-01-14 | 2021-07-16 | tenuta
MIK | 2021-03-03 | 2021-03-11 | 2021-04-14 | uscito dalla borsa
PFPT | 2021-04-26 | 2021-05-04 | 2021-08-30 | uscito dalla borsa
UFS | 2021-05-11 | 2021-05-19 | 2021-11-16 | tenuta
QTS | 2021-06-07 | 2021-06-15 | 2021-08-31 | uscito dalla borsa
CXP | 2021-09-07 | 2021-09-15 | 2021-12-07 | uscito dalla borsa
ROG | 2021-11-02 | 2021-11-10 | 2022-05-12 | tenuta
GCP | 2021-12-06 | 2021-12-14 | 2022-06-15 | tenuta
VCRA | 2022-01-06 | 2022-01-14 | 2022-02-22 | uscito dalla borsa
ECOL | 2022-02-09 | 2022-02-17 | 2022-04-29 | uscito dalla borsa
TSEM | 2022-02-15 | 2022-02-24 | 2022-08-25 | tenuta
HMHC | 2022-02-22 | 2022-03-02 | 2022-04-06 | uscito dalla borsa
PLAN | 2022-03-21 | 2022-03-29 | 2022-06-21 | uscito dalla borsa
MN | 2022-04-01 | 2022-04-11 | 2022-10-11 | tenuta
BKEP | 2022-04-22 | 2022-05-02 | 2022-08-17 | uscito dalla borsa
SRLP | 2022-06-03 | 2022-06-13 | 2022-10-31 | uscito dalla borsa
ZEN | 2022-06-24 | 2022-07-05 | 2022-11-21 | uscito dalla borsa
EVOP | 2022-08-01 | 2022-08-09 | 2023-02-08 | tenuta
CCXI | 2022-08-04 | 2022-08-12 | 2022-10-19 | uscito dalla borsa
IRBT | 2022-08-05 | 2022-08-15 | 2023-02-14 | tenuta
NLSN | 2022-08-09 | 2022-08-17 | 2022-10-11 | uscito dalla borsa
STOR | 2022-09-15 | 2022-09-23 | 2023-02-02 | uscito dalla borsa
VVNT | 2022-12-06 | 2022-12-14 | 2023-03-09 | uscito dalla borsa
COUP | 2022-12-12 | 2022-12-20 | 2023-02-27 | uscito dalla borsa
HZNP | 2022-12-12 | 2022-12-20 | 2023-06-23 | tenuta
DSEY | 2023-03-08 | 2023-03-16 | 2023-07-05 | uscito dalla borsa
ARNC | 2023-05-04 | 2023-05-12 | 2023-08-17 | uscito dalla borsa
BKI | 2023-07-17 | 2023-07-25 | 2023-09-01 | uscito dalla borsa
RETA | 2023-07-28 | 2023-08-07 | 2023-09-25 | uscito dalla borsa
TRHC | 2023-08-07 | 2023-08-15 | 2023-11-02 | uscito dalla borsa
SPLK | 2023-09-21 | 2023-09-29 | 2024-03-15 | uscito dalla borsa
KRTX | 2023-12-22 | 2024-01-03 | 2024-03-15 | uscito dalla borsa
EVBG | 2024-02-05 | 2024-02-13 | 2024-07-01 | uscito dalla borsa
DOOR | 2024-02-09 | 2024-02-20 | 2024-05-14 | uscito dalla borsa
HIBB | 2024-04-23 | 2024-05-01 | 2024-07-24 | uscito dalla borsa
AAN | 2024-06-17 | 2024-06-26 | 2024-10-03 | uscito dalla borsa
SILK | 2024-06-18 | 2024-06-27 | 2024-09-16 | uscito dalla borsa
CHUY | 2024-07-18 | 2024-07-26 | 2024-10-10 | uscito dalla borsa
TWKS | 2024-08-05 | 2024-08-13 | 2024-11-12 | uscito dalla borsa
AE | 2024-11-12 | 2024-11-20 | 2024-12-31 | fine del periodo di sviluppo
