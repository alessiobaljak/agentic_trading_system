# Prova 243 (TG): tutte le combinazioni, ordinate per guadagno con lo stesso rischio di F5

Regole della sessione principale del 17 dicembre 2026, **scritte prima di ogni calcolo della prova**.

## Da dove viene
La prova 240 (tutte le coppie, tutte le terne e la combinazione grande fra 296 strategie: 4,4 milioni di combinazioni) ha ordinato per
Sharpe: in cima sono finite combinazioni quasi ferme, con poche oscillazioni ma con guadagni piccoli (la migliore coppia +13,7% in quattro
anni), e la correzione per tutte le combinazioni ha detto caso (0,512). Il proprietario cerca guadagno (12 dicembre: «strategie come F5
dove ho punti percentuale ogni giorno»). Qui la stessa ricerca si ordina per **guadagno**, con lo **stesso rischio di F5**.

## Tutto come la prova 240, tranne la classifica
Biblioteca, combinazioni (coppie con 50/50, 70/30, 30/70; terne a quote uguali), periodo (2021-2024), ribilancio e consegne sono quelli di
`programma7/DUECENTOQUARANTESIMA.md`, con il codice di `programma7/duecentoquarantesima.py` importato e non modificato dove serve.

## La classifica (fissata prima)
* **Ammesse** solo le combinazioni con la discesa più grande (sulle settimane) **non più profonda di quella di F5 da sola** sullo stesso
  periodo e **nessun anno negativo**.
* Fra le ammesse, si ordina per **rendimento composto annuo** (2021-2024).
* **La combinazione grande**: partendo da F5, si aggiunge ogni volta la strategia che alza di più il rendimento composto annuo della media a
  quote uguali restando ammessa; ci si ferma quando nessuna lo alza di almeno 1 punto l'anno, o a 10 strategie.

## Quando passa
1. **Correzione per tutte le combinazioni** (Reality Check di White, come nella 240: ricampionamento a blocchi di 4 settimane in media, 500
   giri, seme 243): la statistica è la differenza di **rendimento medio settimanale** fra la combinazione e F5; in ogni giro si rifà tutta la
   ricerca, compresa la regola delle ammesse e la combinazione grande. La migliore passa se la probabilità di caso è **sotto 0,05**.
2. **La scelta del 2021-2022 guardata sul 2023-2024**: la migliore coppia, terna e grande scelte con i soli 2021-2022 (stessa classifica),
   sul 2023-2024 contro F5 e contro F5 e G11 metà e metà (prova 239): rendimento composto più alto **e** discesa non più profonda.
3. Per le prime 10 di ogni tipo: la regola delle compagne e l'esame in vigore, solo da mostrare (non contano la scelta fra milioni).
4. **Si può fare davvero?** Come nella 240, strategia per strategia.

## Il periodo chiuso
Non si apre. Per le combinazioni fatte solo di strategie delle prove prima della 184 si scrive anche il 2025-2026, come conferma debole.

## Cosa si consegna
`research/programma7/duecentoquarantatreesima.py`, `RISULTATI_DUECENTOQUARANTATREESIMA.md`, `risultati_duecentoquarantatreesima/` (classifiche
e serie `miscela_*.csv.gz`). A schermo al massimo 20 righe.

## Conto delle prove
Una scelta fra serie già nel conto: la correzione conta tutte le combinazioni calcolate.
