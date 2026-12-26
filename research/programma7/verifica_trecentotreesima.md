# Verifica della prova 303 (VG), prima di ogni calcolo — 26 dicembre 2026

Regole: `TRECENTOTREESIMA.md`, commit 6623070. Nessun rendimento, spesa o giro calcolato né guardato: solo pesi e conteggi.

## Esito
Eseguibile con le scelte sotto. Parità rispettata (scarto 0), cancello 0 passato.

## Ambiguità e scelte proposte
1. **Banda sulle 50 o sulle 100.** Scelta: la regola di F5 rifatta **dentro le 50** (ranghi fra le 50, entra nel quinto, resta fino al 40%, memoria propria delle settimane prima su tutte le righe dal 2020, pesi 1/volatilità, somma 1). Una vendita che esce dalle prime 50 si chiude. L'altra lettura (ranghi e banda fra le 100, poi solo le prime 50) dà 754 monete-settimana diverse in 185 settimane, e 12 lunedì sotto 5.
2. **Classifica degli scambi.** `terza.universo_lunedi(pan, lunedì, 0, 50)`: mediana del volume in USDT dei 30 giorni fino alla domenica, fra le monete ammesse (stessa funzione e stessi filtri delle 100). Si legge il lunedì. Le 50 stanno sempre dentro le 100.
3. **Lato comprato.** Quello di F5 (fra le 100). Nessuna moneta risulta insieme comprata da F5 e venduta dalla regola sulle 50.
4. **Meno di 5 vendute.** Si conta il lato venduto della regola sulle 50; sotto 5 quel lunedì vale il lato venduto di F5. La memoria della regola sulle 50 continua per conto suo. Scatta 3 volte (22 e 29 gennaio, 5 febbraio 2024).
5. **Il Bitcoin in VG-B.** Ogni peso venduto × 0,5, poi −0,5 (scala con lato = 1) sul Bitcoin, nelle settimane in cui F5 ha vendite; i pesi si **sommano** (si compensano) con quello di F5. Quando F5 compra il Bitcoin (60 settimane su 208) il netto resta comunque venduto, quindi «il lato comprato non cambia» vale per tutte le altre monete ma non per il Bitcoin. Il netto è venduto in 208 settimane, fra il 44% e il 94% del conto.
6. **Funding, spese, minimo d'ordine del Bitcoin.** Come ogni moneta del motore: funding del pannello, limite 0,02% sulle candele a 1 ora o mercato 0,05% + scarto 0,01%. Il motore non simula il minimo d'ordine (nemmeno per F5): non si aggiunge; si riporta il conteggio sotto.
7. **Leva e stop.** Lordo 300% (150% per lato) prima della compensazione; con la compensazione VG-B scende a 238% nel caso minimo, 293% in media. Nessun aumento per ricompensare. Stop di conto invariato (35% dal massimo). Nessun tetto per moneta (F5 non ce l'ha).
8. **Perdita più grande di una sola moneta venduta.** Il minimo su settimane e monete con peso netto negativo di −|peso × 300%/2| × rendimento di prezzo della settimana più il funding, in percentuale del conto a inizio settimana, sulle settimane in mercato; nella settimana di uno stop il prezzo è quello dell'ora dello stop. Si scrive con moneta e data; per VG-B il Bitcoin è incluso, con accanto il massimo senza.
9. **Differenza in logaritmo.** D = somma sulle 208 settimane lunedì-lunedì di ln(1 + variante) − ln(1 + F5). Errore = deviazione standard di D su 1.000 ricampionamenti **a coppie, a blocchi fissi di 4 settimane circolari** (52 blocchi con inizio a caso), seme 303 (la revisione della 302 usò blocchi di lunghezza media 4: non lo seguo perché le regole dicono «blocchi di 4»). D > errore: supera; |D| ≤ errore: «pari»; D < −errore: «peggio». Si scrive anche quanto ne fa la settimana più grande (`METODO.md`, 26 dicembre).
10. **Esame.** (1) composto a 4 anni più alto di F5 **e** più alto in almeno 3 anni su 4; (2) Sharpe su 365 giorni ≥ quello di F5; (3) discesa oraria ≥ quella di F5 − 0,03; (4) tutti gli anni > 0; (5) D > errore; (6) `asticella.esame` con le 2 serie, `in_vigore.esito == PROMETTENTE`.
11. **Settimane del Bitcoin, lati, funding, giri, spese.** Come nella 302. Funding per lato incassato e pagato = somme di peso × funding dal conto a tavolino senza stop; giri e spese come nella 302.
12. **Cancello 0.** «Cambiare» = moneta-settimana venduta da una sola fra F5 e VG-A (tolte più aggiunte). VG-B non ha cancello, solo la parità.
13. **Riferimento F5.** Ricalcolata nello stesso programma importando dalla 302; deve coincidere con `risultati_trecentoduesima/giorni_F5.csv.gz` (scarto 1e-9, stessi dati e motore). Se non coincide mi fermo.

## Parità (scarto massimo sui pesi)
VG-A con 100 monete contro F5: 0. VG-B con quota zero contro F5: 0. Lato a 50: `vq.pesi_banda` contro `pesi_regola` della 296: 0; contro `f5.pesi_banda` del bot: 0. Universo delle 100 ricostruito uguale a quello di F5.

## Cancello 0 (VG-A): passato
3.496 monete-settimana vendute cambiate (soglia 60): 2.923 tolte, 573 aggiunte; 191 settimane (soglia 40); per anno 38, 52, 52, 49 (soglia 8).

## Cose da sapere prima del via (dai pesi)
* Vendute per lunedì, mediana: F5 26, VG-A 13. Totale 5.113 contro 2.763. Il 52% del peso venduto di F5 sta fuori dalle prime 50.
* **VG-A concentra il lato venduto**: la vendita più grande della settimana, mediana 17,7% del conto contro 9,5% di F5 (95° percentile 30,5% contro 20,1%). VG-B senza Bitcoin: 4,6% (10,1%).
* Minimi d'ordine su 1.000 USDT: posizioni sotto 5 USDT quasi nessuna (1 su 10.355 in VG-B). Variazioni di peso del Bitcoin sotto 100 USDT (minimo di Binance): 97 su 117 lunedì in cui il peso cambia in VG-B (gli altri 91 il peso non cambia; il riaggiustamento per il prezzo non è contato): nel conto vero molte non si eseguirebbero.

## Tempo previsto
15-20 minuti (programma, calcolo circa 6 minuti, rapporto).

Script dei conteggi (temporaneo): `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/v303/pesi303.py`.
