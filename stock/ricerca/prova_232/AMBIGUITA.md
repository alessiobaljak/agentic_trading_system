# Prova 232: ambiguita' chiuse prima di ogni rendimento

Scritte il 2026-12-30 14:38 UTC, prima di scaricare i prezzi e di ogni calcolo. Lettura piu' ovvia, nessuna cambia la domanda.

## Dati e universo
1. Simboli: tutti quelli di simboli_noti(). Per le societa' uscite e i simboli riusati ogni simbolo si chiede senza «asof» e con «asof» a fine di ogni anno 2016-2024; due serie con almeno 3 mesi identici (chiusura e volume) sono la stessa. Candidate alle barre giornaliere: le serie con almeno un mese sopra 1 miliardo di dollari scambiati (molto sotto la soglia delle prime 500).
2. «prezzo per volume»: chiusura grezza per volume del giorno; mediana dei 63 giorni di borsa fino all'ultimo del mese prima, tutti e 63 presenti. Prezzo grezzo almeno 5 $: ultima chiusura del mese prima.
3. «Solo societa' operative»: legame.impronte + legame.scegli sulle serie di questa prova (codice lega() di prova_214) e poi attacca(); senza numero SEC al primo giorno del mese la serie e' fuori. Fondi e titoli che non sono azioni (nomi, filtro vietati() di prova_214) solo sulle serie di oggi (senza «asof»). Le 500 si scelgono dopo il filtro.
4. Barre a volume zero buttate. correggi() con le aperture (notte zero). SPY totale da Yahoo.

## Segnale
5. «Ultime 20 volte»: gli ultimi 20 giorni di borsa con lo stesso giorno della settimana e data <= d-7 di calendario; servono 16 rendimenti presenti. V3: 52 e 42.
6. V2: «altri giorni nello stesso tratto» = i giorni di borsa di altro giorno della settimana con data dopo (prima delle 20 volte - 7 giorni) e <= d-7; servono almeno 64 presenti.
7. Parita': vince chi ha la mediana degli scambi piu' alta. Per scegliere serve il segnale e la chiusura di d-1.

## Conto
8. Il conto segue il guadagno composto; le quote si calcolano sempre su 10.000 $ (160 $ a titolo) e il risultato del giorno e' in frazione di 10.000 $. Quote = parte intera di 160 / chiusura grezza di d-1 (nella realta' l'ordine si manda poco prima: non verificato quanto cambia).
9. Prezzi delle azioni: aste di chiusura di Alpaca (README, 30 dicembre). Rendimento = rendimento delle barre «all» corretto col rapporto asta/barra dei due giorni. Asta mancante: barra (contate). Titolo senza barra in d: si esce alla prima barra dopo, se non c'e' rendimento zero (contati).
10. Ordine netto: quote nuove meno quote tenute (scorporate solo per i frazionamenti, fattore oltre 5%).
11. Lettura 1: rendimento annuo composto sopra quello dello SPY e discesa piu' grande non peggiore. Lettura 3: ogni giorno le 25+25 pescate a caso fra le azioni con segnale, seme 232, 100 giri, V1.
12. Anni in perdita composti: prod(1+conto) - prod(1+interessi) per anno, e accanto quello di esame() (prod(1+conto-interessi)-1).
13. Il controllo del commit delle regole con la storia di git non si fa (vietato dall'incarico).

## Dove sta ogni costo (tutti in conto.py)
- Commissione Alpaca 0: nessuna voce.
- 0,0043 $ per azione per lato: sulle quote nette scambiate.
- Tassa SEC 20,60 $ per milione: sul valore venduto netto (azioni e ritocchi SPY), su tutti gli anni.
- FINRA 0,000166 $ per azione venduta (il tetto di 8,30 $ per ordine non scatta mai).
- Scarto: 0 nelle aste sulle azioni (accanto 0,02% per lato, solo informazione); SPY 0,02% alla prima entrata e sui ritocchi (|risultato del conto - SPY| di ogni giorno).
- Prestito 3% l'anno sul valore scoperto, giorni di calendario su 360.
- Dividendi: dentro i rendimenti «all» (chi e' corto li paga, chi e' lungo li incassa).
- Debito 6,75% l'anno su 360, giorni di calendario, sulle azioni comprate (lunghi oltre il 100%: lo SPY e' gia' il 100%); il ricavato dei corti non lo riduce e non rende interessi.
- Margini: ogni chiusura, SPY 30%, azioni comprate 25%, corti >=5 $ max(5 $ a quota, 30%), sotto 5 $ max(2,50 $, 100%); sotto il minimo chiusura forzata. Conto mai sotto zero.
- Titoli difficili da prendere in prestito: non c'e' il dato storico, nessuno scartato (non verificato).

## Annotato il 2026-12-30 16:51 UTC (dopo il calcolo; le scelte erano gia' nel codice prima del primo rendimento)
14. Fra le serie giornaliere di simboli diversi, se almeno il 60% dei giorni della piu' corta e' identico (chiusura e volume) resta la piu' lunga (21 tolte).
15. Aste lontane oltre il 20% dalla barra grezza: si usa la barra (5 casi).
16. File di passaggio (barre mensili e giornaliere scaricate) cancellati a fine prova: scarica.py le rifa'.
