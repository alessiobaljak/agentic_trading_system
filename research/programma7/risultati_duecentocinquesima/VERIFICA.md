# Verifica della prova 205 (modalita' verifica, 12 dicembre 2026)

Regole committate (06d5b5b, f4caa14). Serie di F5 (186, colonna `netto`, 208 lunedi' dal 4 gennaio 2021 al 23 dicembre 2024) presente. Nessuna ambiguita' cambia i numeri decisivi. Letture scelte:
1. Quota di Bitcoin: dal lunedi' d (apertura) all'apertura del lunedi' d+7 (rendimento apertura-apertura del pannello, come le altre prove); funding vero dei 7 giorni d..d+6 sul valore tenuto (valore che deriva col prezzo); lunga paga il funding positivo.
2. Costi: 0,05% + 0,01% a ogni apertura e a ogni chiusura. Posizione tenuta di continuo da una settimana all'altra (nessun ordine fra due settimane lunghe consecutive). A: un'apertura nella prima settimana e una chiusura nell'ultima. B: apertura nella settimana in cui si passa da contanti a lunga, chiusura nell'ultima settimana lunga prima dei contanti (e nell'ultima settimana se ancora lunga). Se invece si chiudesse e riaprisse ogni lunedi', il costo aumenterebbe di 0,12% per ogni settimana lunga (non e' la lettura scelta; dato accanto nei risultati).
3. Interruttore: chiusura della domenica d-1 sopra la media semplice delle chiusure giornaliere d-100 .. d-1 (100 valori); settimana in contanti = 0 (nessun interesse).
4. Movimento di Bitcoin per i gruppi +5% / -5%: chiusura d+6 su chiusura d-1, come nella 204.
5. Miscela = 0,8*F5 + 0,2*quota (quota = 0 in contanti); sensibilita' 0,9/0,1 e 0,65/0,35.
6. Condizione 6 («senza la settimana migliore della quota»): tolgo dalla serie sia della miscela sia di F5 la settimana col rendimento netto piu' alto della quota (di quella variante); la miscela resta sopra F5 se il suo Sharpe e' strettamente maggiore (non serve +0,10).
7. Condizione 4: rendimento composto l'anno = (1+composto)^(52/208)-1; condizione 3: guadagno medio nelle settimane con Bitcoin sopra +5% (gruppo della lettura 4); condizione 2: discesa massima della miscela >= (meno profonda o uguale) a quella di F5.
8. Esame: `asticella.esame` come nella 204, serie «205 A», «205 B», mazzo tagliato al 2024.
