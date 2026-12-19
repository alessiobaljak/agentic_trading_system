# Prova 279 (OG): G11 e F5 decisi a un'altra ora

Regole della sessione principale del 19 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
Il proprietario (19 dicembre 2026): «poi riprova le stesse nuove di G1 su G11 e F5». Per G1 la prova 276 ha deciso e ribilanciato a ognuna
delle 24 ore: nessuna ora è meglio delle 00:00 fuori dal caso (la migliore, le 14 UTC, t +0,50). Qui la stessa domanda per G11 (ogni giorno) e
per F5 (il lunedì). **La regola di mezzanotte della prova 274 non si ripete** su G11 e F5: ha fallito su G1 perché togliere le vendite nei
rialzi del Bitcoin toglie la protezione nei ribassi (2022 −44%), e la prova 206 ha già trovato lo stesso su F5; G11 sceglie quasi le stesse
monete di G1. Si scrive nel registro.

## Le varianti
* **G11 a H0 … H23** e **T3**, **T6** (il conto in 3 o 6 parti a ore diverse), nel motore della prova 276
  (`research/programma7/duecentosettantaseiesima.py`, con le sue chiusure e la correzione apertura su apertura). Il segnale di G11 all'ora `h`:
  la media dei ranghi del funding dei 7 giorni (le 168 ore prima, regolamenti veri, come la 276) e del funding dell'ultimo giorno (le 24 ore
  prima), come `tredicesima.segnale_fresco` a `h` = 0. 26 varianti.
* **F5 il lunedì a H0 … H23**: la settimana va dal lunedì all'ora `h` al lunedì dopo alla stessa ora; segnale, volatilità e universo come la 276
  all'ora d'inizio del lunedì; nel motore della 276 con periodi di 168 ore (la parte di F5 del motore della 257, `periodi_F5`, con l'ora
  d'inizio spostata). 24 varianti.
**50 varianti.** Il controllo del motore: H0 con il ripiego della 257 ridà `base_G11.csv.gz` e `base_F5.csv.gz` della 257 entro il 2% del
capitale finale, stop negli stessi giorni; se non passa ci si ferma. Poi tutte le ore senza le monete senza candele a 1 ora, come la 276.

## Quando passa (sul 2021-2024, contro H0 della stessa strategia)
Gli stessi criteri della 276: composto più alto e più alto in almeno 3 dei 4 anni; differenza settimanale con t almeno 3; un'ora vicina con t
almeno 2; esame con le 50 varianti nel conto, nessun anno negativo. T3 e T6 di G11 come nella 276.

## Il periodo chiuso
Solo lo sviluppo, fino al 31 dicembre 2024 (`research/VAULT.md`).

## Cosa si consegna
`research/programma7/duecentosettantanovesima.py`, `RISULTATI_DUECENTOSETTANTANOVESIMA.md` (le due curve delle 24 ore),
`risultati_duecentosettantanovesima/` con `giorni_<strategia>_<variante>.csv.gz` e `research/trials/duecentosettantanovesima.csv`. A schermo al
massimo 20 righe.

## Conto delle prove
50 varianti, nella famiglia della 276: «l'ora del ribilancio».

## Chiuso prima del calcolo (verifica di strategy-researcher, 19 dicembre 2026; letture della sessione principale)
Si accettano **tutte le 16 proposte** di `verifica_duecentosettantanovesima.md`, così come sono scritte lì (quel file fa parte delle regole). Le
risposte alle quattro domande aperte, tutte come proposto:
1. La correzione apertura su apertura della 276 vale **anche per F5** (il rendimento della settimana è l'apertura dell'ora `s + 168` sull'apertura
   dell'ora `s`; dentro, per lo stop, le chiusure orarie).
2. Il controllo di F5 passa al **2%** come scritto, con gli stop negli stessi giorni e nelle stesse ore della 257; si scrive accanto anche l'esito
   allo 0,5%.
3. Il giorno dello stop di F5 resta relativo al periodo, come nella 257, e si scrive.
4. T3 e T6 solo per G11.

## Correzione dopo il controllo del motore di F5 (19 dicembre 2026, prima di calcolare le varianti)
Il controllo di F5 non è passato (H0 con il ripiego ×23,93 contro ×29,21, −18,1%; stop negli stessi giorni e ore) per il punto 7 della verifica:
la banda di F5 partiva con la memoria vuota al 4 gennaio 2021, mentre la 257 la calcola su tutte le settimane del pannello e arriva al 2021 con
la sua memoria. Il controllo di G11 era passato (×31,3449 contro ×31,3438); nessuna variante era stata calcolata. **Per F5, a ogni ora, la memoria
della banda (lunghi e corti) all'inizio è quella che F5 della 257 ha nella settimana prima del 4 gennaio 2021**; da lì le 208 settimane si
calcolano con i dati dell'ora `h`. Con questa memoria H0 con il ripiego fa ×28,96 (−0,85%): passa il 2% scritto, non lo 0,5% scritto accanto, e si
scrive. Il controllo resta lo stesso.
