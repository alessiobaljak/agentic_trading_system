# Prova 144: gli accordi di acquisto per contanti con i simboli di allora — risultati (sviluppo 2016-2024)

### Riepilogo
**Non passa.** La versione fissata (V1) rende 14,7% l'anno contro 14,4% dello SPY, ma con una discesa peggiore (−37,0% contro −33,7%), t robusto
2,30 (serve 3), 2018 e 2022 negativi, probabilità di battere lo SPY 0,46 (serve 0,80). Non passa né l'esame né il criterio del proprietario. Nessuna
delle 6 varianti passa. **Il periodo chiuso non è stato aperto.**
Gli accordi da soli (V2) rendono poco: 4,2% l'anno sul conto, discesa −20,9%, Sharpe oltre i contanti 0,27. Accanto all'SSO aggiungono circa 1,4
punti l'anno rispetto a tenere quei soldi fermi, senza migliorare il guadagno per rischio (0,70 contro 0,71).

### La prova come è scritta, e scala di tempo
Regole: `REGOLE.md`. Varianti citate: «V1 SSO 50% + accordi 50% (tetto 5% del conto per accordo), ribilancio mensile della parte SSO; V2 solo
accordi fino al 100% (tetto 10%); V3 SPY 100% + accordi fino al 100% a debito (6,75%); V4 SSO 40% + SPY 20% + accordi 40% (tetto 5%); V5 come V1,
ma i contanti liberi della parte accordi vanno in SPY; V6 controllo: come V1 senza il filtro del prezzo inchiodato». «Versione fissata ora per il
periodo chiuso: V1». A eventi: decisione alla chiusura di D+5, ordine all'apertura di D+6, tenuta massima 180 sedute; conto giornaliero.

### Implementazione
`prova.py` (conto ed esame), `eventi.py` (eventi e controlli della 70), `prezzi.py`, `copertura.py`, `controllo_dati.py`, `controllo_mano.py`,
`controllo_dopo.py`, `controllo_solo_documento.py`, `verifiche_prova144.py`. Niente salvato in git. Nessun seme (niente di casuale nel conto).

### Varianti provate
6 varianti più 2 controlli di informazione, una corsa sola, tutte in `varianti.csv`. Nessun parametro cambiato dopo aver visto i numeri. Dopo i
numeri sono stati aggiunti solo controlli che descrivono (quota delle società veicolo, errori di simbolo) e verifiche: nessun conto è cambiato.

### Risultati
SPY negli stessi giorni: 14,4% l'anno, discesa −33,7%, Sharpe oltre i contanti 0,73. Giorni: 2.264.

| Variante | Accordi | Annuo sul conto | Discesa | Sharpe oltre contanti | t robusto | Anni negativi | Probabilità di battere lo SPY | Costi e interessi l'anno |
|---|---|---|---|---|---|---|---|---|
| V1 (fissata) | 676 | 14,7% | −37,0% | 0,70 | 2,30 | 2018, 2022 | 0,46 | 0,38% |
| V2 solo accordi | 676 | 4,2% | −20,9% | 0,27 | 0,99 | 2022, 2023 | 0,04 | 0,66% |
| V3 SPY + accordi a debito | 676 | 11,7% | −44,3% | 0,52 | 1,75 | 2018, 2022 | 0,23 | 6,63% |
| V4 | 676 | 14,8% | −35,9% | 0,72 | 2,35 | 2018, 2022 | 0,48 | 0,31% |
| V5 liberi in SPY | 676 | 15,6% | −37,0% | 0,72 | 2,38 | 2018, 2022 | 0,49 | 0,39% |
| V6 senza filtro | 1.285 | 15,4% | −44,6% | 0,65 | 2,10 | 2018, 2022 | 0,40 | 0,36% |
| controllo: accordi in contanti | 0 | 13,6% | −32,7% | 0,71 | 2,32 | 2018, 2022 | 0,47 | 0,01% |
| controllo: solo simboli dei «fails» | 517 | 15,5% | −36,0% | 0,74 | 2,50 | 2018, 2022 | 0,51 | 0,36% |

Il t robusto qui è un poco sopra il t semplice (V1: 2,30 contro 2,11; trappola 5): con il tetto sarebbe più basso, l'esito non cambia.

Rendimento sul conto per anno (%):

| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| V1 | 15,2 | 24,2 | −5,5 | 33,7 | 19,4 | 31,4 | −22,3 | 19,9 | 30,1 |
| V2 | 5,0 | 6,5 | 2,0 | 6,5 | 6,9 | 6,1 | −5,7 | −3,9 | 16,3 |
| V5 | 17,0 | 24,2 | −5,5 | 33,7 | 20,4 | 31,2 | −22,3 | 19,9 | 36,4 |
| SPY | 12,0 | 21,7 | −4,6 | 31,2 | 18,3 | 28,7 | −18,2 | 26,2 | 24,9 |

