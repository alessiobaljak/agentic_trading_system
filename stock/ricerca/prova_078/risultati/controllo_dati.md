# Prova 78: controllo dei dati (solo date, simboli, motivi, prezzo e volume di ieri; nessun rendimento)

Righe con una gamba in uscita e E fra il 4/1/2016 e il 31/12/2024: 981. Elenco intero in `eventi.csv`.
Pagine: 2026-12-16T11:01:27+00:00 stato 200 byte 333780 | 2026-12-16T11:01:28+00:00 stato 200 byte 298229

## Righe con data d'annuncio per indice e anno (se sotto il 50% l'anno e' escluso)
indice-anno | con data / righe
400-2016 | 0/53  ESCLUSO
400-2017 | 22/54  ESCLUSO
400-2018 | 34/50
400-2019 | 50/51
400-2020 | 46/46
400-2021 | 52/52
400-2022 | 45/45
400-2023 | 60/60
400-2024 | 41/41
500-2016 | 28/30
500-2017 | 27/29
500-2018 | 23/23
500-2019 | 26/26
500-2020 | 19/20
500-2021 | 20/20
500-2022 | 21/22
500-2023 | 15/17
500-2024 | 19/19
600-2019 | 4/4
600-2020 | 51/51
600-2021 | 57/58
600-2022 | 60/60
600-2023 | 94/94
600-2024 | 75/77

## Eventi esclusi per motivo (tutti gli indici)
* tenuto: 293
* escluso: esclusa: il motivo contiene «acquir»: 289
* escluso: anno AAAA del 400 con meno del 50% di righe con data: 107
* escluso: migrazione verso l'alto (non si vende allo scoperto): 86
* scartato: chiusura sotto 5 $: 63
* escluso: esclusa: motivo non riconosciuto (ne' fusione ne' uscita per dimensione): 46
* escluso: esclusa: il motivo contiene «spin»: 15
* escluso: senza data d'annuncio: 14
* scartato: simbolo riusato: nome Alpaca : 13
* escluso: esclusa: il motivo contiene «merg»: 12
* escluso: E-A = N giorni di borsa (fuori da 1-15): 11
* escluso: esclusa: il motivo contiene «bankrupt»: 6
* scartato: simbolo riusato: salto di prezzo oltre 50 volte in un giorno: 6
* escluso: S&P 600 prima del 2020: 4
* scartato: simbolo riusato o storia insufficiente: vuoto di N giorni d: 4
* scartato: simbolo riusato o storia insufficiente: vuoto di N giorni : 3
* scartato: volume medio a N giorni 59,608 sotto 100.000: 1
* scartato: volume medio a N giorni 68,879 sotto 100.000: 1
* scartato: volume medio a N giorni 96,504 sotto 100.000: 1
* scartato: volume medio a N giorni 63,105 sotto 100.000: 1
* scartato: volume medio a N giorni 83,565 sotto 100.000: 1
* scartato: volume medio a N giorni 56,407 sotto 100.000: 1
* scartato: volume medio a N giorni 44,155 sotto 100.000: 1
* scartato: volume medio a N giorni 77,236 sotto 100.000: 1
* scartato: volume medio a N giorni 84,385 sotto 100.000: 1

## Eventi tenuti per classe, indice e anno
classe-indice | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024
migrazione_basso-400>600 | 0 | 0 | 0 | 0 | 14 | 23 | 22 | 38 | 24
migrazione_basso-500>400/600 | 2 | 8 | 5 | 2 | 7 | 9 | 5 | 7 | 12
pura-400 | 0 | 0 | 1 | 7 | 1 | 0 | 0 | 3 | 0
pura-500 | 0 | 0 | 0 | 3 | 0 | 0 | 2 | 1 | 0
pura-600 | 0 | 0 | 0 | 0 | 3 | 3 | 11 | 45 | 35

