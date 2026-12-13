# Prova 208 (HR) — la capitolazione dei minatori e la ripresa, Bitcoin solo in acquisto, a settimana

Regole di strategy-scout del 12 dicembre 2026 (giro delle 20:17, priorità del proprietario: strategie per i rialzi con un motivo proprio), scritte prima di ogni calcolo; numerate e committate dalla sessione principale lo stesso giorno.

Regole di strategy-scout del 12 dicembre 2026 (sera, richiesta del proprietario: strategie che guadagnano quando il mercato sale, con un motivo proprio), **scritte prima di ogni calcolo**. Numero provvisorio 208 (lo conferma la sessione principale).
Non toccano il registro. La esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor. Formato come la 207.

## Il perché
* **Dato mai usato** (`--cerca hash`, `minator`, `MVRV`, `Coin Metrics`: 0 risultati): la potenza di calcolo della rete Bitcoin, un giorno per riga dal 2009 (blockchain.com, `https://api.blockchain.info/charts/hash-rate?timespan=all&format=json&sampled=false`, raggiungibile il 12 dicembre 2026, gratuito).
* **Chi perde dall'altra parte (flusso forzato)**: quando il prezzo scende sotto il costo di produzione, i minatori spengono le macchine e **devono vendere** monete per pagare luce e debiti (capitolazione). Finché la potenza cala, c'è una vendita costretta
  che pesa sul prezzo; quando la potenza torna a salire, la vendita costretta è finita e resta il rialzo. La regola compra alla fine della vendita costretta: non vende nulla a nessuno per una scommessa, toglie un venditore dal mercato.
* **Fonte** (nessuno studio con testo verificato): l'indicatore «Hash Ribbons» di Charles Edwards (Capriole Investments, 2019, newsletter e video); ricerca web del 12 dicembre con `allowed_domains: ["youtube.com"]`: titoli come
  «Hash Ribbons Buy Signal: Should You Trust It?» (youtube.com/watch?v=UNtZ7b1aN0g) e «Bitcoin Miner Capitulation is Complete. History Says Buy.» (youtube.com/watch?v=4d9E1_x9_7Y); autori e date non leggibili da qui; le percentuali dichiarate nei video
  (6 su 7, 84%) **non contano come prova**: 5-7 casi, regole non scritte, spesso promozionali. Sulla ripresa dei minatori dopo il divieto in Cina del 2021 e dopo il dimezzamento esistono analisi di mercato, ma niente di verificato.
* **Non è già provata** (`--cerca hash/minator/difficolt`: 0; S1 44 e SC 100 usano le stablecoin; le prove sulla tendenza usano solo prezzi).
* **Stima onesta (1.000 USDT)**: la parte vale il 25% del conto, lunga su Bitcoin nelle fasi di ripresa; se riesce circa +8 punti l'anno sul conto; **probabilità 0,05**: i casi nel 2021-2024 sono pochissimi (5-8), il t da 3 non è raggiungibile
  con tanti pochi eventi (il cancello 0 lo conta); gran parte del guadagno sarebbe Bitcoin che sale. **A mercato fermo**: atteso vicino a zero (+0-2 punti), probabilità di superare t 2: 0,03. **Atteso circa 4 USDT.**

## Periodo di sviluppo e periodo chiuso (regola dell'11 dicembre)
* **Sviluppo: dal primo lunedì di gennaio 2021 ai lunedì con settimana finita entro il 31 dicembre 2024** (la potenza serve dal 1° novembre 2020 per le medie a 60 giorni). Dal 1° gennaio 2025: **periodo chiuso** (`research/VAULT.md`): nessun uso, nemmeno guardare.
  Lo apre una sola volta la sessione principale se passa condizione e revisione; per passare lì: rendimento netto positivo e Sharpe almeno la metà di quello dello sviluppo, stesso codice. I valori della potenza dopo il 31 dicembre 2024 si scartano al caricamento.

## Dati
Potenza giornaliera (nuovo, da scaricare e salvare in `research/data/hash_rate/` come file con data di scarico; **un punto = il valore del giorno UTC**, usato solo dal giorno dopo). Candele a 1 giorno e funding veri di BTCUSDT dal pannello
`research.programma6.seconda.pannello()` (motore della 174 per settimane e spese). F5: `risultati_centottantaseiesima/settimane_riferimento.csv.gz`; tendenza 184: `risultati_centottantaquattresima/settimane_A.csv.gz`; serie della 207 se esiste.
Controllo del dato: giorni mancanti (se più di 5 nel periodo di sviluppo, si riempie con il valore del giorno prima e si scrive); un valore a zero prima del 2012 non conta (fuori periodo).

