F='/home/user/agentic_trading_system/stock/revisioni/2026-12-23-prove-020-050-056-096.md'
s=open(F,encoding='utf-8').read()
S=[("nella settimana del −8,5%.","nella settimana in cui lo SPY perde il 9,5%."),
("In quei primi quattro giorni lo SPY perde il 5,9%","In quei primi quattro giorni lo SPY perde il 4,8%"),
("In 15 casi arrivava 3-6 giorni dopo, in 7 dopo 11-32 giorni (2022-2023); 7 mancano. FRED oggi pubblica\n  verso le 9:03 di New York; l'ora di allora non è nota. Nell'archivio la frase «FRED lo pubblica dopo la chiusura del venerdì» vale quindi per dicembre 2026, non per la prova.",
 "In 15 casi arrivava 3-6 giorni dopo, in 7 dopo 11-32 giorni; per 7 non l'ho trovato in tempo (resta il peso di prima). La pagina\n  di FRED del 22/12/2026 segna le 9:03 di New York; l'ora di allora non è nota. La frase del README del demo «di solito dopo la chiusura del venerdì» vale quindi per dicembre 2026, non per il 2016-2024."),
("cambia poi in media del 25% (un caso su venti del 70% o più), quello di 4 giorni prima dell'8%.","cambia poi in media di circa il 25% (in un caso su venti raddoppia o si dimezza), quello di 4 giorni prima di circa l'8%."),
("16 su 44 (56), 2 su 9 (96)","15 su 43 (56), 2 su 9 (96)"),("| 73 finestre, 2 parametri | 148 uscite, 1 | 44 uscite, 4 |","| 73 finestre, 2 parametri | 148 uscite, 1 | 43 uscite, 4 |"),
("le uscite valgono circa 2 punti l'anno e 10 punti di discesa in meno","le uscite valgono 1-2 punti l'anno e 10 punti di discesa in meno"),
("La differenza è quasi tutta la decisione del 28 febbraio 2020.","La differenza è in gran parte la decisione presa fra fine febbraio e i primi di marzo 2020."),
("ma quello da aspettarsi è 0,65-0,70.","ma quello da aspettarsi è 0,65-0,70 (stima mia: la media dei giorni e le quote scaglionate)."),
("**Medio 3**: la serie dell'indice ha errori veri (1.026,38 il 9/1/2024, 778,95 il 5/7/2024) e segnaposto a 10,92 nelle versioni di allora: 14 giorni di fila a fine 2019 e metà luglio 2024. Il demo legge le versioni fresche, le più sporche.",
 "**Medio 3**: l'indice di oggi ha valori anomali (1.026,38 il 9/1/2024, era 121,54 il 12/1; 778,95 il 5/7/2024, era 342,13 il 12/7) e le versioni di allora hanno segnaposto (10,92 dal 27/12/2019 al 3/1/2020 e a metà luglio 2024; 16 versioni\nguardate ne hanno almeno uno negli ultimi 8 giorni). Il demo legge le versioni fresche, le più sporche: manca un controllo che fermi la 56 su valori così."),
("che possono far scattare o saltare un'uscita.","che possono far scattare o saltare un'uscita (luglio 2024: 3,61 nella prova, −2,58 con i dati di allora)."),
("(9, 11 o 11/6, 12, 16 e 18 marzo)","(marzo 2020: 9, 12, 16, 18 e l'11 marzo o l'11 giugno)")]
for a,b in S:
    assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b)
s=s.replace("(marzo 2020: 9, 12, 16, 18 e l'11 marzo o l'11 giugno), lo SPY","(9, 12, 16 e 18 marzo 2020, più l'11 marzo o l'11 giugno), lo SPY")
open(F,'w',encoding='utf-8').write(s); print(len(s.split('\n')))
