# Prova 349: ambiguità chiuse prima di ogni rendimento

Scritte il 1° gennaio 2027 alle 15:06 (ora universale). Nessun rendimento calcolato a questo momento.

## Letture scelte (la più ovvia)
1. **Cedola dal 4,5% in su**: compare solo nel conteggio del 2019, non nella sezione «Universo». Vale l'universo: nessuna soglia di cedola. Il valore di 25 $ lo garantisce la fascia di prezzo 23-27 $.
2. **Soglie alle 15:45** (versione A e C): controvalore = somma prezzo medio per scambi delle barre al minuto del primo giorno fino alle 15:45; fascia 23-27 $ sull'ultimo prezzo entro le 15:45. Senza barre al minuto si usa la barra del giorno e si conta quante volte.
3. **Versione B**: stesso universo della A (soglie del primo giorno, già note al sesto); si compra in chiusura della sesta seduta di borsa contando la prima. Se quel giorno il titolo non scambia, prima chiusura successiva.
4. **Nessuna barra precedente**: Alpaca parte dal 2016, quindi servono moduli 8-A dal 1° gennaio 2016 e prima barra dal 5 gennaio 2016. Barre più vecchie separate da un buco di oltre 30 giorni sono un'altra serie (regola della scheda sui simboli riusati).
5. **Unità del caso**: la serie (simbolo e primo giorno). Un modulo con due serie vale due; due moduli della stessa serie valgono uno.
6. **Simbolo**: si cercano i simboli scritti nei documenti dell'emittente (8-A, FWP, 424B, se serve 8-K) e, per i privilegiati, le forme RADICE.PR e RADICE.PRA-PRZ; un candidato vale solo se ha la prima barra da 7 giorni prima a 45 dopo il modulo, nessuna barra precedente e non è il titolo ordinario.
7. **Almeno 3 sedute**: le sedute dopo quella di entrata fino all'ultima del mese, comprese.
8. **Uscita senza scambi quel giorno** (titolo sparito, rimborsato o fermo): ultima chiusura disponibile.
9. **Ribilancio**: nei giorni in cui entra o esce almeno una serie tutte le serie aperte vanno al peso min(1/8, 1/numero) del conto, in quote intere; la copertura PFF va al valore delle serie. Gli altri giorni niente, salvo a fine mese se comprato più venduto supera il 200%.
10. **Quote intere**: calcolate sul conto alla chiusura precedente e sul prezzo noto prima dell'ordine (15:45 per la serie nuova, chiusura precedente per le altre).
11. **Prezzi**: aste di chiusura di Alpaca (grezze); dove l'asta manca (titoli sottili) la chiusura della barra del giorno, e si conta. Valore di ogni giorno: chiusura della barra; barre a volume zero buttate.
12. **Versione C**: serie al massimo al 100% del conto (stesso peso della A), SPY al 100% ribilanciato nei giorni di entrata e uscita e a fine mese; prezzo e dividendi dello SPY da Yahoo (`dati/SPY.csv`).
13. **Segnale rimescolato**: le serie «da almeno un anno» sono quelle dell'elenco con prima barra di almeno 365 giorni prima, più i privilegiati RADICE.PR* già quotati nella prima settimana del 2016 (servono per il 2016, che nell'elenco non ha serie vecchie), con prezzo allora fra 10 e 35 $. Devono scambiare il giorno di entrata. Stesse date di entrata, stesse uscite, stessi costi, 500 giri, seme 349.
14. **Regola SEC 201 su PFF**: se PFF tocca -10% sulla chiusura prima, quel giorno e il seguente non si aumenta la vendita allo scoperto.
15. **Poche operazioni**: sotto 400 in tutto o 25 in un anno l'esito è «non leggibile per pochi casi»; i numeri si riportano lo stesso.

## Aggiunte fatte durante lo scarico dei dati (fra le 15:06 e le 20:03, tutte prima del primo rendimento)
Questa sezione è stata trascritta dopo il calcolo; le scelte erano già nel codice quando il calcolo è partito.
16. **Unità di privilegiato** delle società di persone («Preferred Units»): sono privilegiati, non le «unità» escluse.
17. **Forme costruite del simbolo**: se i documenti non danno un simbolo buono si provano anche radice del titolo ordinario più una lettera (e radice più «N» più lettera), con prima chiusura più stretta, 23,5-26,5 $. «MHPRD» vale «MH.PRD».
18. **Cambio di nome**: se Alpaca registra che il simbolo nasce da un cambio di nome entro 10 giorni dal primo giorno, la serie non è nuova e si toglie. Un simbolo che è il titolo ordinario di un'altra società si scarta.
19. **Obbligazioni da 1.000 $**: si smette di cercare il simbolo se il modulo elenca tre o più scadenze, o se il documento della stessa cedola parla di tagli da 1.000 $ o più e mai di 25 $.
20. **Fine dei dati**: chi entra a dicembre 2024 con meno di 3 sedute esce il 31 dicembre 2024.

## Dove sta ogni costo della scheda (`stock/README.md`) nel calcolo (`conto.py`)
| Costo | Dove |
|---|---|
| Commissione Alpaca 0 | nessuna voce |
| Tassa SEC 20,60 $ per milione venduto | ogni vendita e vendita allo scoperto |
| Tassa FINRA 0,000166 $ a quota, massimo 8,30 $ | ogni vendita |
| Scarto e slittamento | 0,15% per lato sulle serie, 0,05% su PFF (dalle regole), 0,02% su SPY (scheda) |
| 0,0043 $ a quota per lato nelle aste | ogni ordine |
| Prestito allo scoperto 3% l'anno | PFF, sul valore di ogni giorno, per giorni di calendario su 365 |
| Dividendi | cedole delle serie incassate, di PFF pagate, dello SPY incassate |
| Operazioni volontarie 100 $ | nessuna adesione nella strategia |
| Debito 6,75% su 360 giorni | sui lunghi oltre il 100% del conto (solo C); il ricavato dei corti non lo riduce |
| Interessi sui contanti | buoni del Tesoro di `contanti.py` sulla parte non investita (conto meno lunghi); il ricavato dei corti non rende |
| Margine minimo | controllato ogni giorno (lunghi 25%, fondi 30%, corti sopra 5 $: 30% o 5 $ a quota) |
| Tetto 200% | misurato ogni giorno |
| Quote intere nelle aste | sì, anche per chi compra |
| Lotti interi di 100 | non si fa |
