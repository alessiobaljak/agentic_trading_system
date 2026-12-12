# Verifica della prova 188 (12 dicembre 2026)

Regole committate: ece444d (`CENTOTTANTOTTESIMA.md`). Dati controllati con il caricatore di sviluppo (`research/src/vault.py`).

## Esito: eseguibile, nessuna ambiguita' che cambi il senso della prova. Letture scelte (non fermano il calcolo, ma cambiano un po' i numeri e vanno viste)

1. **Segnale e pesi in un giorno diverso dal lunedi'**: le funzioni ufficiali (funding a 7 giorni, volatilita' a 30 giorni, universo, banda 20%/40%)
   accettano un giorno qualunque. Ogni parte e' una F5 sul suo giorno: la banda (entrata 20%, uscita 40%) ha la memoria della parte
   (le sue settimane precedenti, dall'inizio del pannello come F5 del lunedi'). Controllo: la parte del lunedi' e' uguale a F5 della 187.
2. **Capitale di ogni parte**: un settimo del conto al primo giorno (4 gennaio 2021) e al primo lunedi' dopo ogni stop; fra l'inizio e il suo
   primo giorno di decisione la parte sta in contanti (rende zero). Poi ogni parte compone il suo risultato netto di ogni settimana; il 300%
   e' sul suo valore alla decisione.
3. **Spese**: solo della parte che cambia quel giorno (ordini limite, candele a 1 ora, come la 174). La prima settimana di ogni parte usa la
   regola della 187 (come se tenesse gia' la settimana prima); dopo uno stop la parte apre dal vuoto.
4. **Stop, pavimento, ripartenza sul conto intero**: valore del conto ora per ora = somma delle parti; stop a -35% dal massimo e pavimento 65%
   del valore di inizio fase, come la 174; allo stop chiudono tutte le parti (spese di chiusura a mercato sul peso di ogni parte, senza
   compensare le monete fra parti: lettura prudente); ripartenza al primo lunedi' con data dopo il giorno dello stop, ogni parte con un settimo.
5. **Fine del conto (cambia di una settimana)**: dal 31 dicembre 2024 manca la settimana finita di alcune parti (giovedi'-domenica). Il conto
   si ferma alla mezzanotte di lunedi' 23 dicembre 2024 (tutte le parti con la settimana finita entro il 31 dicembre): 207 settimane dal lunedi'
   4 gennaio 2021, una in meno della 187 (208). Il riferimento si calcola sulle stesse 207 settimane.
6. **Valore del conto a ogni lunedi' (settimane per l'esame)**: le parti a meta' settimana si contano a valore di mercato con il funding
   gia' maturato (in proporzione alle ore); le parti che finiscono la settimana quel lunedi' sono incassate.
7. **Liquidazioni**: sul conto intero, margine 1% e 2,5% sul valore del caso peggiore contro il totale delle posizioni (somma dei valori
   di ogni parte, senza compensare). Si contano le ore; la 187 contava per settimana.
8. **Discesa dentro la settimana nel caso peggiore**: ogni punto del caso peggiore contro il massimo delle chiusure fino a li'; stessa
   definizione per riferimento e varianti (non e' il calcolo della 187: con una parte che cambia ogni giorno la serie a blocchi della 187
   metterebbe un salto in su ogni giorno).
9. **Minimi di Binance (variante B)**: la 174 non ha un conto dei minimi. Esiste quello della prova 148 (`ottantaseiesima.py`, filtri
   `risultati_ottantaseiesima/filtri_binance_2026-11-06.json`, serie «vero», «come il bot oggi»: ogni variazione sotto il valore minimo,
   la quantita' minima o il passo non si fa; la chiusura e' sempre della posizione intera), pero' a **capitale fisso e giornaliero**. Lettura
   scelta: stessa riga di conto (controllata identica a `conto_vero` su 80 settimane, differenza 0), ma il capitale in USDT di ogni parte e' il
   suo valore alla decisione per 1.000 USDT di conto iniziale (si compone), i filtri sono quelli di oggi (6 novembre 2026) applicati a
   tutto il passato (come nella 148), e le posizioni tenute senza chiudere (sotto il minimo) restano nel conto con la loro quantita'. Il
   riferimento B parte dal vuoto (anche la prima settimana paga l'apertura intera).
10. **Rischio di stop entro 52 settimane**: per ogni lunedi' di partenza (207), conto 1, apertura dal vuoto, come la 187.

Nessun dato dopo il 31 dicembre 2024 viene letto.
