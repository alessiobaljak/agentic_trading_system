"""Solo conteggio dei titoli di notizia Alpaca (Benzinga) con 'raises ... guidance/outlook'. Nessun prezzo, nessun rendimento."""
import re, requests, sys
RX = re.compile(r"\b(raises|raised|boosts|lifts|increases)\b.{0,60}\b(guidance|outlook|forecast)\b|\b(guidance|outlook)\b.{0,30}\b(raised)\b", re.I)
for a, b in [("2016-02-08", "2016-02-13"), ("2018-05-07", "2018-05-12"), ("2021-08-02", "2021-08-07"), ("2024-11-04", "2024-11-09")]:
    tot = hit = pag = 0; tok = None; esempi = []; simb = set()
    while pag < 200:
        p = {"start": a, "end": b, "limit": 50, "include_content": "false"}
        if tok: p["page_token"] = tok
        r = requests.get("https://data.alpaca.markets/v1beta1/news", params=p, timeout=60)
        if r.status_code != 200: print("HTTP", r.status_code); sys.exit(1)
        j = r.json(); pag += 1
        for n in j.get("news", []):
            tot += 1; h = n.get("headline", "")
            if RX.search(h) and len(n.get("symbols", [])) == 1:
                hit += 1; simb.add(n["symbols"][0]); esempi.append(h)
        tok = j.get("next_page_token")
        if not tok: break
    print(a, "notizie", tot, "con rialzo previsioni", hit, "titoli", len(simb), "pagine", pag, "| es.", (esempi[:1] or [""])[0][:90])
