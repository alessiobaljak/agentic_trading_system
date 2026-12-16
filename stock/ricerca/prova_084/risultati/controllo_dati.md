# Prova 84: controllo dei dati (nessun rendimento calcolato per decidere)

Minuti: file `p19_min_*.npz` (prove 8, 19, 68; SPY, QQQ, IWM, barre 0-389), letti senza modificarli. Nessun dato dopo il 31/12/2024.
Sedute complete dello SPY (calendario, almeno 380 barre): 2244; prima 2016-01-04, ultima 2024-12-31.
Giorni feriali senza barre (feste): 83.
Sedute dello SPY con meno di 380 barre, dentro le notti (la notte le attraversa): 20: 2016-11-25, 2017-07-03, 2017-11-24, 2018-07-03, 2018-11-23, 2019-07-03, 2019-11-29, 2019-12-24, 2020-03-09, 2020-03-12, 2020-03-16, 2020-03-18, 2020-11-27, 2020-12-24, 2022-11-25, 2023-07-03, 2023-11-24, 2024-07-03, 2024-11-29, 2024-12-24

- SPY: {"sedute_dello_spy": 2244, "sedute_con_meno_di_380_barre_del_fondo": 0, "barra_389_assente": 0, "barra_0_assente": 0, "barra_374_assente": 0, "barra_315_assente": 0, "notti_valide": 2224}
- QQQ: {"sedute_dello_spy": 2244, "sedute_con_meno_di_380_barre_del_fondo": 3, "barra_389_assente": 0, "barra_0_assente": 0, "barra_374_assente": 0, "barra_315_assente": 0, "notti_valide": 2218}
- IWM: {"sedute_dello_spy": 2244, "sedute_con_meno_di_380_barre_del_fondo": 2, "barra_389_assente": 0, "barra_0_assente": 0, "barra_374_assente": 0, "barra_315_assente": 0, "notti_valide": 2220}

Tipi di notte (notti valide dello SPY dal 1/2/2016): {'ordinaria': 1750, 'weekend': 392, 'vigilia': 82}; notti per anno: {"2016": 231, "2017": 249, "2018": 249, "2019": 249, "2020": 247, "2021": 252, "2022": 250, "2023": 248, "2024": 249}
