"""Prova 279: controllo scritto a mano che nessun giorno futuro entri nella stima o nel segnale. Solo dati inventati."""
import numpy as np
import pandas as pd
import calcolo as C


def esempio_stima():
    # sei sedute 0..5; la mattina della seduta 4 si conoscono le aperture fino alla 3: i bersagli chiusi sono 0, 1, 2
    X = np.ones((6, 2)); y = np.array([0.01, 0.02, 0.03, 0.04, 0.05, 0.06])
    assert list(C.righe_di_stima(4, X, y)) == [0, 1, 2]
    assert list(C.righe_di_stima(1, X, y)) == []
    X[1] = np.nan
    assert list(C.righe_di_stima(4, X, y)) == [0, 2]


def esempio_file():
    # venerdi' 8, sabato 9, domenica 10 gennaio 2016 -> lunedi' 11; il file di lunedi' 11 -> martedi' 12
    sedute = pd.DatetimeIndex(["2016-01-08", "2016-01-11", "2016-01-12", "2016-01-13"])
    file = pd.to_datetime(["2016-01-08", "2016-01-09", "2016-01-10", "2016-01-11"])
    assert list(C.seduta_di(file, np.array([False] * 4), sedute)) == [1, 1, 1, 2]
    assert list(C.seduta_di(file[3:], np.array([True]), sedute)) == [3]
    modifiche = pd.Series(["2016-01-09T08:02:00Z", "2016-01-10T14:01:00Z", "2016-07-10T08:00:00Z", "2016-01-12T13:59:00Z"])
    assert list(C.in_ritardo(pd.Series(file), modifiche)) == [False, True, True, False]


def esempio_media():
    # 40 file con tono US = numero del file: la media tolta usa solo i 30 file prima del gruppo
    date = pd.date_range("2016-01-04", periods=40)
    letti = pd.DataFrame({"data": date, "ritardo": False})
    for p in C.PAESI:
        for s, n in (("s", "n"), ("se", "ne")):
            letti[f"{s}_{p}"] = np.arange(40.0); letti[f"{n}_{p}"] = 1
    sedute = pd.date_range("2016-01-05", periods=40)
    X, _ = C.variabili(letti, sedute)
    assert np.isnan(X["US_tutte"].iloc[29]) and abs(X["US_tutte"].iloc[35] - (35 - np.arange(5, 35).mean())) < 1e-12
    letti.loc[36:, [f"s_{p}" for p in C.PAESI]] = 999.0
    X2, _ = C.variabili(letti, sedute)
    assert np.array_equal(X.iloc[:36].to_numpy(), X2.iloc[:36].to_numpy(), equal_nan=True)


def futuro_cambiato():
    # cambiando tutto cio' che la mattina di K non si conosce, le previsioni fino alla seduta K restano identiche
    g = np.random.default_rng(0)
    X = g.normal(size=(300, 4)); y = g.normal(0, 0.01, 300)
    primo, K = 100, 180
    a, _ = C.previsioni(X, y, primo, 299, alberi=20, semi=(1,), foglia=5)
    X2, y2 = X.copy(), y.copy()
    X2[K + 1:] = 50.0; y2[K - 1:] = 9.0
    b, _ = C.previsioni(X2, y2, primo, 299, alberi=20, semi=(1,), foglia=5)
    assert np.array_equal(a[primo:K + 1], b[primo:K + 1])
    assert not np.array_equal(a[K + 20:], b[K + 20:])


if __name__ == "__main__":
    esempio_stima(); esempio_file(); esempio_media(); futuro_cambiato()
    print("controllo del futuro: passa (stima, file, media dei 30, futuro cambiato)")
