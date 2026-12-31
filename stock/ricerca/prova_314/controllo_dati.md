# Prova 314: controllo dei dati (nessun rendimento di strategia)

* giorni di borsa 2264, mezze giornate 18, giorni senza barre 0, sedute intere valide 2245
* sedute intere non valide ['2016-01-04']
* senza il minuto 15:29: 57; entrata dopo le 15:31: 31; uscita senza il minuto 15:59: 0
* minuti per seduta intera, mediana per anno: {2016: 385, 2017: 367, 2018: 379, 2019: 377, 2020: 389, 2021: 388, 2022: 390, 2023: 384, 2024: 370}
* cambi del rapporto rettificato/grezzo (raggruppamenti): [('2016-07-25', 5.0), ('2017-07-17', 4.0), ('2021-05-26', 4.0), ('2023-06-23', 5.0), ('2024-11-07', 4.0)]
* differenza grezzo/rettificato sul movimento 15:31-15:59: massimo 0.00012
* prezzo grezzo di entrata: minimo 5.25, massimo 62.44
* movimenti x oltre il 20% in valore assoluto: [('2016-06-24', 0.256), ('2020-03-09', 0.239), ('2020-03-12', 0.215), ('2020-03-16', 0.351), ('2020-03-18', 0.293), ('2020-06-11', 0.34), ('2021-05-12', 0.2), ('2021-07-19', 0.208), ('2024-08-02', 0.221), ('2024-08-05', 0.334), ('2024-08-06', -0.269)]
* soglia 4%: 531 giorni (254 in salita, 277 in discesa), per anno {2016: 63, 2017: 25, 2018: 70, 2019: 56, 2020: 86, 2021: 76, 2022: 65, 2023: 43, 2024: 47}
* soglia 2%: 1140 giorni (440 in salita, 700 in discesa), per anno {2016: 126, 2017: 90, 2018: 137, 2019: 117, 2020: 145, 2021: 141, 2022: 135, 2023: 129, 2024: 120}
* file a mezz'ora dello scout: righe 58585, ultima data 2024-12-31 16:00:00-05:00