## Giorni da A a E (eventi tenuti)
{3.0: 35, 4.0: 32, 5.0: 24, 6.0: 32, 7.0: 1, 8.0: 1, 9.0: 1, 10.0: 59, 11.0: 108}

## Fonte della data d'annuncio (eventi tenuti)
{'date=': 280, 'indirizzo': 13}

## Posizioni per variante (solo date)
* V1: tenuti 109 (tabella 109), senza titolo 0, prima del periodo 0, n troppo corto 0, senza barra all'ingresso 0, saltati per posti pieni 0, massimo di gambe insieme 15, uscita per fine dati o titolo uscito 0/0; per indice e anno {'400': {2018: 1, 2019: 7, 2020: 1, 2023: 3}, '600': {2020: 3, 2021: 3, 2022: 11, 2023: 45, 2024: 35}}
* V2: tenuti 109 (tabella 109), senza titolo 0, prima del periodo 0, n troppo corto 0, senza barra all'ingresso 0, saltati per posti pieni 0, massimo di gambe insieme 15, uscita per fine dati o titolo uscito 0/0; per indice e anno {'400': {2018: 1, 2019: 7, 2020: 1, 2023: 3}, '600': {2020: 3, 2021: 3, 2022: 11, 2023: 45, 2024: 35}}
* V3: tenuti 178 (tabella 178), senza titolo 0, prima del periodo 0, n troppo corto 0, senza barra all'ingresso 0, saltati per posti pieni 0, massimo di gambe insieme 10, uscita per fine dati o titolo uscito 0/0; per indice e anno {'400>600': {2020: 14, 2021: 23, 2022: 22, 2023: 38, 2024: 24}, '500>400': {2016: 2, 2017: 8, 2018: 5, 2019: 2, 2020: 5, 2021: 9, 2022: 5, 2023: 1, 2024: 6}, '500>600': {2020: 2, 2023: 6, 2024: 6}}
* V4: tenuti 285 (tabella 293), senza titolo 0, prima del periodo 0, n troppo corto 0, senza barra all'ingresso 0, saltati per posti pieni 8, massimo di gambe insieme 20, uscita per fine dati o titolo uscito 0/1; per indice e anno {'400': {2018: 1, 2019: 7, 2020: 1, 2023: 3}, '400>600': {2020: 14, 2021: 23, 2022: 22, 2023: 37, 2024: 23}, '500': {2019: 3, 2022: 2, 2023: 1}, '500>400': {2016: 2, 2017: 8, 2018: 5, 2019: 2, 2020: 5, 2021: 9, 2022: 5, 2023: 1, 2024: 6}, '500>600': {2020: 2, 2023: 5, 2024: 6}, '600': {2020: 3, 2021: 3, 2022: 11, 2023: 41, 2024: 34}}
* V5: tenuti 109 (tabella 109), senza titolo 0, prima del periodo 0, n troppo corto 0, senza barra all'ingresso 0, saltati per posti pieni 0, massimo di gambe insieme 15, uscita per fine dati o titolo uscito 0/0; per indice e anno {'400': {2018: 1, 2019: 7, 2020: 1, 2023: 3}, '600': {2020: 3, 2021: 3, 2022: 11, 2023: 45, 2024: 35}}
* V6: tenuti 109 (tabella 109), senza titolo 0, prima del periodo 0, n troppo corto 0, senza barra all'ingresso 0, saltati per posti pieni 0, massimo di gambe insieme 15, uscita per fine dati o titolo uscito 0/0; per indice e anno {'400': {2018: 1, 2019: 7, 2020: 1, 2023: 3}, '600': {2020: 3, 2021: 3, 2022: 11, 2023: 45, 2024: 35}}

