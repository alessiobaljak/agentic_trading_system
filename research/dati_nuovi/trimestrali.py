"""I contratti a tre mesi (future con scadenza): Binance in USDT e in moneta (candele a 1 ora per tutti, a 1 minuto per Bitcoin ed Ether in USDT) e, prima che Binance li avesse, Deribit
(candele a 1 giorno e a 1 ora, Bitcoin ed Ether, scadenze 2018-2021). Ogni file di Binance è controllato con l'impronta MD5 dell'archivio.
Uso: python3 trimestrali.py   (riprendibile)"""
import hashlib, json, re, sys
from concurrent.futures import ThreadPoolExecutor
import comune as c

OUT = c.GREZZI / "trimestrali"
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
FILE = "https://data.binance.vision/"
DERIBIT = "https://history.deribit.com/api/v2/public/"
p_s3, p_file, p_der = c.Passo(0.15), c.Passo(0.06), c.Passo(0.4)


def lista(prefisso, delim=False):
    out, segna = [], ""
    while True:
        t = c.prendi(f"{S3}?prefix={prefisso}" + ("&delimiter=/" if delim else "") + (f"&marker={segna}" if segna else ""), p_s3).decode()
        voci = re.findall(r"<CommonPrefixes><Prefix>([^<]+)</Prefix>", t) if delim else re.findall(r"<Key>([^<]+\.zip)</Key>.*?<ETag>&quot;([0-9a-f]+)&quot;</ETag><Size>(\d+)</Size>", t)
        out += voci
        if "<IsTruncated>true" not in t:
            return out
        segna = (re.findall(r"<NextMarker>([^<]+)</NextMarker>", t) or [re.findall(r"<Key>([^<]+)</Key>", t)[-1] if not delim else voci[-1]])[0]


def binance():
    f = OUT / "elenco_binance.json"
    if f.exists():
        el = json.loads(f.read_text())
    else:
        el = []
        for m in ("um", "cm"):
            for pre in lista(f"data/futures/{m}/monthly/klines/", True):
                s = pre.rstrip("/").split("/")[-1]
                if not re.search(r"_\d{6}$", s):
                    continue
                for iv in ("1h", "1m") if (m == "um" and s[:3] in ("BTC", "ETH")) else ("1h",):
                    el += [(m, s, iv, k, e, int(z)) for k, e, z in lista(f"{pre}{iv}/")]
        OUT.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(el))
    print("file", len(el), "MB", round(sum(x[5] for x in el) / 1e6), "contratti", len({(x[0], x[1]) for x in el}), flush=True)

    def uno(x):
        m, s, iv, k, e, z = x
        g = re.search(r"(\d{4}-\d{2})\.zip$", k)[1] + "-01"
        d = OUT / "binance" / c.parte(g) / m / iv / k.split("/")[-1]
        if d.exists() and d.stat().st_size == z:
            return 0
        b = c.prendi(FILE + k, p_file)
        if b is None or hashlib.md5(b).hexdigest() != e:
            return 1
        d.parent.mkdir(parents=True, exist_ok=True)
        d.with_suffix(".tmp").write_bytes(b)
        d.with_suffix(".tmp").replace(d)
        return 0
    with ThreadPoolExecutor(5) as ex:
        print("file di Binance sbagliati o mancanti:", sum(ex.map(uno, el)), flush=True)


def deribit():
    for mon in ("BTC", "ETH"):
        nomi = [x["instrument_name"] for x in c.js(f"{DERIBIT}get_instruments?currency={mon}&kind=future&expired=true", p_der)["result"]]
        nomi = [n for n in nomi if re.search(r"-(\d{1,2})(MAR|JUN|SEP|DEC)(18|19|20|21)$", n)]
        for n in sorted(nomi):
            f = OUT / "deribit" / f"{n}.json"
            if f.exists():
                continue
            r = {}
            for ris in ("1D", "60"):
                t, pezzi = c.ms("2018-01-01"), {"ticks": [], "open": [], "high": [], "low": [], "close": [], "volume": []}
                while t < c.ms("2022-01-01"):
                    fine = min(t + 200 * 86_400_000, c.ms("2022-01-01"))
                    d = c.js(f"{DERIBIT}get_tradingview_chart_data?instrument_name={n}&start_timestamp={t}&end_timestamp={fine}&resolution={ris}", p_der)["result"]
                    for k in pezzi:
                        pezzi[k] += d.get(k, [])
                    t = fine
                r[ris] = pezzi
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps(r))
        print("deribit", mon, len(nomi), flush=True)


if __name__ == "__main__":
    binance()
    deribit()
    print("fine", flush=True)
