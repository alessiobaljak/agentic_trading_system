# Prova 141: ambiguità chiuse prima del calcolo (22 dicembre 2026)

## A. Controllo dei dati (scritte prima di scaricare i prezzi)
1. **«Differenza annua sotto 0,5 punti»**: per ogni simbolo (SPY, SSO, UPRO, DBMF, GLD, BTAL) e anno, rendimento totale dell'anno (chiusura
   dell'ultima seduta dell'anno prima -> dell'ultima dell'anno, dividendi compresi) di Alpaca (rettifica «all») contro Yahoo («Adj Close»).
   Il primo anno di un simbolo parte dalla prima chiusura comune. Si confrontano anche, anno per anno, la somma dei dividendi divisa per il
   prezzo medio (Alpaca operazioni societarie contro Yahoo) e i frazionamenti. Qualunque anno fra 2016 e 2024 (per DBMF dal 2019) con
   differenza di rendimento o di dividendi di 0,5 punti o più ferma la prova.
2. **AQMIX e PQTIX** sono fondi comuni: Alpaca non li ha. Si controllano Yahoo contro sé stesso (rettifica ricostruita da quota e
   distribuzioni) e, se raggiungibile, contro una seconda fonte pubblica. Il controllo dei 0,5 punti non si può pretendere su di loro: sono
   «solo informazione» e il loro limite si scrive.

## B. Esito della lettura A e domande da chiudere prima di un eventuale calcolo (nessun rendimento di variante calcolato)
Con la lettura A.1, scritta prima dei dati, **il controllo fallisce** (`VERIFICA.md`): la prova è ferma. Cambiare A.1 adesso, dopo aver
visto quali anni falliscono, non spetta a chi esegue. Domande per la sessione principale, con la lettura che proporrei:
1. **Soglia 0,5**: su quali anni e su che cosa? Proposta: solo gli anni giudicati (2020-2024) e solo dividendi e frazionamenti (effetto
   sulla rettifica), non lo scarto fra ultimo scambio di Alpaca e chiusura ufficiale (che da solo fa 0,61 punti su UPRO 2021). BTAL 2024
   passa perché la rettifica di Alpaca contiene la distribuzione che manca solo nel suo elenco delle operazioni.
2. **DBMF dicembre 2019** (distribuzione di circa 2,25 $ a quota assente in Alpaca): proposta: la serie delle varianti parte dal gennaio
   2020 (acquisto all'apertura del 2/1/2020), oppure per DBMF 2019 si aggiunge la distribuzione di Yahoo. Il 2019 è comunque «solo letto».

Altre letture che userei (non ancora applicate a nessun rendimento):
3. «Giudizio dal 2020» (riga specifica) vale sopra «dal 2016 o dal primo anno con dati» (righe comuni).
4. Se si parte nel 2019: primo ordine all'apertura della prima seduta di giugno 2019.
5. Costi per lato: 0,02% SPY; 0,05% SSO, UPRO, DBMF, GLD, BTAL e fondi comuni; tassa SEC sulle vendite; debito di V6 sui giorni di
   calendario / 360.
6. Controlli AQMIX e PQTIX: la quota del giorno di esecuzione è il prezzo (ordine eseguito alla chiusura di quel giorno); SSO e SPY prima
   del 2016 da Yahoo; partenza febbraio 2010 e febbraio 2014; giudizio dal primo anno intero.
7. Versione del periodo chiuso: V1; «passa sullo sviluppo» = criterio del proprietario sul 2020-2024.

## C. Dopo il chiarimento della sessione principale (scritte prima di ogni conto di portafoglio)
**Cosa avevo già visto**: nel controllo dei dati ho visto i rendimenti annui dei singoli fondi (SPY, SSO, UPRO, DBMF, GLD, BTAL, AQMIX,
PQTIX), prima del chiarimento. Nessun rendimento di portafoglio.
Chiuse dal chiarimento in `REGOLE.md`: fonte Yahoo (Alpaca solo controllo, più V1 su Alpaca accanto); soglia solo su dividendi e
frazionamenti 2020-2024; DBMF dal suo inizio con la distribuzione 2019 di Yahoo; giudizio dal 2020; AQMIX e PQTIX solo su Yahoo.
Letture che applico:
1. **BTAL 2024**: passa la soglia perché il dividendo sta nella rettifica di Alpaca (rendimento uguale entro 0,004 punti); manca solo
   nell'elenco delle operazioni. Tocca solo V5.
2. Primo ordine: decisione all'ultima seduta di maggio 2019, acquisto all'apertura della prima seduta di giugno. Giudizio, criterio ed
   esame sul 2/1/2020 - 31/12/2024; il 2019 (giugno-dicembre) solo scritto.
3. Come B.3, B.5, B.6 e B.7. Apertura a prezzo rettificato = Open x AdjClose / Close. Al ribilancio i pesi si applicano al conto al netto
   dei costi. SPY di confronto comprato e tenuto, senza costi.
4. Contanti fermi (controllo senza DBMF): tasso dei buoni del Tesoro a 3 mesi. Debito (V6): 6,75% sui giorni di calendario / 360.
5. Controlli lunghi: giudizio dal 2011 (AQMIX) e dal 2015 (PQTIX); accanto gli stessi giorni 2020-2024 per il confronto con V1.
