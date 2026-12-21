# Prova 124: ambiguità trovate prima del calcolo (21 dicembre 2026)

Fermata: nessun dato scaricato, nessun rendimento calcolato, niente in `varianti.csv`. Lette: `REGOLE.md`, `prova_122/{scarica,prova}.py` e i suoi Chiarimenti, `prova_097/scarica.py`,
`dati_comuni.py`, README (costi), `ELENCO_PROVE.md` (tipi). Precedente usato: la 122 ha scelto la lettura (a) senza sottrazioni per lo scarto e «M2 = ampiezza unita delle due barre».

## Bloccanti (cambiano in modo netto i numeri; serve la tua scelta)

**1. Scarto: una barra o due?** Le regole dicono «ordine a mercato entrato alle 9:35-9:36» e «come ha fatto la 122». La 122 aveva due misure: M1 (una barra: mezza ampiezza della sola barra delle 9:31) e
M2 (ampiezza unita delle due barre, circa il doppio: 0,21% contro 0,37% all'apertura). Qui lo stop è a 10% dell'ATR (circa 0,2-0,3% del prezzo): la differenza M1/M2 decide da sola se V1 vive.
*Proposta*: costo ufficiale = M2 (la più prudente, e la lettura letterale di «9:35-9:36»; 15:55-15:56 uguale); M1 scritta accanto come sola informazione, fuori dall'esame (come la lettura (b) della 122).
Mediana per anno e per fascia (100 più scambiati del mese / altri), metà ampiezza (massimo−minimo)/chiusura/2, nessuna sottrazione (lettura (a) della 122). (d) = questo costo raddoppiato.

**2. Tetto di leva 4: come si applica.** «Esposizione totale limitata a leva 4» non dice l'ordine. *Proposta* (senza sguardo nel futuro): i titoli si riempiono in ordine di tempo (a parità, il volume relativo più alto);
ogni nuova posizione prende al massimo lo spazio che resta sotto 4 × 40.000 $ (azioni intere, ridotta o saltata se lo spazio finisce); l'esposizione di una posizione fermata dallo stop NON si libera (prudente).
V5: stesso metodo con tetto 2 × 40.000 $.

**3. Rischio per titolo in V3.** «1% del conto diviso 20» con 50 titoli: diviso 20 (rischio totale 2,5%) o diviso 50? *Proposta*: diviso il numero di titoli scelti (20 → 0,05% ciascuno; 50 → 0,02% ciascuno): il rischio totale resta 1% in tutte le varianti.

**4. Prezzo di uscita delle 15:55 contro il costo misurato.** Le regole dicono «prezzo = chiusura della barra delle 15:55» (con barre da 5 minuti è il prezzo delle 16:00) ma lo scarto è misurato sull'ordine delle 15:55-15:56.
*Proposta*: letterale (chiusura della barra da 5 minuti 15:55-16:00) con lo scarto delle 15:55; il limite (5 minuti di differenza fra ordine e prezzo) scritto in RISULTATI.md.

## Minori (scelgo la lettura prudente, procedo se mi dici di andare avanti; riportate in RISULTATI.md)
5. **Scarto per uscite con lo stop** (durante la giornata): si usa lo scarto delle 9:35 (il più alto); quello delle 15:55 solo per l'uscita finale. Entrata: scarto delle 9:35 (anche per V4, dopo le 9:45).
6. **Riempimento con salto**: lungo riempito a max(livello, apertura della barra) + scarto (corto: min − scarto), non al livello; stop: se la barra apre oltre lo stop, uscita all'apertura (peggiore dei due). Nella barra di entrata, se anche lo stop è toccato: perdita allo stop.
7. **Volume relativo**: media delle barre 9:30 dei 14 giorni di borsa prima, servono almeno 10 giorni con la barra; una doji (chiusura = apertura) resta fra i 20 ma non opera (nessuna sostituzione). V4: barra 9:30-9:45 (somma di tre barre) contro la stessa somma.
8. **Dati**: prezzi aggiustati come in tutte le prove (`adjustment=all`, feed sip). Per il filtro «prezzo sopra 5 $», «volume medio 1.000.000» e «ATR sopra 0,50 $» si usano le barre giornaliere GREZZE (ATR in percentuale dall'aggiustato × prezzo grezzo, per non avere salti nei frazionamenti); lo stop usa l'ATR aggiustato (come i prezzi intraday). ATR = media semplice del range vero a 14 giorni.
9. **Giorni**: mezze giornate (nessuna barra 15:55) saltate; titolo senza barra alle 15:55: ultima barra del giorno. Conto fisso a 40.000 $ (nessun interesse composto fra le operazioni), serie del giorno = profitto/40.000, tipo E (già oltre i contanti): conto = contanti + serie, contanti tolti una volta (`contanti=`). Costi: tassa SEC 0,00206% sulle vendite (uscita dei lunghi, entrata dei corti); niente prestito (intraday).
10. **Controlli**: (a) direzione invertita con la regola d'entrata del lato nuovo (barra al rialzo → corto, ordine stop al minimo della prima barra); (b)/(c): 200 estrazioni, seme 124, stessa regola di entrata, stesso tetto; «batte il 95° percentile» = annuo sul conto E Sharpe oltre i contanti entrambi sopra il 95° delle 200 (due soglie, tutte e due richieste). Correlazione con lo SPY: serie del giorno contro SPY da chiusura a chiusura degli stessi giorni.
11. **Ordine dei lavori**: scarico delle sole barre al minuto 9:35-9:36 e 15:55-15:56 per i titoli dell'universo → `risultati/costi_minuto.csv` PRIMA di ogni rendimento; poi barre da 5 minuti (giornata intera per i titoli dell'universo del mese, primi 15 minuti per i giorni di sola storia).
12. Non ho potuto verificare con `git log` che REGOLE.md sia proprio `ae91471` (storia di git vietata dal brief); `git status` su `prova_124` non mostra modifiche alle regole.

## Domande
Chiudi 1-4 (consiglio: le proposte sopra). Il resto lo eseguo come scritto. Dimmi di proseguire.
