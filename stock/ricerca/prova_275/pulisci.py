"""Prova 275: cancella i file grezzi dei brevetti (si rifanno con scarica.py, con controllo md5). Solo dentro dati/p275."""
from pathlib import Path

G = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p275")


def main():
    for f in G.glob("*.tsv.zip"):
        f.unlink()
    print({f.name: round(f.stat().st_size / 1e6) for f in sorted(G.iterdir())}, "MB in tutto", round(sum(f.stat().st_size for f in G.iterdir()) / 1e6))


if __name__ == "__main__":
    main()
