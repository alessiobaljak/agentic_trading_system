# Prova 148: ambiguità chiuse prima del calcolo (22 dicembre 2026)

Scritte dopo il controllo dei dati (`VERIFICA.md`) e **prima** di calcolare qualunque rendimento della strategia.

## Quali eventi
1. «Fondo chiuso registrato»: deposita N-CSR (registrato) ed è di tipo N-2 nell'ultimo N-CEN; se non ha N-CEN (sparito prima del 2018),
   basta aver depositato N-2. Chiedere l'N-CEN a tutti avrebbe tolto i fondi spariti nel 2016-2018.
2. «Primo SC 13D (non le modifiche)»: ogni modulo originale `SC 13D` (dal 18/12/2024 `SCHEDULE 13D`), non solo il primo di sempre del
   fondo; a limitare è la regola «una posizione per fondo ogni 252 giorni» (252 sedute fra un ingresso e il successivo).
3. Classe: contano i 13D sulle quote **comuni**. Esclusi quelli su azioni privilegiate, ARPS, VMTP, VRDP, note (in gran parte banche che
   finanziano il fondo: non sono attivisti e quella classe non è quotata). Titolo illeggibile: dentro. **Lettura alla lettera non
   eseguita**: tenere anche le privilegiate (133 moduli).
4. Attivista: nessun filtro su chi deposita (le regole non lo chiedono): dentro anche fondi pensione o società di gestione.

## Legame e copertura
5. Simbolo, in quest'ordine: CUSIP della copertina nei «fails»; CUSIP di un altro 13D dello stesso fondo; simbolo scritto nell'N-CEN
   confermato dai «fails»; nome nei «fails» dell'anno prima (un solo simbolo). Poi **conferma sul prezzo**: scarto mediano dalla chiusura
   grezza Alpaca entro il 5% (righe da un anno prima a 180 giorni dopo). Senza conferma l'evento resta fuori. Barre con `asof` = data del
   modulo (nomi di allora, simboli riusati).
6. Copertura = eventi legati e confermati / eventi **ammissibili**, cioè tolti i 49 di fondi **mai quotati** (N-CEN senza borsa e senza
   simbolo nei «fails»: fondi a intervalli, classi «I», «Z»). 237/249 = 95,2%. **Alla lettera, con i mai quotati nel denominatore, è
   237/298 = 79,5%, cioè sotto l'80% («non misurabile»).** Scelta: un fondo senza borsa non ha un simbolo da trovare né si può comprare,
   quindi non misura la qualità del legame. La scelta è stata presa sapendo i due numeri di copertura, ma nessun rendimento.

## Regole di scambio
7. Ingresso: apertura rettificata della prima seduta con data successiva a quella di accettazione (anche se accettato prima delle 9:30).
   Senza barra quel giorno l'evento si salta.
8. Uscita: apertura della 126ª seduta dopo l'ingresso (V4: 252ª); giorno senza barra: prima apertura successiva. Se la serie finisce prima
   (fondo sparito): all'ultima chiusura. Ancora aperte il 31/12/2024: valutate alla chiusura.
9. Peso: come la prova 70. A ogni apertura in cui un evento entra o esce, ogni evento aperto ha peso `min(5%, L / n)` del conto e si
   scambiano solo le differenze; fra due eventi i pesi scorrono. L = 50% (V1, V4, V5, V6), 100% (V2, V3: «solo eventi»).
10. SSO (V1, V4, V6) e SPY (V5) tornano al peso (50%, 100%) all'apertura della prima seduta di ogni mese.
11. V2: per ogni evento, coefficienti di SPY e AGG dalla regressione dei rendimenti giornalieri rettificati del fondo sulle 252 sedute
    prima dell'ingresso (almeno 60; se no la media degli eventi precedenti; se non ce ne sono, nessuna copertura). Si vende allo scoperto
    la somma peso × coefficiente, mai sotto zero, aggiornata negli stessi giorni degli eventi.
12. V6: stessi eventi, ingresso 120 sedute prima dell'ingresso della V1, tenuta 126. Guarda nel futuro per costruzione: è solo il
    controllo. Senza barre quel giorno (prima del 2016 o fondo non ancora quotato): saltato.

## Costi e conto
13. Eventi: 0,05% di commissione più 0,10% di scarto **per lato** (lettura prudente). SPY 0,02%, SSO e AGG 0,05%. Tassa SEC 0,00206% sulle
    vendite.
14. Contanti liberi (conto meno i lunghi, se positivo) al tasso di `contanti.py`; il ricavato dei corti non rende. Lunghi oltre il conto:
    6,75% / 360 per giorno di calendario, non ridotto dal ricavato. Corti: prestito 3% / 360; dividendi dentro i prezzi rettificati.
15. Margine a ogni chiusura (25% sui lunghi, 30% sui corti): sotto, si chiude tutto. Lorda oltre 2 volte il conto: ridotta all'apertura dopo.
16. Prezzi: fondi degli eventi da Alpaca (grezzi e «all»); SPY, SSO, AGG da Yahoo rettificato. Serie dal 4/1/2016 al 31/12/2024 per tutte.
17. Passa = `passa_esame_e_confronto` dell'esame. Il criterio del proprietario si scrive accanto.
