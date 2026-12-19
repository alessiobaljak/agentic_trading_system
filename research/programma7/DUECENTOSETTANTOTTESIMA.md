# Prova 278 (TG): la tendenza di ogni moneta su G11 e su F5

Regole della sessione principale del 19 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
Il proprietario (19 dicembre 2026), dopo la prova 275 (la tendenza dei 20 giorni come conferma delle scelte di G1, che regge sul periodo
chiuso): «poi riprova le stesse nuove di G1 su G11 e F5». G11 sceglie come G1 con anche il funding dell'ultimo giorno; F5 sceglie come G1 ma
decide il lunedì. Su F5 la prova 45 ha messo la tendenza dei 20 giorni **solo sulle entrate** e ha peggiorato (Sharpe 1,02 contro 1,93, lati
con 0-2 monete); i modi «sempre» e «a metà» e la regola dei 5 non sono mai stati provati su F5, e niente su G11.

## Le strategie e il motore
G11 e F5 **al 300%** con lo stop del conto vero nel motore orario della prova 257 (`research/programma7/duecentocinquantasettesima.py`, punti
1-15; G11 con `periodi_G`, F5 con `periodi_F5`), senza le regole di uscita della 257; il motore si copia nel file della prova. Senza il filtro
il motore deve ridare `risultati_duecentocinquantasettesima/base_G11.csv.gz` e `base_F5.csv.gz` (capitale finale entro lo 0,1%, stop negli
stessi giorni).

## Le varianti
**Le stesse 12 della 275** per ognuna delle due strategie (4 tendenze T1-T4 × 3 modi e, s, m; regola dei 5; tendenza non calcolabile «d'accordo»;
tutte le chiusure di «Chiuso prima del calcolo» della 275 e di `verifica_duecentosettantacinquesima.md`): **24 varianti**.
* **G11**: le tendenze si leggono il giorno k come nella 275 (righe del pannello prima del giorno k); il modo «e» usa lo stato della banda di G11
  con il segnale di G11 (`tredicesima.segnale_fresco`).
* **F5**: decide il lunedì: le tendenze si leggono al lunedì (righe del pannello prima del lunedì, `C[i-1]` = la chiusura della domenica); il
  modo «e» usa lo stato della banda settimanale di F5; nei modi «s» e «m» il filtro tocca i pesi del lunedì, che restano per tutta la settimana.

