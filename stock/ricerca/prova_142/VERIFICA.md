# Prova 142: controllo dei dati e verifiche (22 dicembre 2026). Controllo dei dati: passato

Programmi: `scarica.py`, `controllo_dati.py`, `verifiche_prova142.py` (10 verifiche, tutte passate). Tabelle in `risultati/controllo_dati*.csv`.
Scaricato solo fino al 31/12/2024 (`dati/`, ignorata da git).

## Fondi
SPY, QQQ, TQQQ, SPXL, TECL, SQQQ, UVXY, TLT più XLK e PSQ (per V6). Yahoo dal 2009; TQQQ e SQQQ dall'11/2/2010, UVXY dal 4/10/2011. Nessun
fondo è nato dopo il 2016. Nessun giorno mancante e nessun valore vuoto in Yahoo; Alpaca 2016-2024 senza giorni mancanti.

## Frazionamenti e raggruppamenti (`controllo_dati_frazionamenti.csv`)
Controllati uno per uno (UVXY, SQQQ, PSQ, TQQQ, SPXL, TECL). Nel 2016-2024 Yahoo e Alpaca hanno le stesse date e gli stessi rapporti, e il
rendimento rettificato di quel giorno è un giorno normale (scarto massimo fra le fonti 0,45 punti, UVXY 26/5/2021). Quelli del 2010-2015
esistono solo in Yahoo e non fanno salti. Nessun salto falso.
UVXY è passato da leva 2 a 1,5 alla fine di febbraio 2018: annotato, non corretto.

## Giorni con scarto oltre 5 punti fra Yahoo e Alpaca (4)
| Fondo | Data | Yahoo | Alpaca | Lettura |
|---|---|---|---|---|
| SPXL | 12/3/2020 | -28,7% | -21,1% | chiusura di Alpaca non ufficiale (trappola 43); Yahoo coerente con 3 volte lo SPY |
| SPXL | 13/3/2020 | +27,0% | +14,7% | come sopra |
| UVXY | 16/3/2020 | +57,5% | +39,0% | chiusure diverse; i due giorni insieme danno lo stesso risultato (+52,4%) |
| UVXY | 17/3/2020 | -3,2% | +9,6% | come sopra |
[Probabile] Yahoo ha la chiusura ufficiale; per UVXY non ho una terza fonte.

## Scarti annui
Solo SPY 2016 (0,58 punti) e XLK 2016 (0,59) superano 0,5 punti: dividendo di marzo 2016 che manca ad Alpaca (trappola 48). La fonte
principale è Yahoo.

## Segnali e aperture su Alpaca (solo controllo, dal 2017)
Il fondo scelto è diverso in 4 giorni su 2.012 (base e senza UVXY), 6 senza leva. Nei 196 cambi di fondo di V1 (2016-2024) l'apertura di
Yahoo differisce da quella di Alpaca di oltre l'1% una sola volta (TECL 16/3/2020, 2,8%).

## Prezzo delle 15:45 (V2)
Barre da 15 minuti di Alpaca (stesso prezzo della barra al minuto delle 15:44: controllato su 4 casi). Nessun giorno mancante; 18 giorni a
metà orario, presi alle 12:45.

## Verifiche sui conti
RSI riscritto a parte; segnali uguali con i dati tagliati (nessuno sguardo avanti); il segnale delle 15:45 non dipende dalla chiusura; V1,
V2, V4, V6 rifatte con un conto a parte (scarto giornaliero sotto 0,01 punti); V3 e V5 rifatte a parte senza costi (identiche); i costi
tolgono rendimento; il rimescolamento tiene le quote; nessun dato dal 2025; il periodo chiuso non è aperto; il registro ha tutte le varianti.
Durante le verifiche la prima prova su V3 (approssimata) non passava per un errore della verifica stessa (pesi presi dopo il primo giorno
del mese); riscritta esatta. Il programma dei risultati non è stato toccato.
