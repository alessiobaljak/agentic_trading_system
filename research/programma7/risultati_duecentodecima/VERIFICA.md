# Verifica della prova 210 (12 dicembre 2026, modalità verifica, prima del calcolo)

Regole committate: 18102d2. Nessuna ambiguità cambia i numeri in modo sostanziale; le letture scelte (fissate prima di guardare i rendimenti):

1. **Universo del lunedì**: le monete di `ps["U"]` con 90 chiusure valide negli ultimi 90 giorni, volatilità a 30 giorni valida e positiva, funding a 7 giorni valido (come la 207).
2. **«Il 40% più alto»**: rango percentile della forza (rendimento composto 28 giorni = C[dom]/C[dom-28]-1) sopra 0,60 (come la 207 con il 20% cambiato in 40%). Nessuna banda: ogni lunedì si rifà da zero.
3. **«La metà con il funding più basso»**: funding a 7 giorni (somma dei 7 giorni; l'ordine è lo stesso della media «per giorno») minore o uguale alla mediana dei forti; con numero dispari include la moneta di mezzo e i pari merito (nessun ordine arbitrario fra simboli). Cambia al più una moneta per settimana.
4. **Lista corta**: meno di 8 monete in lista = contanti quella settimana (anche in B).
5. **Tetto 25%** dopo la normalizzazione a 100% come la 207 (con almeno 8 monete l'esposizione resta 100%).
6. **Cancello 0, punto (2)**: la «correlazione per rango del segnale (forza meno funding)» = rango della forza meno rango del funding (percentili sull'universo del lunedì), correlato per rango con -funding a 7 giorni (segnale di F5); media sui lunedì in mercato di A. Quote nel lungo/nel venduto di F5 = pesi di F5 come nella 207 (banda 20%/40%). Soglie come scritte.
7. **Cancello 0, punti (3) e (4)**: correlazione di Pearson delle serie nette settimanali di A e di B con 207 A e con 184 A (stesse settimane). Se sopra 0,85 si scrive; calcolo comunque tutto (non cambia nulla) e metto in evidenza il test a mercato fermo.
8. **Condizione 6 (mercato fermo)**: m = media su tutte le settimane dello sviluppo di (rendimento della settimana di BTCUSDT − funding della settimana di BTCUSDT) dalle stesse matrici R e F del motore (stesso periodo e stesse settimane delle serie); pos = somma dei pesi della settimana; serie = netto − pos·m; media > 0 e t robusto `asticella._robusto` (Newey e West 4 ritardi, settimane efficaci) ≥ 2. Per B in più, descrittivo, la stessa serie nelle settimane con chiusura di BTC sotto la media dei 100 giorni (R = 0).
9. **Condizione 8**: «tolto il funding della moneta» = Sharpe di (netto + funding) = lordo − spese, di TS e di 207 A sulle stesse settimane (dal conto_A della 207, solo le colonne lordo, spese, funding); TS «non più bassa» = Sharpe ≥. Faccio A contro 207 A e B contro 207 A; riporto anche il confronto col funding.
10. **Condizione 7**: tolta la settimana migliore di TS (stessa settimana tolta anche da F5) la miscela 75/25 ha Sharpe sopra F5 senza quella settimana (come la 207).
11. **Condizione 5**: correlazione di TS con F5 sotto 0,3 (la «più negativa» si scrive). La condizione sul 184 A (0,85) è nel cancello 0.
12. **Condizione 2**: discesa più grande della miscela non più profonda di quella di F5 (>=).
13. **Condizione 1/3/4**: come scritte (Sharpe su 52 settimane; guadagno medio con Bitcoin sopra +5% = Bitcoin da chiusura della domenica prima a chiusura della domenica dopo, come la 207).
14. Esame `asticella.esame` sulla serie di TS da sola e sulla miscela, come la 207; accanto la parte `corretto_famiglie`.
15. «Sviluppo dal primo lunedì con 90 giorni di storia»: stessa partenza `se.INIZIO` della 207 (e di F5); il vincolo dei 100 giorni per R fa saltare solo settimane prima del 2021.
16. Il conto è con il motore della 174 (`centosettantaquattresima.conta`, spese a limite poi a mercato), come la 207.

Esito: eseguibile senza interpretazioni che cambino i numeri; passo al calcolo.