## Il segnale (fissato)
Ogni lunedì 00:00 UTC, con i dati fino alla domenica prima.
* M30 = media della potenza degli ultimi 30 giorni; M60 = media degli ultimi 60. **Capitolazione** C = M30 sotto M60.
* **Segnale di ripresa**: M30 torna sopra M60 dopo che C è durata **almeno 7 giorni di fila** nei 180 giorni prima del ritorno.
* **A**: comprare Bitcoin (perpetuo BTCUSDT, **100% della parte, nessuna leva**) il primo lunedì dopo il segnale; restare **fino al primo lunedì in cui M30 è di nuovo sotto M60, o fino a 26 settimane**, la prima delle due. Poi contanti.
  Nuovo segnale solo dopo una nuova capitolazione (e di nuovo 7 giorni).
* **B**: come A, ma si entra solo se la chiusura di Bitcoin della domenica è sopra la media delle sue ultime 10 chiusure (la conferma sul prezzo dell'indicatore originale); se non c'è, si aspetta il lunedì dopo, **al massimo 4 lunedì dopo il segnale**, poi il segnale decade.
Quantità ferme dal lunedì al lunedì, ordini limite come la 56, funding vero (il lungo paga il funding positivo), costi confermati: 0,05% a mercato, 0,02% a limite, scarto 0,01% su Bitcoin. Nessun interesse sui contanti.
Nessun'altra media (30/60 fisse), nessun'altra durata (26 fisse), nessun'altra conferma sul prezzo.

## Le 2 varianti (fisse)
A (senza conferma) e B (con conferma). Entrambe nel conto.

## Cancello 0 (descrittivo, senza guardare i rendimenti)
(1) Quanti **segnali di ripresa distinti** ci sono nello sviluppo (almeno 4 per proseguire: sotto questa soglia la prova si ferma e si scrive «non valutabile: pochi eventi»), le date, e le settimane in posizione per A e B (almeno 30 per proseguire).
(2) Sovrapposizione con le settimane in cui la serie lunga della 184 A o della 205 B (Bitcoin sopra la media dei 100 giorni) sono dentro: se la quota di settimane in posizione di HR che sono anche in posizione della 205 B supera il **90%**, HR è «Bitcoin sopra la media» con un altro nome: si scrive
e si calcola lo stesso solo il test a mercato fermo (6 qui sotto). (3) Correlazione settimanale con F5: descrittiva.

## La miscela (la cosa che si giudica)
Pesi fissi **75% F5, 25% HR**, ribilanciati ogni lunedì (serie = 0,75·F5 + 0,25·HR; contanti = rendimento 0 per la parte HR nelle settimane fuori posizione). Sensibilità descrittiva 10% e 40%.
Si misura contro F5 da sola sulle stesse settimane: composto l'anno, Sharpe su 52 settimane, discesa più grande, ogni anno 2021-2024 (anni senza posizione: scrivere), guadagno medio nelle settimane con Bitcoin sopra +5% e sotto −5%;
esame in vigore (`asticella.esame`) sulla serie di HR da sola **e** sulla miscela; correlazione con F5, con G1, con la 184 A; beta verso Bitcoin del netto; conto senza la settimana migliore.
**Condizione per dire la miscela promettente** (tutte, scritta prima):
1. Sharpe della miscela almeno 0,10 sopra F5 da sola;
2. discesa più grande della miscela non più profonda di F5;
3. guadagno medio della miscela nelle settimane con Bitcoin sopra +5% sale rispetto a F5 da sola;
4. composto l'anno della miscela almeno l'80% di quello di F5;
5. correlazione di HR con F5 sotto 0,3;
6. **a mercato fermo**: la serie HR − pos·m, dove pos = 1 nelle settimane in posizione (0 fuori) e m = rendimento medio settimanale del perpetuo di Bitcoin (netto di funding) su **tutte** le settimane dello sviluppo, ha media positiva e **t robusto (settimane efficaci) almeno 2**
   (non 3: le settimane in posizione sono una parte; il t da 3 resta nell'esame in vigore sulla serie da sola);
7. la miscela resta sopra F5 per Sharpe senza la settimana migliore di HR.

## Conto delle prove
Famiglia nuova («segnale dei minatori, Bitcoin solo acquisto»), 2 varianti: conto +2, N +1 (la sessione principale conferma con `asticella.py`).

## Cosa si consegna
`research/programma7/duecentottesima.py`, `RISULTATI_DUECENTOTTESIMA.md`, `risultati_duecentottesima/` (settimane_A, settimane_B; colonna `netto`), varianti in `research/trials/`, il file scaricato della potenza. A schermo al massimo 20 righe.
Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`208: HR: la capitolazione dei minatori e la ripresa (potenza di calcolo della rete, blockchain.com, mai usata; Hash Ribbons di Edwards 2019, solo come spunto): long Bitcoin dalla ripresa di M30 su M60 (A) o con la conferma del prezzo a 10 giorni (B); miscela 75/25 con F5; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
