# Risultati prova 222: l'illusione del prezzo basso
### Riepilogo
NON PROMETTENTE. A, B e C perdono (Sharpe -0,35 / -0,39 / -0,12 contro 1,74 di F5). Il cancello 0 passa per tutte. Nessuna condizione 1, 2 e 4 passata. 5 varianti registrate (F5, A, B, C, verso opposto di A) più i controlli. Solo sviluppo (3 gennaio 2022 - 31 dicembre 2024), 156 settimane.
### La prova come è scritta e scala di tempo
`DUECENTOVENTIDUESIMA.md` (116bf4e): rango di ln(P), P = chiusura della domenica / moltiplicatore del nome; long il più alto, short il più basso; A 20/20, banda 20/40, pesi inverso di sigma 30, 200%; B dentro i terzi per volume; C ogni 4 settimane. Scala: settimanale, lunedì a lunedì, ordini a limite con candele a 1 ora.
### Implementazione
`research/programma7/duecentoventiduesima.py` (non committato; base commit ddba462). Motore come la 218. Seme 222 (+i nei controlli). Letture in `risultati_duecentoventiduesima/VERIFICA.md`.
### Varianti provate
5 più i controlli: F5, A, B, C, opposto di A (riferimento non giudicato). Registro: `research/trials/duecentoventiduesima.csv` (6 righe: 5 + controlli).
### Risultati (composto totale / annuo / discesa / Sharpe 52 / spese anno / funding anno / giro / costo per unità di giro / 2022, 2023, 2024)
- F5: +241,8% / +50,8% / -26,7% / 1,74 / 3,2% / -18,0% / 1,38 / 0,045% / +36,5, +33,5, +87,6
- A: -36,3% / -14,0% / -51,2% / -0,35 / 1,1% / -3,2% / 0,46 / 0,047% / -6,1, +4,2, -34,9
- B: -35,9% / -13,8% / -52,0% / -0,39 / 1,1% / -1,8% / 0,48 / 0,045% / +10,1, -2,4, -40,4
- C: -22,8% / -8,3% / -44,3% / -0,12 / 1,1% / -3,1% / 0,40 / 0,051% / +4,9, +3,7, -29,0
- opposto di A: +13,2% / +4,2% / -27,4% / 0,28 / 1,0% / +3,2% / 0,44 / 0,045% / -4,0, -10,1, +31,3
Senza la settimana migliore: F5 +203,6%, A -42,0%, B -41,2%, C -29,7%, opposto -7,8%.
Esame in vigore: F5 non promettente (t 2,53; probabilità 0,37); A t -0,65, B t -0,77, C t -0,21 (probabilità sotto 0,001).
Miscela 75/25 con F5: A Sharpe 1,35 discesa -27,0%; B 1,39 / -24,7%; C 1,42 / -27,1% (F5 sola 1,74): condizione 2 non passata.
Correlazione settimanale con F5: A 0,34, B 0,26, C 0,32 (condizione 3: passa solo B).
Controlli (200 giri): percentile A 46,5 (p95 0,60), B 46,5 (p95 0,59), C 45,5 (p95 0,97): nessuna sopra il 95° (condizione 4 no). Media dei controlli -0,30 per A e B: la sola struttura (pesi, costi, funding) rende negativo il caso.
Cancello 0 (passa per tutte, nessun motivo di stop): stesso lato di F5 A 30,8%, B 28,6%, C 29,6% (soglia 35%); correlazione con -S7 0,096; con ln(volume 30 giorni) 0,27 (sotto 0,6: non è solo la dimensione); con MAX -0,05; con il rendimento a 28 giorni 0,05; monete per lato A 23,9/23,2, B 28,2/26,0, C 22,6/22,4; giro medio dei pesi A 0,35, B 0,37, C 0,21 contro 1,33 di F5.
Verdetto sulle condizioni: (1) NO per A e B; (2) NO; (3) A no, B sì, C no; (4) NO; (5) SÌ. Promettente: NO.
### Variante migliore e sensibilità
Nessuna utilizzabile. C (-0,12) è meno cattiva per le spese minori, ma resta negativa e nel 2024 perde 29%. Il verso opposto di A dà +0,28 con t non giudicato e correlazione -0,34 con F5: non è una variante prevista, nessuna conclusione. Le tre varianti vicine sono tutte negative nel 2024.
### Anomalie e possibili errori di motore o dati
- Nessun salto di prezzo oltre 10 volte, nessun lunedì saltato (70-100 monete con P). F5 +241,8% (nella 218, con 155 settimane, +240,8%): coerente.
- Il controllo contro il caso ha media negativa (-0,30): normale per il motore (funding e spese), ma abbassa l'asticella del 95° percentile; nessuna variante la supera comunque.
### Varianti non previste che proporrei (non eseguite)
Nessuna.
### Domande aperte
Letture scelte (anche in VERIFICA.md): (a) per B i pesi inverso di sigma sono su tutto il lato, non per terzo; (b) per C i pesi restano uguali fra i ribilanciamenti (nessuna deriva); (c) «promettente» richiesto solo per A o B, C informativa; (d) soglia 0,6 anche per MAX, in valore assoluto; (e) 2021 non aggiunto. Nessuna cambia l'esito (tutte e tre le varianti hanno Sharpe negativo).
