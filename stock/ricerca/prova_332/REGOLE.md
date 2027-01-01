# Prova 332: il richiamo dei titoli prestati prima dello stacco della cedola

Scritta il 1° gennaio 2027 da strategy-scout-azioni, prima di ogni calcolo. Nessun rendimento dell'idea è stato guardato.

## Perché dovrebbe funzionare
Chi presta un titolo e il titolo stacca la cedola riceve un «pagamento sostitutivo», tassato come reddito ordinario e non come dividendo (tassato meno). Molti prestatori richiamano quindi le azioni
prima della data di registrazione. Chi le aveva vendute allo scoperto, se non trova un altro prestito, deve ricomprarle: è un compratore obbligato, in una finestra di calendario nota in anticipo. Dove il
prestito è già scarso il prezzo sale; passata la data i titoli tornano in prestito e il prezzo scende.

Fonte: J. Blocher, A. Reed, E. Van Wesep, «Connecting two markets: an equilibrium framework for shorts, longs, and stock loans», Journal of Financial Economics 108, 2013, 302-322: nei titoli difficili da
prestare il prezzo sale dell'1,1% attorno allo stacco e poi torna indietro; in quelli facili quasi niente (riassunto: https://kenaninstitute.unc.edu/?p=2984). Il testo intero non è stato letto: la finestra
di giorni qui sotto è scelta da noi sulla meccanica del regolamento, non copiata dallo studio.

Parenti nel registro (solo nomi): 296 (notte dello stacco, tutte le società), 159 e 185 (giorno del pagamento), 15 (mese del dividendo), 280 e 281 (mancate consegne, vendute allo scoperto).
Domanda diversa: **solo i titoli difficili da prestare, nei giorni PRIMA dello stacco, comprati**.

## Dati
* Cedole: operazioni societarie di Alpaca (`/v1/corporate-actions`, `cash_dividend`: data di stacco, data di registrazione, importo, segno di cedola straordinaria). Dal 2016.
* Difficoltà di prestito: le mancate consegne della SEC, due file al mese dal 2004, gratuiti (controllato il 1° gennaio 2027: il file della prima metà di gennaio 2016 risponde, 1,2 MB, su
  `sec.gov/files/data/frequently-requested-foia-document-fails-deliver-data/cnsfails201601a.zip`; i più recenti stanno sotto `sec.gov/files/data/fails-deliver-data/`).
* Prezzi e società: `barre_tutte.parquet` e `legame_tutte.parquet` con `correggi()`; barre a volume zero buttate; titoli di prova della borsa tolti.
* **Primo controllo del ricercatore, prima di ogni rendimento**: le due fonti coprono 2016-2024 (file mancanti, cedole senza data di registrazione, anche di società uscite). Se per un anno intero mancano,
  o se i casi che passano il filtro sono meno di 100 l'anno, si ferma e lo scrive.

## Universo
Azioni ordinarie di società americane in `barre_tutte`, prezzo non corretto almeno 5 $ e mediana a 20 sedute dei dollari scambiati almeno 1 milione (al momento della decisione).
Fuori: fondi di ogni tipo, società immobiliari quotate (codice SEC 6798), società di credito alle imprese, società di persone quotate (le loro cedole non hanno il vantaggio fiscale, quindi manca il motivo del
richiamo), società estere e ricevute di deposito. Restano solo cedole **in contanti, ordinarie** (non straordinarie), di società con almeno 3 cedole pagate nei 400 giorni precedenti.

## Segnale (noto alla chiusura di X-6, X = giorno di stacco)
La borsa vuole almeno 10 giorni di preavviso sulla data di registrazione (NYSE, manuale delle quotate, 204.12; Nasdaq, 5250(e)): X si conosce a X-6. Il ricercatore lo scrive in `AMBIGUITA.md` se trova
fonti diverse; la data di annuncio non è nei dati di Alpaca.
* Difficoltà = media dei saldi giornalieri di mancate consegne dell'ultimo file SEC **già pubblicato** (giorni senza riga = zero), divisa per la media a 20 sedute delle azioni scambiate. Prima metà del mese
  m: usabile dal primo giorno del mese m+1. Seconda metà: dal 16 del mese m+1.
* L'abbinamento per simbolo si controlla col prezzo scritto nel file.
* Il caso entra se la difficoltà del titolo è nel **10% più alto di tutto l'universo** di quel giorno, ed è maggiore di zero.

## Entrata, uscita, quote
* Comprato all'asta di chiusura di **X-5**, venduto all'asta di chiusura di **X-1** (4 sedute, ultimo giorno col diritto alla cedola: niente cedola, niente salto). La regola si adatta da sola al cambio del
  regolamento (3 giorni fino a settembre 2017, 2 fino a maggio 2024, poi 1).