V1 oltre i contanti, composto: 2016 14,9; 2017 23,0; 2018 −7,3; 2019 30,9; 2020 18,9; 2021 31,3; 2022 −23,9; 2023 14,0; 2024 23,8.

Altre misure della V1: beta 1,06; negli 82 giorni con SPY sotto −2% in media −3,30% contro −3,12%; correlazione con le promosse 13 −0,02, 20 0,48,
50 0,61, 56 0,78, 88 0,01, 96 0,61, **116 0,90**; accordi aperti in media 18 (massimo 40), quindi il peso vero di un accordo è intorno al 3%, non 5%;
parte accordi investita in media 43% (massimo previsto 50%); lunghi al massimo 1,06 volte il conto (V3: 2,12, rientrata all'apertura dopo).
Probabilità che il guadagno oltre i contanti non sia fortuna (senza confronto con lo SPY): V1 0,99.

**Il singolo accordo (V1)**: 676 accordi, resa netta media +0,48%, mediana +0,78%, 80% in guadagno, 60 sedute in media; 614 chiusi con l'incasso,
62 a tempo scaduto. Per anno di ingresso la media è positiva dal 2016 al 2021 (0,3%-1,7%), −2,3% nel 2022, +0,2% nel 2023.

**Non sono tutti accordi per contanti.** Circa il 16% sono società veicolo (stima grossolana: prezzo in D fra 9,5 e 11,5 $ o «acquisition» nel nome;
25%-33% nel 2021, 2022 e 2024): resa media −3,3% contro +1,2% degli altri. Il titolo non esce dalla borsa, diventa la società nuova, e la regola lo
tiene fino a 180 sedute (QBTS −94%, SNTI −84%). Questa divisione è stata guardata dopo i risultati: è un'informazione, non una variante.

### Variante migliore e vicine
Nessuna passa. La più alta è V5 (15,6%, t 2,38), poco sopra V1 e V4: la differenza viene dalla parte in SPY. V1, V4, V5 hanno t fra 2,30 e 2,38:
il risultato è quello della parte in fondi. Senza filtro (V6) la discesa peggiora a −44,6%: il filtro del prezzo inchiodato toglie rischio. V6 è
gonfiata dagli errori di simbolo (sotto).

### Anomalie e possibili errori
1. **Errore nell'elenco degli eventi**: il simbolo preso solo dal prefisso del documento a volte è di un'altra società (CWI, CPA, LPI). In V1 un
   accordo su 676; in V6 almeno cinque, con LPI +435%. Non corretto. Non cambia l'esito di V1 (il controllo con i soli «fails», senza questi casi,
   non passa: t 2,50, probabilità 0,51). Va corretto in `copertura.py` prima di riusare l'elenco (per esempio: il simbolo del documento vale solo se
   un nome lo conferma).
2. I moduli possono essere del compratore (per esempio Block 2021): limite già scritto nelle regole della 70.
3. I fondi a leva e le società veicolo cambiano il senso della prova: la gamba «accordi» non è un premio per contanti puro.
4. Gli eventi finiscono nel 2023: nel 2024 la parte accordi è quasi vuota (3 ingressi), quindi il 2024 non la giudica.

### Varianti non previste che proporrei (non eseguite)
* Solo società che escono davvero per contanti: serve il testo dell'offerta (prezzo e tipo di pagamento) da `www.sec.gov`, ora leggibile; toglierebbe
  società veicolo e accordi in azioni e permetterebbe di misurare lo scarto prima di comprare.
* Uscita quando il titolo cambia nome o diventa un'altra società.
* La lettura «oltre la capienza si saltano i più recenti» (vedi domande).

### Domande aperte
1. Il capitale diviso: le regole scrivono `min(tetto, quota / numero)` senza dire se, come nella 70, oltre `quota/tetto` accordi si saltano i più
   recenti. Ho diviso fra tutti. Con il salto V1-V6 sarebbero diverse; non l'ho calcolata. La sessione la vuole come variante nuova?
2. Le società veicolo devono entrare? Le regole (come la 70) le lasciano passare.
3. Il periodo 2025-2026 di SPY e SSO è già stato visto da altre prove (aperture del 17 dicembre): per questa famiglia non c'è un periodo pulito.

### Letture delle regole scelte
Elenco intero in `AMBIGUITA.md` (16 punti), tutti scritti prima dei rendimenti. I principali: nessun accordo saltato per capienza; V3 con tetto 10%;
ribilancio mensile dei fondi e degli accordi solo agli ingressi e alle uscite; SSO con costo 0,05%; SPY e SSO da Yahoo; contanti al tasso dei buoni
del Tesoro, debito 6,75% su 360 giorni.
