# Prova 240 (TC): tutte le combinazioni fra tutte le strategie provate

Regole della sessione principale del 17 dicembre 2026, **scritte prima di ogni calcolo della prova**.

## Da dove viene
Il proprietario (17 dicembre 2026, dopo la prova 239, dove F5 e G11 metà e metà passa l'esame in vigore con 0,84): «ora con lo stesso
approccio rifai queste combinazioni con tutte e dico tutte le strategie, le devi combinare tutte tra di loro nelle n versioni possibili, non
mi interessa se saranno centinaia, devi verificare ogni combinazione possibile tra tutte le strategie (incluse ovviamente quelle in paper,
demo e quelle non passate)».

**Detto onestamente, prima di cominciare**: con circa 270 strategie le combinazioni possibili sono 2 alla 270 (un numero di 82 cifre):
nessun computer le calcola. Si calcolano **tutte le coppie** (con tre quote), **tutte le terne** (milioni) e **la combinazione grande
migliore** costruita aggiungendo una strategia alla volta. E siccome fra milioni di prove qualcuna sembra ottima solo per caso, la migliore
passa solo se supera la **correzione per tutte le prove fatte** (sotto, punto 2).

## La biblioteca (fissata prima)
Tutte le serie settimanali di `research.programma6.asticella.serie_nuove()` con almeno 150 settimane fra il 4 gennaio 2021 e il 31 dicembre
2024, **tranne** quelle di `asticella.BOCCIATE_DAL_REVISORE` (calcoli sbagliati, non strategie). Al posto della serie «24 F5» si usa F5 con
la correzione del funding, `research/programma6/risultati_controllo_parita/settimane_F5.csv.gz` (voce P44 del backlog). Comprende le
strategie in corso (G1, G11, G1 neutra, F5) e tutte quelle non passate. Le settimane mancanti valgono 0 (contanti). Periodo: dal 4 gennaio
2021 all'ultima settimana finita entro il 31 dicembre 2024 (`research/VAULT.md`). Valori come nelle loro prove (netti, con i loro costi).

## Le combinazioni (fissate prima)
* **Coppie**: tutte, con le quote 50/50, 70/30 e 30/70 (la prima strategia della coppia nell'ordine dei nomi prende il 70 nella seconda
  versione).
* **Terne**: tutte, a quote uguali (un terzo ciascuna).
* **La combinazione grande**: partendo da F5, si aggiunge ogni volta la strategia che alza di più lo Sharpe della media a quote uguali; ci
  si ferma quando nessuna lo alza di almeno 0,02, o a 10 strategie.
* Ribilanciate ogni lunedì, senza spese aggiuntive (come nelle prove 224 e 239).

## Come si sceglie e quando passa
1. **La classifica**: Sharpe a 52 settimane sul 2021-2024. Si scrivono le prime 50 coppie, le prime 50 terne e la combinazione grande, con
   composto, discesa, anni negativi e correlazione con F5.
2. **La correzione per tutte le prove fatte** (White 2000, «Reality Check»): sulla differenza settimanale fra ogni combinazione e F5 da
   sola; ricampionamento a blocchi di lunghezza media 4 settimane (Politis e Romano 1994), 500 giri, seme 240, sullo stesso insieme di
   combinazioni (coppie, terne, e la combinazione grande rifatta in ogni giro). La migliore passa solo se la probabilità che il suo
   vantaggio su F5 venga dal caso è **sotto 0,05**.
3. **La prova dentro lo sviluppo**: la stessa classifica fatta sul **2021-2022 soltanto**; la migliore coppia, la migliore terna e la
   combinazione grande di quegli anni si guardano sul **2023-2024** contro F5 da sola e contro F5 e G11 metà e metà (prova 239).
4. Per le prime 10 di ogni tipo: la **regola delle compagne** del proprietario (15 dicembre): Sharpe almeno 0,10 sopra F5 da sola, discesa
   non più profonda, anni negativi non di più, Sharpe sopra F5 + 20% Bitcoin (come nella prova 239) e discesa non più profonda della sua; e
   l'esame in vigore (`asticella.esame`), solo da mostrare.
5. **Si può fare davvero?** Per ogni combinazione fra le prime: quante strategie ha, se ognuna gira già nel paper o nel demo, se ognuna ha i
   dati in avanti (alcune prove usano dati che non si aggiornano, o eventi).

## Il periodo chiuso
Non si apre in questa prova. Per le combinazioni fatte **solo** di strategie delle prove prima della 184 (le loro serie arrivano al 2026, già
viste da quelle prove) si scrive anche il 2025-2026, come conferma debole; per le altre il 2025-2026 resta chiuso.

## Cosa si consegna
`research/programma7/duecentoquarantesima.py`, `RISULTATI_DUECENTOQUARANTESIMA.md`, `risultati_duecentoquarantesima/` con le classifiche
(csv) e le serie delle combinazioni migliori con il nome che comincia per `miscela_` (non entrano nel conto come strategie nuove). A schermo
al massimo 20 righe.

## Conto delle prove
Una scelta fra serie già nel conto: la correzione del punto 2 conta tutte le combinazioni calcolate.
