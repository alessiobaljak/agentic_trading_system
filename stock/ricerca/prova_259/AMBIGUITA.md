# Prova 259: letture scelte prima di ogni rendimento

Scritte il 30 dicembre 2026 alle 22:30 UTC, prima di calcolare qualunque rendimento. Fino a qui sono stati guardati solo: regole, README, codice comune, elenchi di simboli, coperture e nomi.

## Dati e universo
1. Barre giornaliere: le matrici già in casa `dati/p249/m_cr` (grezze), `m_ca` (corrette, con `rettifiche.correggi()` già applicata), `m_vr` (volumi), costruite da barre Alpaca con quelle a volume zero buttate, dal 2016 al 31/12/2024. Simboli chiesti: tutti quelli di `simboli_noti()` tranne i fondi per nome, ridotti ai primi 1.800 per scambi di ogni mese. Calendario: le sedute di `dati/SPY.csv`.
2. «252 sedute di storia»: il tratto continuo della serie (senza buchi oltre 10 sedute; dopo un buco il titolo è considerato un altro) è cominciato almeno 251 sedute prima della fine del mese M-1.
3. Prezzo: chiusura grezza almeno 10 $ all'ultima seduta di M-1. Controvalore: mediana di chiusura grezza per volume nelle ultime 63 sedute (seduta senza barra = 0).
4. Società: `legame.attacca()`; chi non ha il legame resta fuori (quindi anche le estere che non depositano i moduli degli amministratori).
5. Fondi e quote: i nomi di Alpaca sono quelli di oggi (simboli riusati: ANSS oggi è un fondo, ieri era una società), quindi niente filtro sul nome: esclusi a mano USO, UNG, SCZ (fondi) e EPD, ET, MPLX, PAA, SXL (quote di società in accomandita). Un fondo senza legame resta comunque fuori.
6. Una classe per società: stesso numero SEC, resta quella col controvalore mediano più alto. Nome vecchio e nuovo: stesso prezzo grezzo (entro 0,1%) e controvalore (entro 1%) = una serie sola; chi ha il numero SEC uguale cade già con la regola della classe.
7. Il massimo è quello delle chiusure corrette delle ultime 252 sedute presenti (compresa quella del segnale). A pari rapporto prima il controvalore più alto, in tutti e due i gruppi.

## Finestra ed esecuzione
8. τ = ultima seduta del mese M, contata sul calendario dello SPY. La regola nuova (da τ-8 a τ-3) vale per i mesi con τ dal 28 maggio 2024 in poi, quindi da maggio 2024 compreso (8 mesi).
9. Serie: dal 1° febbraio 2017 al 31 dicembre 2024; si parte comprando lo SPY alla chiusura del 31 gennaio 2017, con la sua spesa.
10. Prezzi di entrata e uscita: asta di chiusura ufficiale (i file delle aste in casa; i giorni e titoli mancanti si scaricano in `dati/p259/`). Dove l'asta manca, o dista oltre il 5% dalla chiusura giornaliera, si usa la chiusura giornaliera con 0,02% per lato, e si conta. Lo SPY: chiusura di Yahoo (è il prezzo d'asta), con 0,0043 $ per azione. Nei giorni in mezzo le posizioni valgono alla chiusura giornaliera.
11. Quantità: si decidono con la chiusura grezza della seduta prima dell'entrata (nota quando si manda l'ordine). Corti: parti uguali del 100% (50% nella V2) del conto, a quote intere arrotondate per difetto; chi costa più della sua parte si salta e il peso si ridivide fra gli altri (ripetendo finché nessuno resta fuori); il resto dell'arrotondamento non si investe. Lunghi: parti uguali, a frazioni.
12. Un titolo scelto senza barra il giorno dell'entrata o quello prima non si apre; il peso va agli altri dello stesso gruppo. Chi esce dalla borsa dentro la finestra resta all'ultimo prezzo vero fino all'uscita.
13. V2: lo SPY non si tocca all'entrata; all'uscita si riporta al 100% del conto (si paga solo la differenza).

## Spese: dove sta ciascuna voce di `stock/README.md` (tutte in `motore.py`)
14. Commissione 0. Tassa SEC: 20,60 $ per milione su ogni vendita (lunghi in uscita, corti in entrata, SPY), valore di oggi su tutto il passato. Tassa FINRA: 0,000166 $ per azione venduta, al massimo 8,30 $ per ordine.
15. Scarto: zero nelle aste; 0,02% per lato dove si usa la chiusura giornaliera. In più 0,0043 $ per azione per lato nelle aste, SPY compreso.
16. Prestito dei corti: 3% l'anno sul valore dei corti, giorni di calendario su 360. Accanto, solo informazione, 0%. Le «difficili da prestare» non si scartano: sul passato non si sa quali erano (i segni di oggi guarderebbero avanti).
17. Dividendi: dentro le serie corrette (i lunghi li incassano, i corti li pagano); SPY a rendimento totale da Yahoo.
18. Debito: 6,75% su 360, giorni di calendario, su (lunghi + SPY - conto) quando positivo; il ricavato dei corti non lo riduce. Accanto, solo informazione, su (denaro in cassa sotto zero), cioè compensato. Sul ricavato dei corti e sulla cassa nessun interesse.
19. Margine, controllato a ogni chiusura: corti sotto 5 $ il più alto fra 2,50 $ a quota e 100%; da 5 $ il più alto fra 5 $ a quota e 30%; lunghi 25%; SPY 30%. Conto sotto il minimo: si chiude tutta la parte di titoli a quella chiusura.
20. Adesione a operazioni volontarie (100 $): mai dovuta, non si aderisce a niente. Fondi mai venduti allo scoperto (punto 5).

## Lettura
21. SPY di confronto: comprato alla chiusura del 31 gennaio 2017 e tenuto, rendimento totale, senza spese. «Rende di più»: rendimento composto più alto; discesa massima sulle chiusure.
22. Differenze per lo sconto: rendimento giornaliero della versione meno quello dello SPY. Interessi: `contanti.py`.
23. Rimescolato: per ogni mese M la prima seduta della finestra è a caso fra quelle che lasciano le sei sedute dentro M; 60 titoli diversi a caso dai 500 (30 e 30). Aste non disponibili in giorni a caso: chiusure giornaliere con le spese d'asta (scarto zero, lettura che rende più facile al caso passare, quindi più severa). Seme 259, 1.000 giri. La V1 vera si riporta anche con questi stessi prezzi.
24. Giorni efficaci: accanto, mai sopra i giorni veri.
25. Gamba da sola: media giornaliera (lorda, pesi uguali ogni giorno) di vicini meno lontani, dentro e fuori la finestra, con i gruppi del mese.
26. «Regole committate»: non verificato (l'incarico vieta di leggere la storia di git); il commit nel registro delle varianti è «non letto».

## Aggiunta (annotata il 30 dicembre 2026 alle 22:35 UTC, a rendimenti già calcolati)
27. Visto nei controlli dei dati, prima del calcolo, ma scritto qui solo dopo: tre serie hanno uno scorporo non corretto (IAC 1/7/2020, TNL 1/6/2018, UA 8/4/2016). Lette così come sono, senza correzioni e senza cambiare serie.
