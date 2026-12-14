# Prova 59: verifica delle regole (14 dicembre 2026, PRIMA di calcolare i rendimenti)

Letti: `REGOLE.md` (commit 98897e3 dato dal brief; il log di git per questa cartella e' bloccato dal controllo dell'area, quindi non l'ho verificato io),
`vault.py`, `dati_comuni.py`, `prova_001/esame.py`, `prova_018/conto.py`, la prova 56 come modello di conto, `prova_028/griglia.py` per il numero N.
Dati scaricati con `scarica.py` (Yahoo, 6 fondi, 2.264 giorni ciascuno, stesso calendario dello SPY, nessuna apertura vuota) e controllati in `risultati/controllo_dati.md`
(solo date, conti di righe e salti di prezzo; nessun rendimento della strategia). Nessun valore dopo il 31/12/2024.

Nessuna ambiguita' cambia l'esito in modo ovvio. Le scelte che pesano, tutte letture mie dichiarate:

1. **Il numero N dello sconto.** Le regole dicono N = 4 piu' le varianti della prova 28 sui fondi per paese. Contate con `prova_028/griglia.py` (102 varianti):
   tolgo quelle che non toccano alcun fondo per paese: le 9 su solo SPY (B con `cosa=SPY` 8, E novembre-aprile su SPY 1), le 2 della volatilita' gestita (K, solo SPY),
   le 2 miscele `inverso_volatilita` (SPY, TLT, GLD). Restano **89** (A 16, B 8 sul cesto paesi, C 8, D 12, E 5, F 24, G 8 con il cesto paesi dentro, H 4, I 4).
   **N = 4 + 89 = 93** (ufficiale). Accanto, non ufficiali: N = 106 (tutta la griglia) e N = 85 (senza le 8 miscele G, che hanno il cesto ma anche altre classi).
2. **Orari (punto chiave).** Il segnale della seduta t usa `Open(t)` e `Close(t)` di t e le 60 sedute prima (t escluso). L'ordine e' all'asta di chiusura di t; l'uscita
   all'asta di apertura di t+1. Nessun prezzo posteriore all'ordine: la notte e' `AdjOpen(t+1)/AdjClose(t) - 1`, usata solo per il conto, mai per un segnale.
   Limite dichiarato (come nella prova 18): il segnale usa il `Close(t)` finale, che si conosce solo alla chiusura; in pratica serve leggere il prezzo pochi minuti prima
   (ordine all'asta con limite oltre le 15:50). Differenza ignorata. L'ultimo giorno (31/12/2024) non ha notte (uscita il 2/1/2025, periodo chiuso): non si apre.
3. **Rendimenti con i dividendi.** Notte = `AdjOpen(t+1)/AdjClose(t) - 1` con `AdjOpen = Open * AdjClose / Close` (come `dati_comuni`). Cosi' lo stacco del dividendo non crea
   un salto falso: il dividendo e' di chi tiene alla chiusura di t. Il segnale di giornata `s = Close/Open - 1` e' uguale con prezzi grezzi e corretti (stesso fattore nel giorno).
   Gli stacchi sono elencati in `controllo_dati.md` (9-19 per fondo; EWT ha stacchi grandi nel dicembre 2022 e 2023, 15% e 11%: vero dividendo, pagato o dovuto dal corto).
4. **Beta e deviazione.** `β_i(t)` = pendenza dei minimi quadrati (con intercetta) di `s_i` su `m` sulle 60 sedute `t-60..t-1`; `e = s_i(t) - β m(t)` senza intercetta
   (come scritto); deviazione dei residui `s - β m` sulle stesse 60 sedute, ddof 1. `z = e/deviazione`. Prima seduta con segnale: la 61esima (indice 60).
5. **Capitale e peso.** I pesi sono frazioni del capitale 1. «Mai somma dei pesi lordi sopra 1» letta come somma dei pesi **dei fondi** `Σ|p_i| <= 1`
   (V1, V2, V4 mai sopra 1 per costruzione; V3 0,5); la copertura SPY e' in piu' (piccola: `Σβp`), non conta nel tetto. Se la somma superasse 1, i pesi scalano a 1 (non succede).
   Rendimento = somma dei profitti di notte sul capitale 1; giorni senza posizione = 0.
6. **Copertura.** `h = -Σ β_i(t) p_i` sullo SPY (stessi istanti); `β` calcolato senza il giorno t. Rendimento di notte dello SPY corretto.
7. **Costi.** Fondi: 0,05% per lato su ogni posizione, due scambi al giorno = `2 * 0,0005 * Σ|p_i|`; SPY: `2 * 0,0001 * |h|`; tassa SEC 0,00206% sul valore venduto
   (ogni posizione ha una vendita: il corto all'ingresso, il lungo all'uscita) = `0,0000206 * (Σ|p_i| + |h|)`; prestito 0,3% l'anno sul valore venduto allo scoperto
   (corti sui fondi piu' copertura SPY se `h<0`), per giorni di calendario fra t e t+1 (il venerdi' pesa 3 giorni). Il lordo e' prima di tutti questi costi.
8. **Serie giornaliera.** Il profitto della notte t -> t+1 e' indicato al giorno t+1 (giorno di uscita). Il confronto con lo SPY e' sul rendimento chiusura-chiusura corretto
   dello stesso giorno t+1 (SPY comprato e tenuto sugli stessi giorni). I giorni senza posizione (V2, V3 quasi sempre) contano zero nel conto (Sharpe, t robusto), come nelle prove precedenti.
9. **Esame.** `prova_001/esame.py` (252 giorni, ritardi 20); probabilita' con sconto N = 93 via `conto.sharpe_corretto` con giorni efficaci del t robusto e V = dispersione
   degli Sharpe delle 4 varianti senza quelle con |t| sopra 3 (se ne restano meno di 2 uso tutte e lo scrivo); il numero senza sconto accanto, non ufficiale.
   «Ogni anno solare positivo»: media annua dei rendimenti giornalieri netti > 0. «Batte lo SPY»: probabilita' di battere lo SPY >= 0,80 (nelle regole c'e'
   anche «oppure guadagno per unita' di rischio sopra lo SPY»: riporto le due cose separate; il passo ufficiale lo conto solo con la probabilita', la lettura piu' severa;
   il confronto di Sharpe e' scritto accanto). Variante 4: se un giorno il suo Sharpe e' sopra 3 non e' una vittoria da proporre senza lettura del motivo; la giudico come variante a se'.
10. **Accanto, senza giudicare:** lordo e netto per anno, costo medio al giorno (punti base), beta sullo SPY, risultato per fondo (lordo annuo di ciascun fondo, copertura esclusa),
    2016-2019 contro 2020-2024, rendimento medio nei giorni in cui lo SPY chiude sotto -2% (giorno di uscita; il -2% e' sul rendimento chiusura-chiusura di quello stesso giorno),
    correlazione con la notte dello SPY (la serie della prova 1: la prova 1 non lascia un file di serie, la ricalcolo da `SPY.csv`).
11. **Registro** `risultati/varianti.csv` in sola aggiunta, una riga per variante anche fallita; colonne in `prova.py`.

Nessuna variante nuova proposta in questa fase.
