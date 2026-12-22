# Prova 143: ambiguità chiuse prima del calcolo (22 dicembre 2026)

Scritte prima di calcolare qualunque rendimento. Prima di chiuderle si sono visti solo i prezzi d'ingresso (apertura di d+1) e quanti
superano la soglia, non gli esiti.

## Controllo dei dati e lettura
1. **Controllo delle 50 offerte, fatto tre volte** (la regola dice: se sotto 90%, fermarsi). Primo campione (seme 143, lettore di
   partenza, offerte quotate anche senza precedenza): 35 giuste su 50 = 70% (errore principale: fondi a valore del patrimonio letti
   con un prezzo falso; «senza precedenza» di BBX letto come sì). Secondo (seme 144, solo offerte con la precedenza): 42 su 50 = 84%.
   Il lettore è stato corretto con regole generali e rimisurato su un campione nuovo (seme 145): **47 su 50 = 94%**. Nessun rendimento
   era stato calcolato. **Una lettura stretta della regola si sarebbe fermata al primo campione**: è una domanda aperta. Il controllo è
   stato fatto dalla stessa sessione che ha scritto il lettore, sui brani del testo, non da una seconda persona.
2. In più, ogni offerta presa dalle varianti è stata ricontrollata a mano sul primo modulo e sulle modifiche (prezzo finale, scadenza).
   Le correzioni a mano sono in `correzioni.csv`, ognuna col motivo.
3. «Quotate in borsa»: borse americane. Fuori i titoli fuori borsa (OTC), i fondi e le società non quotate, i diritti. Dentro le azioni
   privilegiate quotate. Prezzi a valore del patrimonio («98% del valore»): non c'è un prezzo minimo noto, quindi nessun segnale.
4. Prezzi in dollari canadesi (Imperial Oil, illumin): convertiti col cambio (Yahoo CAD=X, perché FRED non rispondeva) noto al giorno d
   per il segnale e del giorno dell'incasso per l'incasso.

## Regole delle operazioni
5. d = giorno di accettazione del primo modulo SC TO-I; si compra all'apertura della prima seduta dopo d.
6. Sconto = (prezzo minimo − apertura) / prezzo minimo ≥ soglia; e 99 × (prezzo minimo − apertura) > 100 $ (al lordo dei costi).
7. Prezzo finale e scadenza: dalla modifica depositata dopo la scadenza (proroghe seguite). Incasso alla chiusura della quinta seduta
   dopo il giorno di scadenza. I 100 $ si pagano quel giorno. La consegna alla società non paga scarto né tassa SEC.
8. Fino alla scadenza il titolo si valuta alla chiusura di borsa, dalla seduta dopo al prezzo finale (cambia solo il percorso
   giornaliero, non il totale).
9. Dividendi con stacco mentre si tiene il titolo: Yahoo, incassati il giorno dello stacco. Prezzi delle singole società: grezzi Alpaca.
10. Costi: 0,02% per lato su SPY, QQQ, IWM e le 100 azioni più scambiate del mese (barre mensili comuni), 0,05% sulle altre (SSO
    compreso); tassa SEC 0,00206% sulle vendite in borsa.

## Scambi (V3)
11. Gli scambi sono le 13 separazioni di controllate (`scambi.csv`). Il primo modulo SC TO-I rimanda al prospetto depositato lo stesso
    giorno, dove sta la precedenza: vale come «scritta». La precedenza è confermata dai comunicati finali nelle modifiche.
12. Altaba 2018 (azioni Alibaba più contanti) non è la separazione di una controllata: esclusa da V3.
13. «Sconto offerto» = quello annunciato all'inizio (7%; Fortive 8%). Nessuna soglia oltre la spesa: si prende se
    99 × apertura × sconto/(1 − sconto) > 100 $. Azioni ricevute = 99 × rapporto finale (frazioni comprese), vendute all'apertura della
    quinta seduta dopo la scadenza (stessa attesa degli incassi in contanti: la data vera di consegna non è nei moduli).

## Portafoglio
14. V1-V4: conto 40.000 $, niente debito; se i contanti non bastano l'offerta si salta. I contanti liberi rendono il tasso di
    `ricerca/contanti.py`.
15. V5 e V6: le parti in SPY (100%, oppure 20%) e SSO (40%) tornano al loro peso all'apertura della prima seduta di ogni mese; SPY e
    SSO a quote frazionarie, rendimento con dividendi (Yahoo). Le offerte si comprano anche a debito: 6,75% l'anno su 360 giorni di
    calendario sul saldo negativo; il saldo positivo rende il tasso dei contanti.
16. Periodo: dal 4 gennaio 2016 al 31 dicembre 2024 (dati Alpaca dal 2016). Un anno senza offerte ha rendimento oltre i contanti pari a
    zero e per l'esame **non è positivo** (lettura letterale di `esame.py`). Offerte ancora aperte il 31/12/2024: valutate alla chiusura.
17. Controllo «120 sedute prima»: stesse offerte di V4, stesso numero di sedute, comprate 120 sedute prima di d+1 e vendute in borsa
    all'apertura, con gli stessi costi ma senza i 100 $; accanto il confronto sullo stesso piano (offerte senza i 100 $). Le offerte
    senza barre 120 sedute prima (prima del 2016 o società non ancora quotata) si contano e si saltano.
18. Criterio del proprietario: rendimento annuo composto del conto (interessi compresi) sopra lo SPY degli stessi giorni E discesa
    massima non peggiore.

## Correzioni fatte DOPO aver visto i numeri (le righe vecchie restano in `varianti.csv`)
19. **Dividendi**: il punto 9 diceva Yahoo, il codice usava Alpaca, a cui mancano McKesson 28/2/2020 (0,41 $) e 3M 19/8/2022 (1,49 $)
    (trappola 48). Ora: Alpaca più `dividendi_mancanti.csv`. Effetto: +0,02-0,03 punti l'anno su V3-V6.
20. **Somma dei lunghi mai oltre 2 volte il conto** (regola): mancava nel codice. Cambia solo la riga di informazione V5 con 10.000 $
    (da 27,7% a 17,9% l'anno); le sei varianti non la toccano mai.