## Come si sceglie e come si prova
Come la 275 (e la 274), per ognuna delle due strategie separata: la variante con il rendimento composto più alto sul 2021 (parità entro 0,1
punti percentuali, poi chi toglie meno monete, poi l'ordine T1-T4 ed e, s, m), scritta in `scelta_2021.json` prima delle misure del 2022-2024;
poi sul 2022-2024 contro la stessa strategia senza il filtro, gli stessi 5 punti della 275 (composto più alto e in almeno 2 dei 3 anni; Sharpe
non più basso; somma dei giorni in perdita più piccola; discesa oraria non più profonda di oltre 3 punti; esame con le 24 varianti nel conto e
nessun anno negativo). Per F5 i «giorni» sono quelli del motore orario (la serie dei giorni di `periodi_F5`), le settimane per l'esame dal
lunedì. Si scrive accanto, senza peso, **T1_s e T1_m** (le due della 275 nel paper) per tutte e due le strategie, anche se non sono le scelte.

## Il periodo chiuso
Solo lo sviluppo, fino al 31 dicembre 2024 (`research/VAULT.md`). Una variante che passa i 5 punti va dal revisore; il periodo chiuso si apre
una volta sola, con lo stesso codice.

## Cosa si consegna
`research/programma7/duecentosettantottesima.py`, `RISULTATI_DUECENTOSETTANTOTTESIMA.md`, `risultati_duecentosettantottesima/` con
`giorni_<strategia>_<tendenza>_<modo>.csv.gz` e `research/trials/duecentosettantottesima.csv`. A schermo al massimo 20 righe.

## Conto delle prove
24 varianti, nella famiglia della 275: «la tendenza del prezzo come filtro delle scelte del funding».

## Chiuso prima del calcolo (verifica di strategy-researcher, 19 dicembre 2026; letture della sessione principale)
Si accettano **tutte le 16 proposte** di `verifica_duecentosettantottesima.md`, così come sono scritte lì (quel file fa parte delle regole). Le
risposte alle tre domande aperte:
1. Le 12 serie della 275 non si mettono fra le «nuove» dell'esame: sono già nel mazzo, e l'esame conta le famiglie per correlazione su tutto il
   mazzo; le nuove sono le 24 di questa prova, le candidate le 2 scelte.
2. F5: il filtro si applica a tutte le 260 righe settimanali (anche le 52 prima del 4 gennaio 2021: lo stato della banda e la prima settimana
   vengono dal filtro), le misure sulle 208 settimane della prova.
3. Vale l'esame con le 24 serie; quello con le sole 12 di ogni strategia si scrive accanto, senza peso.
La regola dei 5 non è una variante (punto 9): le varianti sono 4 tendenze × 3 modi × 2 strategie = 24.

## Il periodo chiuso, aperto per decisione del proprietario (19 dicembre 2026, prima di aprirlo)
Dopo i risultati, alla domanda «Apro il periodo chiuso anche per il filtro su G11 e su F5?»: «Apri G11 e F5». Il periodo chiuso si apre **una volta sola**
per la prova 278, per sua scelta, anche se nessuna delle due scelte passa i 5 punti. Cosa si calcola, scritto prima:
* **G11**: T1_s (la scelta del 2021) e G11 com'è; **F5**: **T1_s** (la tendenza dei 20 giorni nel modo «sempre», la stessa del paper di G1T; **non** è la
  scelta del 2021, che era T2_e: si prova per decisione del proprietario, dopo che la sessione l'ha proposta guardando il 2022-2024) e F5 com'è. Solo da
  mostrare: T1_m per tutte e due, e T2_e di F5 (la scelta del 2021).
* Con il codice della prova (`duecentosettantottesima.py`) senza cambiare niente: motore orario della 257, 300%, stop del conto vero, ripartenza giusta;
  il motore parte dal 4 gennaio 2021 (F5 dalle settimane prima, come nella prova); le serie si leggono dal 30 dicembre 2024 (giorno 20087) con il capitale
  riportato a 1; ultimo giorno come la 275 sul periodo chiuso (il più piccolo fra l'ultimo giorno del pannello e l'ultimo lunedì delle settimane intere
  più 6).
* **Le esecuzioni**, accanto, come nel periodo chiuso della 275 (`duecentosettantacinquesima_chiuso.py`): ordini limite al tocco, 27% a mercato, tutto a
  mercato; per G11 anche l'entrata alle 00:00 e alle 01:00 (tutto a mercato, senza stop). Per F5 l'entrata ritardata non si calcola (il metodo della
  revisione è per i giorni).
Per ognuna: composto e guadagno l'anno, 2025 e 2026 separati, Sharpe dei giorni, discesa più grande (chiusure orarie), somma dei giorni in perdita, spese
l'anno, stop, differenza settimana per settimana contro la strategia senza filtro (media e t con le settimane efficaci). **Nessuna decisione**: i numeri al
proprietario prima di ogni passo. Il programma `duecentosettantottesima_chiuso.py` si controlla prima dell'apertura (sullo sviluppo deve ridare le serie della
prova per G11, G11 T1_s, F5, F5 T1_s, T1_m e T2_e entro lo 0,1%) e legge pannello e ore del 2025-2026 solo dopo che l'apertura è scritta
(`vault._deve_essere_aperto(278)`, `vault.pannello_aperto(278)`, `vault.ore_aperte(278, simbolo)`).
