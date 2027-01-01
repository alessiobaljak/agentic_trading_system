# Prova 327: letture chiuse prima di ogni rendimento

Scritte il 1° gennaio 2027 alle 03:58 (ora universale), a scarico degli avvisi in corso, senza alcun rendimento calcolato.

1. **Avvisi**: indici trimestrali di EDGAR 2016-2024, modulo esattamente «DEF 14A» (non le correzioni «DEFR14A», le aggiunte «DEFA14A», le contese «DEFC14A»). Il giorno di deposito è quello dell'indice. Si legge il primo documento del deposito; il documento non si salva, solo i ritagli attorno alle frasi sull'assemblea.
2. **Assemblee straordinarie**: si salta l'avviso che nelle prime 6.000 lettere parla di «special meeting» e mai di «annual meeting».
3. **Fondi**: fuori le società che nel 2016-2024 hanno depositato «N-CSR» o «N-CSRS» (fondi registrati, anche chiusi) e le serie col nome da fondo, veicolo o ricevuta estera (`NON_AZIONE` di `prova_309/dati.py`).
4. **Universo**: alla chiusura dell'ultima seduta fino al deposito; prezzo grezzo almeno 5 $; media dei dollari scambiati sulle ultime 60 sedute (almeno 40 presenti); le prime 1.500 fra quelle con quel prezzo, una serie per società (la classe più scambiata).
5. **12 mesi**: chiusura corretta di quel giorno su quella di 252 sedute prima (se manca, fino a 5 sedute prima). Terzo peggiore: fino al quantile 1/3 delle società dell'universo di quel giorno che hanno i 12 mesi.
6. **Periodo**: le barre partono dal 4 gennaio 2016, quindi il filtro è calcolabile dal gennaio 2017. La lettura resta sul 2016-2024 come è scritta (2016 senza operazioni: in V1 ci sono solo i contanti, guadagno oltre gli interessi zero, che l'esame conta «non positivo»). Accanto, solo come informazione, il 2017-2024; se l'esito cambia si scrive in cima.
7. **Data dell'assemblea**: la prima data entro 220 lettere dopo «held», «will be conducted», «meeting date», «date and time», «when», «date:» e simili, senza in mezzo «record date», «close of business», «mailed», scadenze (`estrai.py`). Valgono solo quelle 20-70 giorni di calendario dopo il deposito; deve restarne una sola. Data senza anno: non si legge.
8. **Entrata e uscita**: seconda seduta dopo il giorno di deposito, oppure la seduta dell'assemblea meno 40, se più tardi; uscita all'ultima seduta prima del giorno dell'assemblea. Se l'entrata non precede l'uscita il caso si salta. Assemblea nel 2025 (depositi di fine 2024): posizione chiusa al 31 dicembre 2024. Serie che finisce: chiusa all'ultimo prezzo.
9. **Posti**: ogni giorno le entrate in ordine di rendimento a 12 mesi dal peggiore; senza posto libero il caso è perso (non si rimanda). Società già in portafoglio: ignorata.
10. **Quantità**: azioni intere (gli ordini d'asta non ammettono frazioni), anche per IWM; sotto un'azione il caso è perso. Lo SPY della V2 (ordine di giorno, non d'asta) a frazioni.
11. **Tetto 200%**: se la posizione non ci sta si riduce allo spazio rimasto (comprato più venduto = 200% all'apertura); se non resta un'azione si salta.
12. **Ribilanciamento**: prima seduta del mese, ogni titolo al peso scritto (5%; 2,5% in V2), SPY al 100% in V2, IWM al valore dei titoli (non dello SPY). Fra un mese e l'altro IWM si vende per il valore di ogni entrata e si ricompra per la sua parte a ogni uscita.
13. **Vendita allo scoperto dopo un calo forte (regola 201)**: nei giorni in cui IWM ha perso il 10% (minimo contro chiusura prima) e nel giorno dopo, niente vendite nuove di IWM: l'entrata si salta e si conta; il ribilanciamento non aumenta la vendita.
14. **Prezzi d'asta**: entrate e uscite programmate all'asta di chiusura (`prezzo corretto = asta x corretto/grezzo`); se manca o dista oltre il 5% (IWM 2%) dalla chiusura, la chiusura, e si conta. Ribilanciamenti e uscite forzate alla chiusura.
15. **Segnale rimescolato** (200 giri, seme 327): entrata e uscita spostate insieme in avanti di 60-300 giorni di calendario a caso (indietro userebbe notizie del futuro: il titolo è scelto al deposito), stessa durata in sedute, stessa priorità; chiusure giornaliere. I casi spostati oltre il 2024 cadono. Il confronto è con la V1 rifatta a chiusure giornaliere.
16. **Dispersione e versioni**: 2 versioni (V1 fissata, V2), Sharpe oltre i contanti. «Giorni efficaci mai sopra i giorni veri» riportato accanto.

## Dove sta ogni costo di `stock/README.md` (in `conto.py`)
| Costo | Dove |
|---|---|
| Commissione Alpaca 0 | nessuna voce |
| Tassa SEC sulle vendite 20,60 $ per milione, tassa FINRA 0,000166 $ per azione (massimo 8,30 $), registro 0,000003 $ per azione | `spese()` |
| Scarto 0,05% per lato; 0,02% le 100 più scambiate al deposito, SPY e IWM. Applicato **anche nelle aste** (lettura prudente delle regole: il README segna 0); accanto, informazione, zero | `spese()` |
| Commissione d'asta 0,0043 $ per azione per lato | `spese()` |
| Prestito 3% l'anno (360 giorni) sul valore di IWM venduto; accanto 0 e 15% | ciclo giornaliero di `simula()` |
| Dividendi | titoli: prezzo corretto di Alpaca; SPY e IWM: «AdjClose» di Yahoo (chi è venduto paga) |
| Adesioni a operazioni volontarie 100 $ | non si aderisce a nessuna |
| Debito 6,75% (360 giorni) sui comprati oltre il conto, senza sconto del ricavato dei corti | ciclo giornaliero; accanto compensato |
| Margine: lunghi 25% azioni, 30% fondi; IWM venduto il più alto fra 5 $ a quota e 30%; chiusura forzata alla chiusura | fine giornata |
| Interessi sui contanti (buoni a 3 mesi) | su conto meno comprati (il ricavato dei corti non rende) |
| Regola 201 | punto 13 |
| Vendite di titoli difficili | non ci sono: si vende solo IWM; il conto «senza i non facili» non si applica |

## Aggiunta del 1° gennaio 2027, 05:50 (ora universale), ancora senza alcun rendimento
17. **Rettifiche**: la sessione ha completato `rettifiche_sbagliate.csv` (20 giorni in più e il tipo «un giorno solo»). Si usa la versione attuale di elenco e `correggi()`, applicata a tutte le serie di un simbolo (`prezzi()` in `comune.py`). I casi del filtro, calcolati prima con l'elenco vecchio, si rifanno (e si scaricano gli avvisi dei casi nuovi). Nessun rendimento era stato calcolato.

## Aggiunta del 1° gennaio 2027, 06:46 (ora universale), dopo il controllo delle 50 date, ancora senza alcun rendimento
18. **Controllo delle 50 date** (seme 327, lette nel documento): 49 giuste su 50 (soglia 45). L'unica sbagliata (Medtronic 2017) aveva preso la data di spedizione («Commence Mail Date»). Corretto il lettore: «date:» preceduta da «mail», «release», «distribution», «payment», «grant», «effective», «expiration» non è l'assemblea. Cambiano 4 casi su 3.523 (due Medtronic diventano saltati, Medtronic 2023 e Pinnacle West diventano buoni).
