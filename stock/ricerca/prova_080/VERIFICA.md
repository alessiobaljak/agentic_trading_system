# Prova 80: verifica delle regole (16 dicembre 2026, PRIMA di ogni rendimento) — LA PROVA SI FERMA

Letti: `REGOLE.md` (commit 0ec221d dato dal brief; il log di git per questa cartella è bloccato dal controllo dell'area: non verificato da me),
`vault.py`, `contanti.py`, `prova_001/esame.py`, `prova_018/conto.py`, `prova_073` (come modello). Scritto `scarica.py` e fatta **una richiesta
per mercato** al rapporto CFTC «disaggregated futures only» (`72hh-3qpy`), solo righe fino al 31/12/2024. Nessun prezzo di fondo scaricato, nessun rendimento calcolato.

## Il fatto che ferma la prova
Le regole dicono (riga 9): «risposta 200; prima riga 13/6/2006; oro codice 088691 con `prod_merc_positions_long/short` e `m_money_positions_long_all` presenti»
e (riga 10): euro 099741 e yen 097741 nello **stesso** rapporto. Verificato solo per l'oro. Controllo fatto ora:

| Mercato | Codice | Righe nel rapporto `72hh-3qpy` | Nome nello scarico |
|---|---|---|---|
| oro | 088691 | 969 (13/6/2006-31/12/2024) | GOLD - COMMODITY EXCHANGE INC. (torna) |
| argento | 084691 | 969 | SILVER - COMMODITY EXCHANGE INC. (torna) |
| petrolio | 067651 | 969 | CRUDE OIL, LIGHT SWEET - NYMEX e dal cambio di nome WTI-PHYSICAL - NYMEX (stesso contratto e stesso codice: accettato come lettura mia, vedi 1) |
| rame | 085692 | 969 | COPPER-GRADE #1 / COPPER- #1 - COMEX (torna) |
| **euro** | 099741 | **0** | nessun nome: il rapporto disaggregato non contiene l'euro (ricerca anche per nome «EURO FX»/«JAPANESE YEN»: 0 righe) |
| **yen** | 097741 | **0** | idem |

Euro e yen sono futures finanziari: stanno nel rapporto «Traders in Financial Futures» (`gpe5-46if`, già usato dalla prova 49), dove **non ci sono né i commerciali
né i fondi gestiti**: ci sono intermediari (`dealer`), gestori di patrimoni (`asset_mgr`), fondi con leva (`lev_money`), altri. I campi `prod_merc_*` e `m_money_*`
non esistono per questi due mercati. Le regole dicono: «i codici si controllano nello scarico con il nome del mercato; un nome che non torna ferma la prova
(non si sostituisce)». Si ferma. Nessuna variante è stata eseguita, nessun rendimento calcolato, nessuna riga scritta in `varianti.csv`.

## Perché non scelgo io
Per euro e yen servirebbe decidere io una corrispondenza (intermediari come commerciali? fondi con leva come fondi gestiti?) con un rapporto diverso e una definizione
diversa di chi è «commerciale»: cambierebbe il significato della prova (le fonti citate, Kang e altri, parlano di commerciali e speculatori delle materie prime).
Decide la sessione principale (le regole sono congelate).

## Opzioni per chi decide (nessuna eseguita)
A. Riscrivere le regole con 4 mercati (oro, argento, petrolio, rame; quota 1/4 invece di 1/6; paniere dei 4 fondi) e committarle: N e confronti cambiano.
B. Tenere i 6 mercati ma per euro e yen usare il rapporto finanziario (`gpe5-46if`) con una corrispondenza scritta prima (per esempio intermediari come lato dei «commerciali» e fondi con leva come «fondi gestiti», segno da stabilire).
C. Ritirare la prova e mettere il caso nel registro.

## Altre letture mie, pronte per quando le regole saranno chiuse (dichiarate, nessuna ha toccato un rendimento)
1. Nome del petrolio: accetto «CRUDE OIL, LIGHT SWEET - NEW YORK MERCANTILE EXCHANGE» e «WTI-PHYSICAL - NEW YORK MERCANTILE EXCHANGE» (stesso codice 067651, nome cambiato nel tempo).
2. Pubblicazione = venerdì della settimana di calendario del rapporto (festa federale: lunedì dopo, come la 49); ordine all'apertura del primo giorno di borsa **strettamente dopo** la pubblicazione.
3. Indice = frazione dei valori della finestra (ultimi 156 rapporti noti, compreso l'ultimo) minori o uguali al valore, per 100; finestra minima 104 anche per le finestre da 208 e 260.
4. Settimane senza pubblicazione (rapporti datati 1-16/10/2013 e 22/12/2018-25/1/2019): si tiene l'ultimo valore noto e la settimana si conta nella finestra.
5. Isteresi: dentro una posizione si resta finché l'indice non rientra fra 40 e 60; se salta direttamente all'estremo opposto, si gira (nella variante «solo lunghi» si esce).
6. Rame: da quando il fondo ha 104 settimane di vita (la riga delle regole si può leggere anche come 104 settimane di dati CFTC: non cambia il giudizio, che parte dal 2016).
7. Il «controllo a caso» del brief = il placebo (variante 6); nessun seme.
8. Registro in `risultati/varianti.csv` (come dice il brief; le regole dicono `varianti.csv`).
9. N «tutte le varianti registrate fino alla 79» = somma delle righe dei `varianti.csv` delle prove 1-79 (da contare con uno script, accanto, non giudicata).

## Ripresa dopo la correzione (lettura A, commit ecc07de), prima di ogni rendimento
Euro e yen tolti da `scarica.py`. Dati scaricati e controllati (`risultati/controllo_dati.md`): 4 mercati x 969 rapporti (13/6/2006-31/12/2024), nomi che tornano (petrolio con due nomi, stesso codice: ok dalla sessione principale),
nessun duplicato, nessun interesse aperto a zero, 13 rapporti non di martedi' per mercato (settimane di festa), 8 rapporti per mercato nei due periodi senza pubblicazione regolare. Fondi: GLD 5.032 righe dal 3/1/2005, SLV 4.700, USO 4.713, CPER 3.301 dal 15/11/2011, tutti fino al 30/12/2024
(Yahoo con period2 = 31/12/2024 00:00 UTC non da' il 31/12). Calendario della prova = giorni di GLD fino al 30/12/2024. Anomalia dei dati: CPER ha due coppie di salti opposti (4-5/12/2014 -33%/+50%; 2-3/2/2015 -29%/+46%), prima del 2016 (giudizio), non corretti.
Letture mie aggiuntive: 10. Quota 1/4 per mercato con posizione, il resto in contanti a DTB3 (media fra posizione di inizio e di fine giornata); corto = meno il rendimento del fondo; prestito 2% sul valore corto per giorni di calendario/365.
11. Paniere = media dei fondi disponibili a pesi uguali, ribilanciato ogni giorno, senza costi (dal 2016 sono tutti e 4). 12. Variante 3: «corto se indice di F >= 90, lungo se <= 10», uscita 40-60.
13. Operazione = tratto di quota costante non nulla; lordo per posizione = contributo / quota (dall'apertura d'ingresso alla notte del giorno d'uscita); costo = scambi, SEC e prestito attribuiti al tratto. 14. Tutti i fondi (non solo il rame) entrano 104 settimane dopo il loro primo giorno di Yahoo: non cambia nulla dal 2016.
15. «Tutte le varianti registrate fino alla 79» = righe dei `varianti.csv` delle prove 1-79 + 6, solo accanto.
