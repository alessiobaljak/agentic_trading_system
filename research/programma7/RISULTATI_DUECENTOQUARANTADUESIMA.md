# Risultati della prova 242: anticipare le grandi mosse delle monete

Solo periodo di sviluppo (fino al 31 dicembre 2024). Nessun dato dal 1° gennaio 2025 letto né stampato.

### Riepilogo

* **Esito secondo l'esame scritto prima: NON promettente.** Nessuna delle tre varianti (A, B, C) passa i tre criteri insieme.
* **Lo studio**: le grandi mosse (±15 punti in 7 giorni contro il Bitcoin) sono il 7,5% delle monete-settimana in salita e l'8,3% in discesa (2022-2024).
  I segnali che vengono prima sono **tutti di movimento e non di direzione**: moneta già agitata (volatilità a 7 giorni alta: 1,8 volte più frequente prima di una
  grande mossa), poco interesse aperto sul volume, perpetuo giovane, lontana dal minimo dei 30 giorni, mercato in salita. Nessun segnale distingue la salita dalla
  discesa (nessuno ha il rapporto sopra 1 per l'una e sotto 1 per l'altra, né a 7 giorni né a 1 giorno). L'unico forte è l'annuncio di quotazione a pronti nei 7 giorni
  prima (7,3 volte, ma solo 19 casi a settimana e 80 a giorno), e viene soprattutto prima di discese (10,9 volte contro 3,2 per le salite).
* **Il modello indovina**: le 5 monete scelte fanno la grande mossa prevista da 1,8 a 6 volte più spesso del caso (tabella sotto), quindi il criterio 1 (almeno il doppio)
  è soddisfatto da A (discesa 2,85 volte, le due insieme 2,34) e da B (3,4 e 6,0 volte); non da C (solo acquisto: 1,76).
* **Ma indovinare non basta a guadagnare**: A +30,7% in 2 anni ma con discesa -74,9% e 2023 a -46,5%; B +35,1% con discesa -95,6% e 2024 a -42,9%; C -48,2%.
  F5 sugli stessi lunedì: +150,6%, discesa -31,0%, Sharpe 1,75; G1: +99,1%, discesa -28,8%, Sharpe 1,40.
* **Contro il caso** (200 giri con le probabilità mescolate nello stesso lunedì): solo B è sopra il 95° percentile (Sharpe 0,93 contro 0,18), ma B ha t robusto 1,32
  e probabilità che non sia fortuna 0,18 (soglia 0,80); A (0,60 contro 0,97) e C (0,15 contro 1,19) restano dentro il caso.
* Regola delle compagne con F5 all'80/20: nessuna variante passa (A e C peggiorano lo Sharpe di F5 e restano sotto il riferimento con Bitcoin; B abbassa lo Sharpe e
  fa una discesa più profonda di F5).

### La prova come è scritta (citata, non riformulata) e scala di tempo

Regole: `research/programma7/DUECENTOQUARANTADUESIMA.md` (commit 6bf2c16). In breve, come scritto:
«un modello che ogni settimana (e ogni giorno) dà a ogni moneta la probabilità di una grande salita e di una grande discesa, e l'ordine si fa prima»;
`HistGradientBoostingClassifier` (profondità 3, 300 alberi, passo 0,05, `random_state=242`), tre classi, stimato di nuovo ogni primo lunedì del mese su tutte le
settimane prima (almeno 52 settimane di storia; prova vera dal gennaio 2023 al dicembre 2024); **A** a settimana (long le 5 con la probabilità di salita più alta, short le
5 con la probabilità di discesa più alta, una moneta in tutte e due le liste si salta, pesi uguali, ogni lato 100%, 7 giorni, ordini a limite e costi come F5);
**B** ogni giorno (soglie ±8 punti, 1 giorno, costi come G1); **C** a settimana solo acquisto (le 5 di A con la probabilità di salita più alta, 100%, il resto in contanti).
«Promettente» se per almeno una variante: (1) indovina almeno il doppio della frequenza di base; (2) l'esame in vigore è PROMETTENTE oppure vale la regola delle compagne
accanto a F5 all'80/20; (3) contro il caso, 200 giri (semi 242+i), sopra il 95° percentile.
Scala di tempo: decisione alle 00:00 UTC; A e C settimanali (lunedì-domenica), B giornaliera (serie portata a settimane sommando i giorni, come G1).
Studio: 3 gennaio 2022 - 23 dicembre 2024 (ultimo lunedì con la settimana finita entro il 31 dicembre 2024) per la settimana; tutti i giorni fino al 29 dicembre 2024 per il giorno.
Prova vera: 2 gennaio 2023 - 29 dicembre 2024, 104 settimane.

