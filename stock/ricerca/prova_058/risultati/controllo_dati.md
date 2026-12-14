# Prova 58: controllo dei dati (14 dicembre 2026, prima di ogni rendimento di strategia)

## UVXY
Righe 3332, dal 2011-10-04 al 2024-12-31; `Close` vuoti 0, `Close` non positivi 0, aperture vuote 0 (non usate); `Adj Close` diverso da `Close` in 0 giorni; giorni non nel calendario dello SPY 0, giorni dello SPY (dal 2011-10-04) senza UVXY 0.
`Close` minimo 92.9, massimo 5.145e+11 (livelli enormi per UVXY: Yahoo ricalcola tutta la storia indietro con ogni raggruppamento; contano solo i rapporti fra giorni).
Giorni con |variazione| oltre il 60% (soglia scritta nelle regole):
* 2018-02-05: +66.2%  (Close 172000 -> 285875)
Giorni con |variazione| fra 40% e 60% (controllo in più):
* 2016-06-24: +43.8%
* 2018-02-08: +49.7%
* 2020-03-16: +57.5%
* 2020-06-11: +50.2%
* 2024-08-05: +58.3%
Variazioni dei giorni attorno al 5 febbraio 2018 e al 9-16 marzo 2020 (Close):
* 2018-02-01 135000 (-6.5%); 2018-02-02 172000 (+27.4%); 2018-02-05 285875 (+66.2%); 2018-02-06 190250 (-33.4%); 2018-02-07 233125 (+22.5%); 2018-02-08 348875 (+49.7%); 2018-02-09 291750 (-16.4%)
* 2020-03-09 114425 (+36.8%); 2020-03-10 101125 (-11.6%); 2020-03-11 120550 (+19.2%); 2020-03-12 162550 (+34.8%); 2020-03-13 143100 (-12.0%); 2020-03-16 225350 (+57.5%)
Salti oltre il 60% fuori dagli eventi attesi (5-6 febbraio 2018): 0.

## SVXY
Righe 3332, dal 2011-10-04 al 2024-12-31; `Close` vuoti 0, `Close` non positivi 0, aperture vuote 0 (non usate); `Adj Close` diverso da `Close` in 0 giorni; giorni non nel calendario dello SPY 0, giorni dello SPY (dal 2011-10-04) senza SVXY 0.
`Close` minimo 9.812, massimo 276.4 (livelli enormi per UVXY: Yahoo ricalcola tutta la storia indietro con ogni raggruppamento; contano solo i rapporti fra giorni).
Giorni con |variazione| oltre il 60% (soglia scritta nelle regole):
* 2018-02-06: -83.0%  (Close 143.64 -> 24.48)
Giorni con |variazione| fra 40% e 60% (controllo in più):
Variazioni dei giorni attorno al 5 febbraio 2018 e al 9-16 marzo 2020 (Close):
* 2018-02-01 243.34 (+3.0%); 2018-02-02 211.2 (-13.2%); 2018-02-05 143.64 (-32.0%); 2018-02-06 24.48 (-83.0%); 2018-02-07 24.66 (+0.7%); 2018-02-08 19.16 (-22.3%); 2018-02-09 21.72 (+13.4%)
* 2020-03-09 19.21 (-12.4%); 2020-03-10 20.155 (+4.9%); 2020-03-11 18.89 (-6.3%); 2020-03-12 16.65 (-11.9%); 2020-03-13 17.54 (+5.3%); 2020-03-16 14.115 (-19.5%)
Salti oltre il 60% fuori dagli eventi attesi (5-6 febbraio 2018): 0.

## VIX e VIX3M
VIX: righe 6289, `Close` vuoti 0, aperture vuote nel 2016-2024 0 (non usate), `Close` su giorni dello SPY dal 2011-10-04 vuoti 0; VIX3M: righe 4647, `Close` vuoti 0, aperture vuote nel 2016-2024 0 (non usate), `Close` su giorni dello SPY dal 2011-10-04 vuoti 0

Ultima data in tutti i file: 2024-12-31 (nessun dato dal 2025).

Esito del controllo: PASSATO (nessun salto da raggruppamento non aggiustato)
