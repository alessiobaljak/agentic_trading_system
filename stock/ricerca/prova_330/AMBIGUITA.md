# Prova 330: letture delle regole, scritte il 1° gennaio 2027 alle 07:28 (ora universale), prima di ogni rendimento

## Letture scelte (la più ovvia)
1. **Società**: una sola serie per società e giorno (la più scambiata), quando il legame dà la società; le altre classi non contano. Le estere quotate a New York restano (sono società). Fondi esclusi per nome (elenco della prova 329) più BNO, FNDF, OIL, SPTS, UNG, USL, WEAT, PCI (usciti dalla borsa, senza nome nell'elenco). Titoli di prova della borsa tolti.
2. **Le 500**: prima i filtri (chiusura grezza di t fra 5 e 250 $, almeno 65 barre della serie), poi le 500 con il controvalore mediano di 20 barre più alto. Per la terza versione i posti 501-1500 della stessa classifica.
3. **Finestre**: «5 giorni», «60 giorni», «5 giorni di tenuta» si contano sulle barre della serie per il segnale e sui giorni di borsa per la tenuta. Movimento = chiusura corretta di t su quella di 5 barre prima.
4. **Grandezza**: servono almeno 4 dei 5 giorni recenti e 48 dei 60 precedenti con il numero di scambi, e i prezzi scaricati devono tornare con la serie (chiusura entro 1%, controvalore entro 5%).
5. **Quinti e terzi**: quinto = un quinto dei titoli del giorno, ordinati per movimento. Il terzo si prende dentro il quinto, fra chi ha la grandezza; i 4 con la grandezza più bassa stanno per forza nel terzo. Seconda versione: 2 scesi e 2 saliti «folla» come sopra, più 2 saliti comprati e 2 scesi venduti con la grandezza più alta.
6. **Entrata e uscita**: segnale alla chiusura di t, entrata all'asta d'apertura di t+1 (giorno 1), uscita all'asta di chiusura del quinto giorno di borsa contando t+1. Quindi cinque quinti aperti.
7. **Quote**: quote intere per comprati e venduti (gli ordini d'asta non ammettono frazioni): 5% del conto a titolo, numero = parte intera di 5% del conto alla chiusura di t diviso la chiusura grezza di t. Nessun rimpiazzo se un titolo si salta.
8. **Tetto del 200%**: se all'apertura le posizioni già aperte (alla chiusura di t) più il quinto nuovo superano il 200% del conto, il quinto nuovo si riduce in proporzione (regola del conto, `stock/README.md`).
9. **Ribilanciamento mensile**: le posizioni durano 5 giorni, quindi le due gambe tornano al peso scritto ogni settimana; non serve altro.
10. **Vendita saltata (regola SEC 201)**: se la chiusura corretta di t è almeno il 10% sotto quella del giorno prima.
11. **Prezzi**: asta ufficiale riportata sulla serie corretta; se l'asta manca o dista oltre il 5% dalla barra grezza, vale l'apertura o la chiusura della barra. Titolo senza barra il giorno d'entrata: non si apre. Senza barra dopo (sospeso, uscito dalla borsa): vale l'ultimo prezzo.
12. **Prestito**: sul valore di chiusura di ogni notte, giorni di calendario su 360. **Dividendi**: dentro i prezzi corretti (il comprato li incassa, il venduto li paga).
13. **Contanti**: il conto non riceve interessi (Alpaca non li paga); l'esame li sottrae comunque, come è scritto. Accanto, come informazione, la versione con gli interessi.
14. **Discesa non peggiore**: discesa più grande della strategia non più profonda di quella dello SPY (rendimento totale, Yahoo) negli stessi giorni.
15. **Due probabilità**: battere lo SPY con lo Sharpe (`confronto_spy`) e la serie differenza con lo sconto per 3 versioni.
16. **Segnale rimescolato**: seme 330; ogni giorno la grandezza si permuta fra i titoli dell'universo che la hanno; passa il giro con più guadagno annuo dello SPY e discesa non peggiore.
17. **«La stessa V1 senza il filtro della grandezza»**: comprati i 4 scesi di più, venduti i 4 saliti di più. Solo informazione, non è una versione. La scelta a caso dentro il quinto è quello che misura il segnale rimescolato.

## Dove sta ciascun costo (`stock/README.md`)
| Costo | Dove nel calcolo (`conto.py`) |
|---|---|
| Commissione 0 | niente |
| Tassa SEC 20,60 $ per milione venduto | su ogni vendita (entrata dei venduti, uscita dei comprati) |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ | su ogni vendita |
| 0,0043 $ per azione per lato (aste) | entrata e uscita |
| Scarto nelle aste 0 | accanto, solo informazione, 0,05% per lato |
| Prestito 3% l'anno sui venduti | ogni notte; accanto 0% e 15%, e senza i titoli oggi non facili |
| Dividendi | prezzi corretti di Alpaca |
| Debito 6,75% sui comprati oltre il 100% del conto (il ricavato dei corti non lo riduce) | ogni notte |
| Margine (25% comprati, 30% e almeno 5 $ a quota sui venduti) | controllato ogni giorno, contati i giorni sotto il minimo |
| Tetto del 200% | lettura 8 |
| Adesione a operazioni volontarie 100 $ | nessuna adesione: le posizioni durano 5 giorni e non si aderisce a niente |