* 10 posti da **9,5%** del conto. Se ci sono più casi che posti liberi, prima la difficoltà più alta. Una sola posizione per società.
* Copertura: **IWM venduto allo scoperto** per lo stesso valore dei titoli tenuti, riportato al valore ogni chiusura. Il resto del conto in contanti con interessi.
* Spese: 0,05% per lato sui titoli (più prudente dello zero delle aste, perché sono titoli tirati), 0,02% su IWM, 0,0043 $ per azione per lato, tasse SEC e FINRA, prestito IWM 3%, margine di `README.md`.
* Conto di 10.000 $: 950 $ per posizione, frazioni ammesse sul lato comprato; l'IWM a quote intere (si scrive quanto resta scoperto).

## Versioni (3, la prima è fissata)
1. **V1 (fissata)**: come sopra, da X-5 a X-1, primo 10%.
2. V2: da X-10 a X-1 (il richiamo comincia prima).
3. V3: da X-5 a X-1, primo 20% (più casi, titoli meno tirati).

Controlli informativi, non sono versioni e non possono passare: la stessa V1 sulla metà con meno mancate consegne, e sulle società immobiliari e di credito con mancate consegne alte. Se lo studio ha
ragione, tutti e due stanno vicino a zero.

## Il conto a mente
Stima, non contata: 1.500-2.500 società pagano la cedola ogni trimestre; il 10% più tirato dà circa 500-700 casi l'anno, circa 10 posti sempre pieni. 600 casi × 9,5% × 0,40% netto = circa 23 punti l'anno,
più gli interessi. Con un effetto di 0,2% netto per caso si scende a circa 11: pari con lo SPY. Lo studio parla di 1,1% lordo.
**Anni in cui la borsa scende**: la borsa è coperta con l'IWM; il guadagno viene dal richiamo di ogni titolo, che c'è anche in quegli anni. Rischio: i titoli tirati scendono più dell'IWM nei crolli.

## Lettura, scritta prima
Tutte e due, sulla V1, 2016-2024:
1. **criterio del proprietario**: più dello SPY degli stessi giorni (rendimento totale da Yahoo) con discesa peggiore non superiore; le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py`
   con `contanti=`, `sharpe_versioni=` e `n_versioni=3`);
2. **segnale rimescolato**: 100 giri in cui, a parità di giorno e di numero di casi, i titoli si pescano a caso fra **tutte** le cedole dell'universo: il criterio passa al massimo in 5.

**Esame intero, obbligatorio** (`ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita (oltre gli interessi sui contanti), t robusto almeno 3, probabilità almeno 0,80.
Si riporta anche il conto con giorni efficaci mai sopra i veri e gli anni composti.

**2025-2026** (solo se passa e il revisore dice PASS): stesso codice; passa se rende più dello SPY degli stessi giorni con discesa non superiore.

## Cosa la farebbe fallire
L'effetto esiste solo in pochi casi molto tirati (e le mancate consegne li scelgono male); i fondi prestatori oggi richiamano meno; gli altri comprano prima e il balzo è già avvenuto a X-5; i titoli
tirati scendono in media più dell'IWM e mangiano il balzo.

## Nota della sessione (1° gennaio 2027, prima di ogni rendimento)
Il ricercatore si è fermato al primo controllo senza calcolare nessun rendimento. Scelte fatte guardando solo i dati disponibili e il numero dei casi:
1. **Data di registrazione**: Alpaca non la dà prima del 2019-2020 e nessun conto di questa prova la usa. Si usa la data di stacco, sia per il controllo sia per contare le «3 cedole nei 400 giorni precedenti».
2. **2016**: le cedole di Alpaca cominciano il 4 gennaio 2016, quindi la regola delle 3 cedole si può applicare solo più avanti nell'anno. Le regole restano com'erano: niente cedole prese da altre fonti. Il conto, l'esame e lo SPY di confronto partono
   dal giorno della **prima operazione possibile** del 2016, e quel pezzo di 2016 conta come gli altri anni, anche per «nessun anno in perdita». Il minimo di 100 casi vale dal 2017.
3. **V2**: a X-10 lo stacco può non essere ancora noto. Si calcola lo stesso e conta fra le tre versioni, ma **non può passare**: è solo un'informazione.
4. **Frazionamenti**: se fra il periodo del file delle mancate consegne e il giorno della decisione il titolo ha avuto un frazionamento (il rapporto fra prezzo corretto e non corretto cambia di oltre il 10%), il caso si salta.
5. **Società di credito alle imprese**: basta l'elenco SEC del 2024 già usato, più i nomi che si riconoscono da soli; quello che può restare dentro si scrive fra le cose non verificate.
6. Prima dei rendimenti si controllano a mano 30 legami fra mancate consegne e titolo (prezzo del file contro chiusura non corretta): se più di 3 sono sbagliati ci si ferma.