## Titoli scartati dopo la classe (98): simbolo riusato, prezzo sotto 5 $ o volume sotto 100.000
CNX 2016-03-04 (simbolo riusato: nome Alpaca ['CNX Resources ); OI 2016-12-02 (simbolo riusato: nome Alpaca ['O-I Glass, Inc); FTR 2017-03-20 (chiusura 2.67 sotto 5 $); CHK 2018-03-19 (chiusura 3.10 sotto 5 $); MDR 2019-09-23 (chiusura 4.97 sotto 5 $); MNK 2019-09-23 (chiusura 1.87 sotto 5 $); QEP 2019-09-23 (chiusura 3.79 sotto 5 $); RRC 2019-09-23 (chiusura 3.93 sotto 5 $); VAL 2019-09-23 (simbolo riusato: salto di prezzo oltre 50 vol); CPE 2019-09-26 (chiusura 4.53 sotto 5 $); BID 2019-10-03 (simbolo riusato: nome Alpaca ['Tribeca Strate); M 2020-04-06 (chiusura 4.91 sotto 5 $); ACOR 2020-05-12 (simbolo riusato: nome Alpaca ['Allspring Fund); LXU 2020-06-01 (chiusura 1.43 sotto 5 $); NE 2020-06-01 (simbolo riusato o storia insufficiente: vuoto); MDRX 2020-06-22 (simbolo riusato: nome Alpaca ['VERADIGM INC C); CBL 2020-06-22 (simbolo riusato: salto di prezzo oltre 50 vol); HPR 2020-06-22 (chiusura 0.47 sotto 5 $); TLRD 2020-06-22 (chiusura 1.27 sotto 5 $); TTI 2020-06-22 (chiusura 0.50 sotto 5 $); BGG 2020-06-30 (chiusura 1.34 sotto 5 $); CDR 2020-08-03 (chiusura 0.95 sotto 5 $); VAL 2020-08-17 (simbolo riusato: salto di prezzo oltre 50 vol); REI 2020-09-01 (chiusura 0.97 sotto 5 $); ATI 2020-09-21 (simbolo riusato: nome Alpaca ['ATI Inc.'] sen); RIG 2020-09-21 (chiusura 1.34 sotto 5 $); COTY 2020-09-21 (chiusura 3.87 sotto 5 $); EXPR 2020-09-21 (chiusura 0.98 sotto 5 $); PEI 2020-09-21 (chiusura 1.01 sotto 5 $); GTX 2020-09-25 (simbolo riusato o storia insufficiente: vuoto); OAS 2020-10-05 (simbolo riusato: salto di prezzo oltre 50 vol); NR 2020-10-07 (chiusura 0.94 sotto 5 $); MD 2020-11-13 (simbolo riusato: nome Alpaca ['Pediatrix Medi); GPOR 2020-11-13 (simbolo riusato: salto di prezzo oltre 50 vol); WPG 2020-11-13 (chiusura 0.64 sotto 5 $); GEOS 2020-12-02 (volume medio a 20 giorni 59,608 sotto 100.000); RRD 2020-12-02 (chiusura 1.72 sotto 5 $); VNT 2021-03-22 (simbolo riusato o storia insufficiente: vuoto); EXTN 2021-03-22 (chiusura 4.40 sotto 5 $); GNW 2021-05-03 (chiusura 3.82 sotto 5 $); LCI 2021-06-04 (chiusura 4.94 sotto 5 $); BELFB 2021-08-03 (volume medio a 20 giorni 68,879 sotto 100.000); INT 2021-08-04 (simbolo riusato: nome Alpaca ['Corgi INTC 2x ); MSTR 2021-09-20 (simbolo riusato: nome Alpaca ['Strategy Inc C); TISI 2021-09-20 (chiusura 4.51 sotto 5 $); UIHC 2021-09-20 (chiusura 3.71 sotto 5 $); IVC 2021-11-05 (chiusura 4.81 sotto 5 $); SPPI 2022-02-03 (chiusura 0.95 sotto 5 $); UE 2022-02-18 (simbolo riusato: nome Alpaca ['UBRAN EDGE PRO); BNED 2022-04-04 (chiusura 4.08 sotto 5 $); ENDP 2022-06-21 (chiusura 0.59 sotto 5 $); LYLT 2022-07-05 (chiusura 4.20 sotto 5 $); CAMP 2022-09-19 (simbolo riusato: nome Alpaca ['CAMP4 Therapeu); FOSL 2022-09-19 (chiusura 4.31 sotto 5 $); GLT 2022-09-19 (chiusura 4.94 sotto 5 $); UFI 2022-11-02 (volume medio a 20 giorni 96,504 sotto 100.000); MBC 2022-12-19 (simbolo riusato o storia insufficiente: vuoto); CATO 2022-12-19 (volume medio a 20 giorni 63,105 sotto 100.000); DBD 2022-12-19 (simbolo riusato: salto di prezzo oltre 50 vol); DHC 2022-12-19 (chiusura 0.99 sotto 5 $); TUP 2022-12-19 (chiusura 4.66 sotto 5 $); RXO 2023-01-05 (simbolo riusato o storia insufficiente: vuoto); LUMN 2023-03-20 (chiusura 3.17 sotto 5 $); BBBY 2023-03-20 (chiusura 1.49 sotto 5 $); FSP 2023-03-20 (chiusura 2.42 sotto 5 $); ILPT 2023-03-20 (chiusura 4.23 sotto 5 $); MPAA 2023-03-20 (volume medio a 20 giorni 83,565 sotto 100.000); ORGO 2023-03-20 (chiusura 2.92 sotto 5 $); UIS 2023-03-20 (chiusura 4.88 sotto 5 $); WW 2023-03-20 (chiusura 4.25 sotto 5 $); NKTR 2023-04-05 (chiusura 0.73 sotto 5 $); SPWR 2023-06-19 (volume medio a 20 giorni 56,407 sotto 100.000); BOOM 2023-06-19 (simbolo riusato: nome Alpaca ['DMC Global Inc); CARA 2023-06-19 (chiusura 3.09 sotto 5 $); DOUG 2023-06-19 (chiusura 2.94 sotto 5 $); GCI 2023-06-19 (chiusura 2.25 sotto 5 $); LPSN 2023-06-19 (chiusura 3.75 sotto 5 $); RYAM 2023-06-19 (chiusura 3.75 sotto 5 $); SENEA 2023-07-03 (volume medio a 20 giorni 44,155 sotto 100.000); EBS 2023-08-25 (chiusura 4.76 sotto 5 $); EGHT 2023-09-18 (chiusura 3.15 sotto 5 $); RMAX 2023-09-18 (volume medio a 20 giorni 77,236 sotto 100.000); VSTS 2023-12-18 (simbolo riusato o storia insufficiente: vuoto); CDMO 2023-12-18 (chiusura 5.00 sotto 5 $); CYH 2023-12-18 (chiusura 2.73 sotto 5 $); MPW 2024-03-18 (chiusura 4.38 sotto 5 $); APPS 2024-03-18 (chiusura 3.21 sotto 5 $); CRMT 2024-03-18 (volume medio a 20 giorni 84,385 sotto 100.000); SSP 2024-04-03 (chiusura 3.96 sotto 5 $); HTZ 2024-06-24 (chiusura 3.73 sotto 5 $); CRNC 2024-06-24 (chiusura 3.04 sotto 5 $); HOUS 2024-06-24 (chiusura 3.82 sotto 5 $); OSUR 2024-06-24 (chiusura 4.69 sotto 5 $); DDD 2024-09-23 (chiusura 1.88 sotto 5 $); HVT 2024-09-23 (simbolo riusato: nome Alpaca ['Haverty Furnit); AMTM 2024-12-23 (simbolo riusato o storia insufficiente: vuoto); HPP 2024-12-23 (chiusura 3.56 sotto 5 $); SVC 2024-12-23 (chiusura 2.78 sotto 5 $)
