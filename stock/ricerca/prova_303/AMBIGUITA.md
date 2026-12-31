# Prova 303: letture chiuse prima di ogni rendimento

Scritte il 31 dicembre 2026 (ora nel registro di sistema: la riga `ORA` qui sotto è messa dal comando `date` prima dello scarico). Nessun rendimento calcolato quando sono state scritte.

## Letture
1. **Inizio**. I prezzi partono dal 2015-01-01 (regole: «il 2015 solo per il primo ordine»). Il primo ordine è possibile alla prima chiusura con 252 rendimenti giornalieri (inizio gennaio 2016): da quella chiusura partono insieme il conto e lo SPY. Il conto resta in contanti fino alla prima entrata.
2. **Fine**. La gamba A di dicembre 2024 uscirebbe a gennaio 2025 (periodo chiuso): non si apre.
3. **Ordine dei settori**. Rendimento totale = prodotto dei 252 rendimenti giornalieri con dividendi. Gamba C: dati fino a D−11. Gamba A: dati fino a D−1. Gamba B: **stesso ordine della gamba A** appena chiusa (il titolo della prova: il primo giorno si segue, i due dopo si va contro), non ricalcolato. Pari merito: ordine alfabetico.
4. **Calendario**: le sedute sono quelle vere di borsa (serie di SPY). D−n si conta dall'ultima seduta del mese.
5. **Quote**. A ogni entrata ogni posizione lunga vale un terzo del conto (V2: tre lunghi da un terzo e SPY corto pari al 100%); nessun ribilanciamento dentro la gamba. Corti a quote intere per difetto sul prezzo vero (non corretto) della chiusura di entrata; i lunghi restano al 100% anche se i corti sono un poco meno (la copertura vera è riportata). Alla chiusura di T si scambia solo la differenza fra le posizioni della gamba A e della gamba B.
6. **Prezzo vero**: chiusura non corretta di Alpaca (Yahoo corregge i frazionamenti fatti anche dopo il 2024): serve solo per quote intere e spese per azione. I rendimenti sono quelli di Yahoo con dividendi.
7. **Segnale rimescolato**: un ordine a caso per ogni mese di calendario m, usato per la gamba C di m, la gamba A alla fine di m e la gamba B all'inizio di m+1. 100 giri, seme 303. Si conta quante volte passa il criterio 1.
8. **Criterio 1**: rendimento composto l'anno maggiore di quello dello SPY (con dividendi, senza spese) e discesa massima sulle chiusure non peggiore.
9. **Le due probabilità**: (a) `probabilita_di_battere_lo_spy` di `esame.py` (Sharpe oltre i contanti sopra quello dello SPY); (b) la serie differenza (conto meno SPY) in `esame.py`, con lo sconto per le 3 versioni e gli Sharpe delle 3 serie differenza.
10. **Anni e giorni**: il 2016 è giudicato dai giorni disponibili. Anni composti = `per_anno_composto` di `esame.py` (oltre gli interessi).
11. **Informazione, fuori dall'esame**: prestito zero; corti con le frazioni. Sono registrati in `varianti.csv` come «informazione», non sono versioni.

## Dove sta ogni costo di `stock/README.md` (file `prova.py`, funzione `conto`)
| Costo | Dove |
|---|---|
| Commissione Alpaca 0 | nessuna voce |
| Tassa SEC 20,60 $ per milione venduto | `spese`, sulle vendite (anche allo scoperto) |
| Tassa FINRA 0,000166 $ per azione venduta, massimo 8,30 $ per ordine | `spese` |
| Aste: 0,0043 $ per azione per lato, scarto 0 | `spese`; tutti gli scambi sono all'asta di chiusura |
| Scarto fuori dalle aste | non si usa (solo aste) |
| Prestito dei corti 3% l'anno (giorni di calendario su 360) | `interessi` sul valore dei corti della sera |
| Dividendi (incassati dai lunghi, pagati dai corti) | dentro i rendimenti totali di Yahoo |
| Adesione a operazioni volontarie 100 $ | non capita sui fondi |
| Debito 6,75% su 360 giorni sui lunghi oltre il 100% del conto, non ridotto dal ricavato dei corti | `interessi` |
| Margine dei corti e chiusura forzata (lunghi fondi 30%; corti il più alto fra 5 $ a quota e 30%) | controllo a ogni chiusura; sotto il minimo si chiude tutto |
| Contanti | tasso di `contanti.py` sulla parte del conto non comprata (il ricavato dei corti non rende) |
| Corti sulle società e prestabilità | non riguarda i dieci fondi |

ORA letture chiuse (UTC) 2026-12-31 15.22.28
