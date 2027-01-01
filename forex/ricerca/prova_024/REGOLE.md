# Prova 024: ogni valuta scende nelle ore di lavoro di casa sua (ogni giorno)

Scritta il 1° gennaio 2027 (giro delle 13:35 UTC), prima di ogni calcolo. Nessun rendimento guardato. Dove qui non si dice altro valgono le «Scelte fisse» di `forex/README.md`.
Parente (nome soltanto): forex 3, il dollaro attorno ai cambi di riferimento europei. Domanda diversa: le ore di lavoro dei due paesi della coppia, qualunque sia la valuta, senza riguardo ai cambi di riferimento.

## Perché dovrebbe funzionare
- Imprese e risparmiatori comprano valuta estera soprattutto durante le loro ore di ufficio: in quelle ore la valuta di casa è venduta e si indebolisce, poi recupera. Chi paga: chi cambia quando gli fa comodo, per necessità.
- Fonti: Angelo Ranaldo, «Segmentation and time-of-day patterns in foreign exchange markets», Journal of Banking & Finance 33(12), 2009, pagine 2199-2206; Francis Breedon e Angelo Ranaldo, «Intraday patterns in FX returns and order flow», Journal of Money, Credit and Banking 45(5), 2013, pagine 953-965. Lette solo le sintesi: **la misura del guadagno negli studi non è verificata**.
- Probabilità stimata di passare l'esame: 0,07. La spesa di ogni giorno è l'ostacolo.

## Dati
Prezzi a un minuto di HistData 2016-2024 (`dati.minuti`), tassi non necessari per A (nessuna notte). Niente altro.

## Gruppo (deciso prima)
Le 17 coppie con una valuta europea fra euro, sterlina, franco, corone svedese e norvegese, e l'altra fuori dall'Europa, senza emergenti e cambi legati:
EURAUD EURCAD EURJPY EURNZD EURUSD GBPAUD GBPCAD GBPJPY GBPNZD GBPUSD CADCHF AUDCHF CHFJPY NZDCHF USDCHF USDSEK USDNOK.
A parte, solo riportate: le coppie fra una valuta europea qualunque (anche DKK, PLN, HUF, CZK, TRY) o il rand e una valuta di Asia, Oceania o America, che non sono nel gruppo; ogni coppia da sola. Per passare da sola conta tutte le coppie provate.

## Orari
- **Tratto europeo**: dalle **7:10 alle 11:50 di Londra** (ora legale britannica). L'America non è ancora al lavoro. Si vende la valuta europea (si vende la coppia se l'europea è davanti, si compra se è dietro).
- **Tratto dell'altra valuta**, se America (dollaro, dollaro canadese): dalle **11:10 alle 16:40 di New York**, Europa chiusa: si compra la valuta europea.
- **Tratto dell'altra valuta**, se Asia o Oceania (yen, dollaro australiano, neozelandese, di Singapore): dalle **9:10 alle 15:00 di Tokyo**: si compra la valuta europea. Il tratto di Tokyo appartiene al giorno che finisce alle 17:00 di New York successive.
Gli orari stanno fuori dai minuti in cui la spesa va per 3. Nelle settimane in cui le ore legali non coincidono si tengono gli orari scritti.

## Versioni (tre; fissata la A)
- **A (fissata)**: solo il tratto europeo, un giro al giorno.
- **B**: tratto europeo e tratto dell'altra valuta, due giri al giorno.
- **C**: solo il tratto dell'altra valuta.

## Entrata, uscita, quote, spese
- A mercato al primo prezzo dell'ora scritta (entro 5 minuti, altrimenti quel giorno niente); uscita all'ora scritta o al primo prezzo dopo. Nessuna protezione né obiettivo.
- Esposizione 3 volte il conto, divisa in parti uguali fra le 17 coppie (ognuna 3/17 anche se qualcuna manca). Si scrive l'esposizione netta su ogni valuta: le coppie vanno quasi tutte contro le europee insieme, **non sono 17 scommesse diverse**.
- Si entra solo nei giorni di `calendario()`, senza filtri di feste. Spese: `spese.differenza` all'ora in cui si compra (per chi vende, all'uscita), `spese.scarto` per ogni ordine. Nessuna notte, salvo uscita rimandata oltre le 17:00 di New York.

## Il conto a mente
A: 260 giorni, spesa media di un giro circa 0,025% (da `candele_spese.csv`: 0,017% euro-dollaro, 0,026% sterlina-yen), esposizione 3: spese circa 3 × 260 × 0,025% = **19,5% l'anno**. Serve più di 0,025% a mattina. Con 0,03% lordo resta circa 4%, con 0,04% circa 12%, con 0,02% si perde 4%. La versione B paga il doppio.
Come può chiudere ogni anno in guadagno: 260 giorni l'anno e un flusso che non dipende dalla direzione del mercato; il rischio è che la spesa lo mangi o che il dollaro in un anno di tendenza domini il tratto.

## Esame (2016-2024)
Guadagno netto dopo tutte le spese; **nessun anno in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80 sulla serie della strategia, contando le 3 versioni; `esame.esame`. Si riporta: mesi in guadagno su 100, guadagno medio di un giro prima e dopo le spese, differenza doppia, 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024, perdita peggiore dentro il giorno.

## Nel 2025-2026 (solo se passa)
Stesso codice e stesso gruppo; guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Guadagno lordo sotto la spesa; guadagno solo nelle coppie con il dollaro (è allora il movimento del dollaro, non le ore di casa); un anno in perdita; risultato che dipende dai mesi con i buchi del 2023.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* Dove le regole qui sopra non dicono altro valgono le «Scelte fisse» di `forex/README.md`. Accanto all'esame, `mesi_in_guadagno`. I rendimenti delle coppie da sole si scrivono **all'anno**, non sui nove anni.
* **Coppia da sola**: versione A, posizione 1 volta il conto, `sharpe_versioni` = gli Sharpe di tutte le coppie calcolate nelle tre versioni; `per_coppia.csv`.
* Le altre coppie adatte alla regola (un'europea contro una non europea) si calcolano e si riportano a parte, versione A; le coppie fra due valute europee non hanno un tratto e si scrivono «non applicabile».
