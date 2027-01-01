# Prova 352: ambiguità chiuse prima di ogni rendimento

Chiuse il 1 gennaio 2027 alle 20:01 (ora universale), senza avere calcolato nessun rendimento.

## Letture scelte
1. Testo: come nel conteggio del 2022 (`dati/p352/tmp/conta.py`): primo documento, etichette tolte, dalla prima «Item 1.02», poi taglio a «SIGNATURE» e primi 1.500 caratteri. Espressioni e ordine dei passi presi dal file `regola.py` (lette da lì, non ricopiate).
2. Prezzo e scambi: ultima seduta prima del giorno (in ora universale) del deposito, entro 7 giorni, come nel conteggio del 2022. Barre a volume zero tolte. Con più serie vale quella più scambiata. Servono almeno 15 sedute su 20 per la mediana: i primi casi possibili sono di fine gennaio 2016.
3. S0: prima seduta la cui chiusura (16:00 di New York) viene dopo l'ora di accettazione. Le mezze giornate non sono trattate a parte.
4. Una volta ogni 60 sedute: per società (numero della SEC), fra i casi che passano la lettura; vale il nuovo se il suo S0 dista almeno 60 sedute dall'ultimo contato.
5. Divieto dopo un calo forte: si guarda il minimo della seduta prima dell'entrata contro la chiusura ancora precedente (la regola vera scatta in giornata). Minimo dalle barre giornaliere non corrette di Alpaca. Si rimanda al massimo 5 volte.
6. Uscita: chiusura della seduta di entrata più 60 (più 20, più 120). Serie finita prima: ultima chiusura. Fine dati 31 dicembre 2024: le posizioni ancora aperte si chiudono lì.
7. Manca la barra del giorno di entrata: caso saltato e contato.
8. Quote: intere, numero deciso con la chiusura della seduta prima (10% del conto di quella chiusura), eseguite all'apertura. Stessa somma di IWM, quote intere. Più casi lo stesso giorno: in ordine di ora di accettazione.
9. Al massimo 10 casi aperti e comprato più venduto non oltre il 200% quando si apre: se non ci sta, il caso si salta.
10. Fine mese (chiusura dell'ultima seduta): ogni vendita torna al 10% del conto e l'IWM alla stessa somma.
11. Contanti fermi e ricavato delle vendite: nessun interesse nel conto che decide (come il conto vero di base; nessun interesse è scritto fra i costi). Accanto, solo come informazione, interesse dei buoni del Tesoro sui contanti liberi (conto meno IWM comprato).
12. Rimescolato: stessa data di ogni caso eseguibile, società presa a caso fra quelle dell'universo di quel giorno, con lo stesso codice di settore farmaceutico quando il caso ce l'ha; 100 giri, seme fisso.

## Dove sta ogni costo (nel motore della prova)
- Commissione 0. Tassa SEC 20,60 $ per milione sulle vendite; tassa FINRA 0,000166 $ per azione venduta (al massimo 8,30 $); registro 0,000003 $ per azione; asta 0,0043 $ per azione per lato.
- Scarto 0,05% per lato sul titolo (anche in asta), 0,02% sull'IWM, anche nei ribilanciamenti.
- Prestito 3% l'anno su 360 giorni sul valore vero della vendita (accanto: zero, 15%, senza i non facili).
- Dividendi: dentro i prezzi corretti (chi è venduto li paga, l'IWM li incassa).
- Debito 6,75% su 360 giorni sui comprati oltre il 100% del conto.
- Margine: ogni chiusura; vendite sotto 5 $ il più alto fra 2,50 $ a quota e 100%, da 5 $ il più alto fra 5 $ a quota e 30%; IWM 30%; sotto il minimo si chiude tutto a quella chiusura; il conto non va sotto zero.
- Adesioni a operazioni volontarie: non previste (una vendita allo scoperto non aderisce).

## Dati dichiarati
- 902 società del legame (su 7.636) non sono nel file dei depositi: i loro comunicati mancano.
- Apertura e chiusura delle barre giornaliere non sono esattamente i prezzi d'asta.
