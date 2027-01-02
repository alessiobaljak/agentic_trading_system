# Prova 365: il calcolo lungo

Un programma solo (`tutto.py`): ricerca vera, esame sul 2016-2024 (programma separato, dopo l'elenco con l'impronta), secondo passaggio per lo sconto, 20 giri contro il caso, lettura.
Riprendibile a ogni generazione, giro e pezzo: dopo un riavvio della macchina si rilancia lo stesso comando.

Comando:

    setsid nohup nice -n 5 python3 /home/user/agentic_trading_system/stock/ricerca/prova_365/tutto.py > /home/user/agentic_trading_system/stock/ricerca/dati/p365/tmp/uscita.txt 2>&1 &

Errori: `stock/ricerca/dati/p365/tmp/errori.txt`. Finito quando l'ultima riga del diario è «CALCOLO FINITO»; poi i numeri sono in `risultati_numeri.json` e `varianti.csv`.

## Diario (ore UTC, 2 gennaio 2027; nessun rendimento)
- 08:49:31 inizio ricerca_0 (tentativo 1)
- 08:49:49 giro 0 fondi generazione 1/25: 3088 formule nuove in 13 s, totale 3088
- 08:50:02 giro 0 fondi generazione 2/25: 2951 formule nuove in 14 s, totale 6039
- 08:50:20 giro 0 fondi generazione 3/25: 3016 formule nuove in 18 s, totale 9055
- 08:50:35 giro 0 fondi generazione 4/25: 3021 formule nuove in 15 s, totale 12076
- 08:50:50 giro 0 fondi generazione 5/25: 3041 formule nuove in 15 s, totale 15117
- 08:51:05 giro 0 fondi generazione 6/25: 3058 formule nuove in 15 s, totale 18175
- 08:51:21 giro 0 fondi generazione 7/25: 3070 formule nuove in 16 s, totale 21245
- 08:51:37 giro 0 fondi generazione 8/25: 3067 formule nuove in 16 s, totale 24312
- 08:51:57 giro 0 fondi generazione 9/25: 3072 formule nuove in 20 s, totale 27384
- 08:52:16 giro 0 fondi generazione 10/25: 3077 formule nuove in 19 s, totale 30461
- 08:52:35 giro 0 fondi generazione 11/25: 3089 formule nuove in 20 s, totale 33550
- 08:53:00 giro 0 fondi generazione 12/25: 3085 formule nuove in 25 s, totale 36635
- 08:53:28 giro 0 fondi generazione 13/25: 3073 formule nuove in 28 s, totale 39708
- 08:53:54 giro 0 fondi generazione 14/25: 3088 formule nuove in 26 s, totale 42796
- 08:54:23 giro 0 fondi generazione 15/25: 3085 formule nuove in 29 s, totale 45881
- 08:54:49 giro 0 fondi generazione 16/25: 3088 formule nuove in 26 s, totale 48969
- 08:55:16 giro 0 fondi generazione 17/25: 3089 formule nuove in 27 s, totale 52058
- 08:55:39 giro 0 fondi generazione 18/25: 3096 formule nuove in 23 s, totale 55154
- 08:55:58 giro 0 fondi generazione 19/25: 3088 formule nuove in 20 s, totale 58242
- 08:56:21 giro 0 fondi generazione 20/25: 3093 formule nuove in 22 s, totale 61335
- 08:56:38 giro 0 fondi generazione 21/25: 3084 formule nuove in 17 s, totale 64419
- 08:56:54 giro 0 fondi generazione 22/25: 3098 formule nuove in 17 s, totale 67517
- 08:57:11 giro 0 fondi generazione 23/25: 3095 formule nuove in 17 s, totale 70612
- 08:57:29 giro 0 fondi generazione 24/25: 3091 formule nuove in 18 s, totale 73703
- 08:57:49 giro 0 fondi generazione 25/25: 3090 formule nuove in 20 s, totale 76793
- 08:57:52 giro 0 fondi: formule valutate 76947, rimaste 28
- 08:58:04 giro 0 az1 generazione 1/8: 1163 formule nuove in 11 s, totale 1163
- 08:58:09 giro 0 az1 generazione 2/8: 1077 formule nuove in 5 s, totale 2240
- 08:58:14 giro 0 az1 generazione 3/8: 1085 formule nuove in 5 s, totale 3325
- 08:58:19 giro 0 az1 generazione 4/8: 1092 formule nuove in 5 s, totale 4417
- 08:58:27 giro 0 az1 generazione 5/8: 1101 formule nuove in 8 s, totale 5518
- 08:58:38 giro 0 az1 generazione 6/8: 1100 formule nuove in 10 s, totale 6618
- 08:58:43 giro 0 az1 generazione 7/8: 1100 formule nuove in 6 s, totale 7718
- 08:58:49 giro 0 az1 generazione 8/8: 1107 formule nuove in 6 s, totale 8825
- 08:58:51 giro 0 az1: formule valutate 9017, rimaste 32
- 08:59:09 giro 0 az2 generazione 1/8: 1176 formule nuove in 18 s, totale 1176
- 08:59:29 giro 0 az2 generazione 2/8: 1081 formule nuove in 20 s, totale 2257
- 08:59:48 giro 0 az2 generazione 3/8: 1078 formule nuove in 19 s, totale 3335
- 09:00:08 giro 0 az2 generazione 4/8: 1089 formule nuove in 19 s, totale 4424
- 09:00:27 giro 0 az2 generazione 5/8: 1096 formule nuove in 20 s, totale 5520
- 09:00:48 giro 0 az2 generazione 6/8: 1101 formule nuove in 21 s, totale 6621
- 09:01:13 giro 0 az2 generazione 7/8: 1100 formule nuove in 25 s, totale 7721
- 09:01:39 giro 0 az2 generazione 8/8: 1096 formule nuove in 25 s, totale 8817
- 09:01:45 giro 0 az2: formule valutate 9003, rimaste 17
- 09:02:27 giro 0 az3 generazione 1/8: 1169 formule nuove in 43 s, totale 1169
- 09:03:10 giro 0 az3 generazione 2/8: 1074 formule nuove in 42 s, totale 2243
- 09:04:02 giro 0 az3 generazione 3/8: 1086 formule nuove in 52 s, totale 3329
- 09:04:47 giro 0 az3 generazione 4/8: 1082 formule nuove in 45 s, totale 4411
- 09:05:30 giro 0 az3 generazione 5/8: 1087 formule nuove in 43 s, totale 5498
- 09:06:07 giro 0 az3 generazione 6/8: 1096 formule nuove in 37 s, totale 6594
- 09:06:51 giro 0 az3 generazione 7/8: 1102 formule nuove in 44 s, totale 7696
- 09:07:28 giro 0 az3 generazione 8/8: 1101 formule nuove in 37 s, totale 8797
- 09:07:36 giro 0 az3: formule valutate 8977, rimaste 8
- 09:07:36 giro 0: elenco scritto, impronta b14d52f36260ccff
- 09:07:36 fine ricerca_0
- 09:07:36 inizio esame_0 (tentativo 1)
- 09:07:55 fine esame_0
- 09:07:55 inizio sconto (tentativo 1)
- 09:08:27 sconto: 3000/76947 formule
- 09:08:57 sconto: 6000/76947 formule
- 09:09:32 sconto: 9000/76947 formule
- 09:10:06 sconto: 12000/76947 formule
- 09:10:40 sconto: 15000/76947 formule
- 09:11:14 sconto: 18000/76947 formule
- 09:12:06 sconto: 21000/76947 formule
