"""Prova gli indirizzi noti degli elenchi ufficiali di FTSE Russell (solo HEAD, niente file)."""
import datetime as dt, time, requests
UA = {"User-Agent": "Mozilla/5.0 (compatible; ricerca-azioni)"}
basi = ["https://www.lseg.com/content/dam/ftse-russell/en_us/documents/other/", "https://content.ftserussell.com/sites/default/files/"]
nomi = ["ru3000-additions-{}.pdf", "ru2000-additions-{}.pdf", "ru3000_membershiplist_{}.pdf", "ru2000_membershiplist_{}.pdf", "ru3000-membership-{}.pdf", "russell-3000-additions-{}.pdf"]
giorni = {2018: ["20180625", "20180622", "20180608"], 2019: ["20190701", "20190628", "20190607"], 2020: ["20200629", "20200626", "20200605"], 2021: ["20210628", "20210625", "20210604"], 2022: ["20220627", "20220624", "20220603"], 2023: ["20230626", "20230623", "20230519"], 2024: ["20240701", "20240628", "20240531", "20240524"]}
trovati = []
for b in basi:
    for n in nomi[:2] if "lseg" in b else nomi:
        for a, L in giorni.items():
            for g in L:
                r = requests.head(b + n.format(g), headers=UA, timeout=20, allow_redirects=True)
                if r.ok and "pdf" in r.headers.get("content-type", ""): trovati.append(b + n.format(g))
                time.sleep(0.3)
    print(b.split("/")[2], len(trovati))
print("\n".join(trovati[:20]))