### Implementazione (file, commit)

* Codice: `research/programma7/duecentoquarantaduesima.py` (comandi `scarico`, `studio`, `algo`). Motore: `duecentotrentunesima.conto` (costi a limite come F5 e G1, funding vero),
  `terza.pannello_settimane`, `prima.per_settimana`; riferimenti come nella prova 224 (`risultati_ventiquattresima/settimane_F5.csv.gz`, la serie «57 G1», il riferimento F5 + 20% Bitcoin della 205).
* Il commit al momento del calcolo è 8309619 (il codice e le regole 6bf2c16; il file di codice **non è ancora committato**, come chiesto).
* Dati nuovi: i tre rapporti nuovi dei file `metrics` sono stati scaricati per 385 monete (le 200 per volume di ogni giorno dal 3 gennaio 2022, con i 35 giorni prima), 228.874 giorni, con checksum, fino al
  31 dicembre 2024, in `research/data/p7oi/<moneta>.m242.pkl` (fuori da git; le impronte in `impronte_m242.txt`; i file della 185 non sono stati toccati).
* Risultati: `research/programma7/risultati_duecentoquarantaduesima/` con `studio_segnali.csv` (tabella completa: segnale per segnale, 7 giorni e 1 giorno, salita, discesa, qualsiasi mossa),
  `studio_base.json` (frequenze di base e copertura dei segnali), `settimane_A/B/C.csv.gz`, `dettaglio_*.csv.gz`, `scelte_*.csv.gz` (le monete scelte ogni periodo), `esame.json`.

### Varianti provate (numero totale, elenco, percorso del registro)

Tre varianti, come scritto: A, B, C (una famiglia nuova: «anticipare le grandi mosse»). Nessuna interrotta da errori. Nel registro `research/trials/duecentoquarantaduesima.csv` ci sono 5 righe:
`scarico` e `studio` (non sono varianti), `A`, `B`, `C`. Una prova del codice con dati incompleti (solo due stime del modello, i risultati scartati e non registrati) è stata fatta prima dello scarico
completo, solo per trovare errori di programma; nessuna scelta della prova è stata cambiata dopo averla vista.

### Risultati

