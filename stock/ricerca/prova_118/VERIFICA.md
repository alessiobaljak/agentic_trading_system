# Prova 118: verifica delle regole (prima del calcolo, 21 dicembre 2026)
Il commit ff1fac3 è quello del brief: non verificato (git log bloccato dall'hook dell'area).
Ambiguità chiuse, nessuna fermata:
1. 88: la colonna `V3_sul_conto` è già sul conto (contanti dentro); oltre i contanti = colonna − contanti (coincide con ELENCO: 1,00, 4,4%, −2,6%).
2. 116: la serie ha il prestito del 3% per giorno di borsa (non 6,75%): si toglie quello e si ricalcola al 6,75% sui giorni di calendario.
3. Contanti con la leva: letto alla lettera (L × rendimento sul conto); la lettura «una volta sola» è accanto nel json (`lettura_cassa_una_volta`).
4. Esposizioni: 13 lunga 0, lorda 1; 96 e 116 da `posizioni.csv`; 20, 50, 56 = 1 nei giorni con rendimento diverso da zero; 88 = 1 nei giorni dentro.
5. Base 2: nessun giorno mancante; pesi 1/7 il primo giorno di borsa di ogni mese; periodo dal 28/11/2016.
6. Limite di 2: la leva si taglia a 2/lorda nei giorni in cui lo supera (solo base 2, 23-43 giorni).

## Correzione di contabilità del 21/12 decisa dalla sessione principale
Il punto 3 sopra (contanti con la leva alla lettera) è sostituito: i contanti si contano una volta sola. Gamba oltre i contanti (13; 88): conto = contanti + L × (serie oltre i contanti), senza debito (88: nessun debito al 6,75%, scelta mia); parti lunghe: L × rendimento − 6,75%/360 sulla parte lunga oltre il 100%; 96 e 116: contanti una volta sola sulla parte non investita. Prestito della 116: tolto il 3% e messo il 6,75% (confermato). Ordini piccoli: solo un limite. La prima lettura resta in `risultati/lettura_1/` e nelle prime 8 righe di `varianti.csv`; le righe `_corretta` e `senza13_*` sono in coda con nota di sostituzione.