**Studio, i segnali che vengono prima delle grandi mosse** (a 7 giorni, qualsiasi mossa; rapporto = frequenza del segnale prima di una grande mossa diviso la frequenza prima di una settimana normale;
intervallo al 95% con ricampionamento delle settimane; «alto/basso» = quinto più alto/più basso fra le monete dello stesso giorno; elenco ordinato dal limite basso dell'intervallo, con almeno 100 casi):

| # | segnale | rapporto (intervallo) | casi | solo salita | solo discesa |
|---|---|---|---|---|---|
| 1 | volatilità a 7 giorni alta | 1,79 (1,65-1,96) | 1341 | 1,70 | 1,87 |
| 2 | volatilità a 30 giorni alta | 1,65 (1,51-1,81) | 1216 | 1,60 | 1,70 |
| 3 | interesse aperto sul volume basso | 1,63 (1,51-1,79) | 1222 | 1,58 | 1,68 |
| 4 | perpetuo giovane (pochi giorni dalla quotazione) | 1,59 (1,46-1,74) | 1193 | 1,41 | 1,76 |
| 5 | distanza dal minimo dei 30 giorni alta | 1,58 (1,44-1,74) | 1174 | 1,47 | 1,68 |
| 6 | rendimento del Bitcoin a 7 giorni alto | 1,50 (1,37-1,65) | 1174 | 1,48 | 1,51 |
| 7 | rapporto acquisti/vendite aggressive (7 giorni) basso | 1,47 (1,35-1,61) | 1032 | 1,39 | 1,54 |
| 8 | rango del volume alto | 1,46 (1,34-1,58) | 1158 | 1,39 | 1,52 |

A 1 giorno (soglie ±8 punti) l'ordine è simile e i rapporti più alti: volatilità a 7 giorni alta 2,14 (2,05-2,25), distanza dal minimo 1,97, Bitcoin a 7 giorni 1,88, volatilità a 30 giorni 1,87,
cambio dell'interesse aperto a 7 giorni alto 1,84, interesse aperto sul volume basso 1,81, perpetuo giovane 1,77, rango del volume alto 1,72.
Eventi (pochi casi): annuncio di quotazione a pronti nei 7 giorni prima 7,25 (3,89-14,48; 19 casi a settimana) e 7,51 (5,52-10,06; 80 casi a giorno), soprattutto prima di discese (10,9 e 11,5 volte);
annuncio di rimozione 2,67 a settimana (4 casi, intervallo 0,52-9,57) e 3,29 a giorno (17 casi); rimozione già annunciata per i 7 giorni dopo 0,89 a settimana (1 caso) e 2,47 a giorno (8 casi, 0,95-4,93).
I tre rapporti nuovi: acquisti/vendite aggressive bassi 1,47 (settimana) e 1,59 (giorno); rapporto fra i conti comprati e venduti basso 1,33 e 1,52; i trader grandi quasi niente (1,06-1,12; a giorno «alto» 0,85, cioè meno frequente).
Con il rapporto «alto» quasi sempre sotto 1: dove la folla compra in modo aggressivo le grandi mosse sono più rare.
Frequenze di base: settimana 7,5% salite, 8,3% discese (26.743 monete-settimana); giorno 4,2% e 3,0% (187.422 monete-giorno).
Avvertenza: i segnali di movimento (volatilità, distanza dal minimo) dicono che una moneta si muoverà, non dove: per questo A e B ottengono tanti successi sulla discesa e sulla salita insieme.
Quali pesano di più nel modello (perdita logaritmica peggiorata mescolando un segnale, ultima stima di dicembre 2024): per A il rendimento del Bitcoin a 7 giorni (0,078), la volatilità del Bitcoin (0,050), poi volatilità a 30 e 7 giorni, rapporto fra i conti, funding a 7 giorni; per B la volatilità e il rendimento del Bitcoin, volatilità a 7 giorni, distanza dal minimo, volume del giorno.
I primi due sono uguali per tutte le monete del giorno: dicono **quando** le grandi mosse sono più frequenti, non **quale** moneta si muoverà.

**Quanto indovina** (le 5 scelte di ogni periodo, contro la frequenza di base dello stesso periodo; intervallo al 95%):

| variante | salita: successo / base / volte | discesa: successo / base / volte | insieme |
|---|---|---|---|
| A (104 settimane) | 13,7% / 7,8% / 1,76 (1,48-2,07) | 24,8% / 8,7% / 2,85 (2,25-3,85) | 2,34 |
| B (728 giorni) | 14,5% / 4,3% / 3,37 (3,08-3,69) | 18,1% / 3,0% / 5,98 (5,03-7,27) | 4,45 |
| C (solo salita, come A) | 1,76 | - | - |

**Conto** (2 gennaio 2023 - 29 dicembre 2024; ordini a limite e costi come F5/G1; per B serie giornaliera sommata a settimane):

| | rendimento composto | discesa più grande | Sharpe 52 | 2023 | 2024 | spese totali | funding totale | costo medio per giro | correlazione F5 / G1 |
|---|---|---|---|---|---|---|---|---|---|
| A | +30,7% | -74,9% | 0,60 | -46,5% | +144,3% | 21,7% | 53,2% | 0,10% | 0,19 / 0,18 |
| B | +35,1% | -95,6% | 0,93 | +136,3% | -42,9% | 192,7% | 68,0% | 0,10% | 0,06 / 0,09 |
| C | -48,2% | -78,0% | 0,15 | -25,8% | -30,2% | 12,2% | 3,1% | 0,10% | -0,14 / -0,15 |
| F5 (stesse settimane) | +150,6% | -31,0% | 1,75 | +28,5% | +95,0% | - | - | - | - |
| G1 (stesse settimane) | +99,1% | -28,8% | 1,40 | +5,0% | +89,6% | - | - | - | - |

(Le spese e il funding sono somme dei rendimenti settimanali, non composte.) Posizioni: A in media circa 4 monete per lato (da 1 a 5: le monete che compaiono in tutte e due le liste si saltano, e sono spesso quelle più agitate).

**Esame in vigore** (`asticella.esame`, serie del 2023-2024): A NON PROMETTENTE (2023 negativo, t robusto 0,77, 87 settimane efficaci, probabilità che non sia fortuna 0,10); B NON PROMETTENTE (ogni anno positivo, t robusto 1,32, probabilità 0,18);
C NON PROMETTENTE (t 0,22, probabilità 0,02). Regola di prima (non ufficiale): tutte e tre non promettenti. Sulla «famiglia nuova, +3»: ho lasciato fare il conto alla funzione (vedi la lettura 8).
**Regola delle compagne** (F5 80% + candidata 20%, 2023-2024, i cinque criteri della 224): A guadagno di Sharpe -0,16 (serve +0,10), non meglio del riferimento con Bitcoin (2,49), contro il caso no: passa 2 criteri su 5 (discesa e anni);
B guadagno -0,03, discesa -41,2% contro -31,0% di F5, non meglio del riferimento con Bitcoin, contro il caso no: passa 1 su 5; C guadagno -0,20, discesa -20,0% (meglio), anni ok, non meglio del riferimento, contro il caso no: passa 2 su 5. Nessuna passa.
**Contro il caso** (200 giri, semi 242+i, probabilità mescolate nello stesso periodo; Sharpe): A 0,60 contro 95° percentile 0,97 (il vero batte l'83,5% dei giri); B 0,93 contro 0,18 (batte il 100% dei giri: **sopra**); C 0,15 contro 1,19 (batte l'11%).
Il caso medio perde (A -0,19, B -0,97): scegliere a caso le monete agitate e girarle ogni giorno costa molto.

### Variante migliore e sua sensibilità alle varianti vicine

Per l'esame scritto nessuna è promettente. Per Sharpe e per il confronto con il caso la migliore è **B** (ogni giorno), ma con discesa del 95,6%, spese del 193% in due anni, 2024 negativo e t di 1,3: non regge.
Le varianti vicine non erano previste (soglie, numero di monete, orizzonte, altro modello) e non sono state provate. Fra A, B e C la sensibilità osservabile è questa: passando da A (long e short) a C (solo acquisto) il rendimento scende da +30,7% a -48,2%, quindi tutto il poco che A guadagna viene dal lato corto.

### Anomalie e possibili errori di motore o dati

1. **Le tre colonne nuove dei metrics hanno una storia molto più corta di quella scritta nelle regole** («storia utile dal dicembre 2021»): i file ci sono dal 29 novembre 2021, ma nel 2022 i valori mancano in gran parte.
   Quota delle monete-giorno dell'universo con il valore: trader grandi 13% nel 2022 (100% dal 2023); acquisti/vendite aggressive 66% nel 2022 (99% dal 2023); conti comprati/venduti 95% nel 2022. Per il Bitcoin il rapporto dei trader grandi esiste nell'1% dei giorni del primo trimestre 2022 e nel 20% dell'ultimo.
   Il modello li usa come valori mancanti (il modello li accetta); lo studio conta come «senza segnale» i casi mancanti (denominatore intero), quindi sottostima un poco i rapporti di questi tre segnali del 2022.
2. Il contratto «rilanciato» compare nell'universo con la sua parte vecchia (`<MONETA>_prima_del_<giorno>`) e il modello può sceglierlo; il motore lo tratta come un contratto normale (costi di mercato dove mancano le candele a 1 ora).
3. Le candele a 1 ora per gli ordini a limite esistono solo per parte delle 200 monete; dove mancano il motore usa il costo a mercato (più alto, a favore della prudenza). Non ho contato quanti ordini ricadono lì.
4. Nel primo anno (2022) le monete con volume e prezzo sono meno di 200 (133 a inizio 2022): «le 200» sono quelle che esistono.
5. Nessun errore di motore o di caricatore trovato. Ho rilanciato `buchi_archivio` come controllo dei dati: ha riscritto `research/programma6/buchi_archivio.json` (file in git già modificato da altri; tre monete senza riempimento dopo il 1° settembre 2026, fuori dal periodo).

### Varianti non previste che proporrei (non eseguite)

* Scegliere le monete **dentro** i giorni «agitati» con un modello a due passi (prima quale moneta si muove, poi la direzione con un modello a parte), perché i segnali trovati dicono se, non dove.
* Solo i segnali dei 7 giorni dopo gli annunci di quotazione a pronti (7 volte, ma 19-80 casi): un evento da provare da solo (short dopo l'annuncio) con le sue regole.
* B con la discesa scelta più rara (una sola moneta per lato, o il solo lato corto) per ridurre le spese del 193%.
* Allungare lo studio con i dati del 2023-2024 soltanto per i tre rapporti nuovi (nel 2022 mancano).

### Domande aperte

1. «Sblocchi di gettoni annunciati nei 7 giorni dopo»: **lasciati fuori**. Il file grezzo dei calendari (`research/data/sblocchi/sblocchi.json.gz`) non c'è su questa macchina; l'unico residuo della prova 74 è `risultati_diciassettesima/eventi_G15.csv`, con solo i 513 eventi che hanno passato i filtri di quella prova
   (perpetuo con almeno 30 giorni, volume sopra 2 milioni, nessuna sovrapposizione): usarlo vorrebbe dire contare «nessuno sblocco» per le monete piccole, proprio quelle delle grandi mosse. È la lettura 7; se la sessione principale vuole gli sblocchi, serve ricostruire il file da DefiLlama (scarico).
2. Le soglie e i pesi sono stati letti come scritto: va bene che il successo di C si misuri sulla sola salita (1,76 volte, sotto il doppio)?
3. La regola delle compagne è stata applicata sul 2023-2024 (104 settimane) e non sul 2021-2024 come nella 224: è la lettura 9.

### Letture delle regole che ho dovuto scegliere (chiuse prima del calcolo, nessuna cambia l'esito scritto)

1. **Le 200 monete**: le prime 200 per dollari scambiati del giorno prima (riga chiusa), tolto il Bitcoin (è il riferimento), con la candela di decisione presente. All'inizio del 2022 le monete con volume sono 133 (mediana 181 nel periodo): sono tutte quelle.
2. **Bersaglio**: grande salita/discesa = rendimento della moneta da apertura a apertura (stesso rendimento del motore, 7 giorni dal lunedì, 1 giorno) meno quello del Bitcoin, ±0,15 (settimana) e ±0,08 (giorno).
3. **Stima del modello**: il primo lunedì del mese si usa ogni periodo il cui risultato è già noto a quel lunedì alle 00:00 (periodo finito); B si stima negli stessi lunedì con tutti i giorni noti. Senza arresto anticipato (così i 300 alberi sono tutti fatti). Segnali tutti mancanti nella stima: tolti per quella stima (solo `top_cambio30` nel primo mese).
4. **Segnali**: volatilità = deviazione standard dei rendimenti giornalieri logaritmici; le distanze dal massimo e dal minimo usano massimi e minimi giornalieri dei 30 giorni prima; il rango del volume e del funding fra tutte le monete del pannello con il dato; interesse aperto delle 00:00 del giorno di decisione (prima riga del file, stesso istante della decisione);
   rapporti nuovi: media dei valori del giorno, «livello dei 7 giorni» = media degli ultimi 7 giorni chiusi, «cambio rispetto ai 30 giorni prima» = livello dei 7 giorni meno il livello dei 7 giorni di 30 giorni prima; età del perpetuo = giorni dal primo prezzo del pannello, con tetto a 365 (il pannello comincia a gennaio 2021);
   Bitcoin: rendimento a 7 giorni e volatilità a 30 giorni.
5. **Annunci**: «nei 7 giorni prima» = pubblicati nei 7 giorni prima della decisione (quotazione a pronti, rimozione, nuovo perpetuo per le sigle abbinate a un perpetuo); «già annunciati per i 7 giorni dopo» = rimozioni con la data di rimozione scritta nel titolo, pubblicate prima della decisione, entro 7 giorni; i titoli delle quotazioni a pronti non hanno la data, quindi per loro esiste solo il «prima». L'etichetta di monitoraggio non è fra i tre tipi scritti e non è usata.
6. **Una moneta in tutte e due le liste si salta**: la moneta si toglie da tutte e due le liste e non si rimpiazza; i pesi sono 1/numero delle monete rimaste per lato (ogni lato resta al 100%). C usa la lista lunga di A dopo lo stesso salto.
7. **Sblocchi**: lasciati fuori, vedi domanda 1.
8. **L'esame con «famiglia nuova, +3»**: ho dato le tre serie (A, B, C) a `asticella.esame` come nuove e ho preso il risultato di ognuna; il conto delle famiglie lo fa la funzione (per correlazione). Se «+3» voleva dire altro (per esempio tre famiglie più il mazzo di oggi) l'esito non cambia: i t robusti sono 0,77, 1,32 e 0,22, lontani da 3.
9. **La regola delle compagne** con i cinque criteri della 224 sui lunedì del 2023-2024, riferimento con Bitcoin della 205; il caso del criterio 5 con le settimane della candidata mescolate (seme 242, 200 giri). La conferma sul 2025-2026 non si fa (periodo chiuso).
10. **Il caso (criterio 3)**: Sharpe a 52 settimane, probabilità mescolate fra le monete dentro lo stesso periodo con la stessa permutazione per salita e discesa.
11. **Il successo («indovina»)**: le 5 con la probabilità più alta *prima* del salto delle monete in tutte e due le liste; la base è la media dei periodi della quota di monete dell'universo che fanno la mossa. Il criterio 1 è soddisfatto per A (discesa 2,85, insieme 2,34) e B.
12. **Studio**: segnale «alto/basso» = quinto più alto/più basso del giorno fra le monete dell'universo; per i due segnali del mercato (uguali per tutte) sopra l'80° e sotto il 20° percentile di tutti i giorni (descrittivo); intervallo con 1000 ricampionamenti delle settimane o dei giorni (seme 242 e 243).
13. **Le scelte della prova non sono state cambiate dopo i risultati.** I file di codice non sono committati.
