// Prova 073: motore (forex/ricerca/prova_073/REGOLE.md, sezioni 3-5; letture in forex/ricerca/prova_073/AMBIGUITA.md).
// Una coppia alla volta, otto operatori. Grandezze in numeri interi di 0,025 unita' (1 unita' = 40).
#include <cmath>
#include <cstdint>
#include <cstring>
#include <vector>

static const double PASSO = 0.00005;                 // passi di al massimo 0,005% dentro il minuto
static const int U15 = 600, U30 = 1200, CAP = 104 * 40;
static const double SOGLIE[4] = {0.0025, 0.005, 0.01, 0.015};

struct Pezzo { double liv, qe, i0, j0, k0; int64_t t0; int s; };
struct Contatore { double fu, fg, fsu, fsg, est, dc, sc; int verso; };
struct Agit { double fu, fg, fsu, fsg, est, rif, surp, liq; int verso; };
struct Ordine { bool on; double liv; int s, tipo; };
struct Op {
    int lato, soglia; double d;
    Contatore c[3]; Agit ag; Ordine compra, vende;
    std::vector<Pezzo> p; int inv; double A, B, realizzato, obiettivo;
    bool via; int attesa; int acc[3];
};
struct Rec { int64_t t0, t1; int32_t soglia, lato, s, stato; double lordo, comm, mercato, tasso, margine, lira; };   // stato 1 richiuso, 2 obiettivo, 3 aperto

struct Sim {
    // dati
    int versione; double comm;
    Op op[8];
    int tot; int64_t minuto; int k;
    double diff, m, sk; bool bloccato;
    const double *q;                                  // cambio per giorno
    // interessi cumulati per lato (0 = comprato, 1 = venduto)
    double I[2], J[2], L[2];
    // aggregati di coppia
    double AL, BL, AS, BS;
    double R;                                         // realizzato netto (commissioni, spese, interessi)
    std::vector<Rec> rec;
    int64_t n_aperture, n_rifiuti, n_obiettivi, massimo;
};

static double normale(double x) {
    if (x > 6.0) return 1.0;
    if (x < -6.0) return 0.0;
    double a = std::fabs(x), t = 1.0 / (1.0 + a * 0.2316419), b = 0.3989423 * std::exp((-x) * (x / 2.0));
    double n = ((((1.330274429 * t - 1.821255978) * t + 1.781477937) * t - 0.356563782) * t + 0.31938153) * t;
    n = 1.0 - b * n;
    return x < 0.0 ? 1.0 - n : n;
}

static void agitazione(Agit &a, double p) {
    int ev = 0;
    if (a.verso == -1) {
        if (p >= a.est * a.fu) { a.verso = 1; a.est = a.rif = p; ev = 1; }
        else { if (p < a.est) a.est = p; if (a.est <= a.rif * a.fsg) { a.rif = a.est; ev = 2; } }
    } else {
        if (p <= a.est * a.fg) { a.verso = -1; a.est = a.rif = p; ev = 1; }
        else { if (p > a.est) a.est = p; if (a.est >= a.rif * a.fsu) { a.rif = a.est; ev = 2; } }
    }
    if (ev) {
        static const double peso = std::exp(-2.0 / 51.0), pp = std::exp(-2.525729);
        static const double H1 = -pp * std::log(pp) - (1 - pp) * std::log(1 - pp);
        static const double H2 = pp * std::pow(std::log(pp), 2) - (1 - pp) * std::pow(std::log(1 - pp), 2) - H1 * H1;
        a.surp = peso * (ev == 1 ? 0.08338161 : 2.525729) + (1.0 - peso) * a.surp;
        a.liq = 1.0 - normale(std::sqrt(50.0) * (a.surp - H1) / std::sqrt(H2));
    }
}

static int contatore(Contatore &c, double p) {
    if (c.verso == -1) {
        if (p >= c.dc) { c.verso = 1; c.est = p; c.dc = p * c.fg; c.sc = p * c.fsu; return 1; }
        if (p < c.est) { c.est = p; c.dc = p * c.fu; if (p < c.sc) { c.sc = p * c.fsg; return 2; } }
    } else {
        if (p <= c.dc) { c.verso = -1; c.est = p; c.dc = p * c.fu; c.sc = p * c.fsg; return 1; }
        if (p > c.est) { c.est = p; c.dc = p * c.fg; if (p > c.sc) { c.sc = p * c.fsu; return 2; } }
    }
    return 0;
}

static inline int fascia(int inv) { return inv < U15 ? 0 : (inv < U30 ? 1 : 2); }

// pezzi richiudibili al livello liv: chi compra (vendita a liv): liv - pezzo >= d*pezzo; chi vende (acquisto): pezzo - liv >= d*pezzo
static inline bool richiudibile(const Op &o, const Pezzo &z, double liv) { return (z.liv - liv) * (-o.lato) >= o.d * z.liv; }

static int somma_richiudibili(const Op &o, double liv) {
    int s = 0;
    for (const Pezzo &z : o.p) if (richiudibile(o, z, liv)) s += z.s;
    return s;
}

static void metti(Op &o) {
    const Contatore &c = o.c[fascia(o.inv)];
    double basso = std::fmin(c.dc, c.sc), alto = std::fmax(c.dc, c.sc);
    int tb = (c.dc < c.sc) ? 1 : 2, ta = (c.dc < c.sc) ? 2 : 1;
    int base = o.inv < U15 ? 40 : (o.inv < U30 ? 20 : 10);
    int s = o.ag.liq >= 0.5 ? base : (o.ag.liq >= 0.1 ? base / 2 : base / 10);
    o.compra.on = o.vende.on = false;
    o.attesa = 0;
    if (o.lato == 1) {
        o.compra = {true, basso, s, tb};
        if (!o.p.empty()) { int r = somma_richiudibili(o, alto); if (r > 0) o.vende = {true, alto, r, ta}; }
    } else {
        o.vende = {true, alto, s, ta};
        if (!o.p.empty()) { int r = somma_richiudibili(o, basso); if (r > 0) o.compra = {true, basso, r, tb}; }
    }
}

static void sposta(Op &o, double liv) {
    Ordine &b = o.compra, &v = o.vende;
    if (b.on && b.tipo == 1 && (o.lato == 1 || o.p.size() > 1) && liv > b.liv) {
        if (o.lato == -1) { int r = somma_richiudibili(o, liv); if (r > 0) { b.liv = liv; b.s = r; } else b.on = false; }
        else b.liv = liv;
    }
    if (v.on && v.tipo == 1 && (o.lato == -1 || o.p.size() > 1) && liv < v.liv) {
        if (o.lato == 1) { int r = somma_richiudibili(o, liv); if (r > 0) { v.liv = liv; v.s = r; } else v.on = false; }
        else v.liv = liv;
    }
}

// chiude un pezzo al prezzo 'prezzo' di HistData (per l'ordine in attesa e' il livello)
static void chiudi_pezzo(Sim &S, Op &o, const Pezzo &z, double prezzo, int stato) {
    int li = o.lato == 1 ? 0 : 1;
    double q = S.q[S.k], v = z.s * q / z.qe, r = prezzo / z.liv;
    double lordo = v * o.lato * (r - 1.0), mercato = 0.0, uscita = v * r;
    if (stato == 2) {
        mercato = o.lato == 1 ? v * r * S.sk : v * r * ((1 + S.m) * (1 + S.sk) - 1);
        uscita = o.lato == 1 ? v * r * (1 - S.sk) : v * r * (1 + S.m) * (1 + S.sk);
    }
    double c_in = z.s * S.comm, c_out = uscita * S.comm, w = z.s / (z.liv * z.qe);
    double tasso = w * (S.I[li] - z.i0), marg = w * (S.J[li] - z.j0), lira = w * (S.L[li] - z.k0);
    S.R += lordo - mercato - c_out;                      // commissione d'entrata e interessi gia' contati
    S.rec.push_back({z.t0, S.minuto, o.soglia, o.lato, z.s, stato, lordo, c_in + c_out, mercato, tasso, marg, lira});
    double a = z.s / (z.liv * z.qe), b = z.s / z.qe;
    if (o.lato == 1) { S.AL -= a; S.BL -= b; } else { S.AS -= a; S.BS -= b; }
    S.tot -= z.s;
}

// esegue l'ordine del verso 'dir' (+1 acquisto, -1 vendita). Rende false se il tetto lo rifiuta.
static bool esegui(Sim &S, Op &o, int dir) {
    Ordine &ord = dir == 1 ? o.compra : o.vende;
    if (dir == o.lato) {                                  // apre o aggiunge
        if (S.tot + ord.s > CAP) { ord.on = false; S.n_rifiuti++; return false; }
        int li = o.lato == 1 ? 0 : 1;
        Pezzo z = {ord.liv, S.q[S.k], S.I[li], S.J[li], S.L[li], S.minuto, ord.s};
        if (o.p.empty()) o.obiettivo = o.d * (S.versione == 2 ? 40 : ord.s);
        o.p.push_back(z); o.inv += z.s; S.tot += z.s; S.n_aperture++;
        if (S.tot > S.massimo) S.massimo = S.tot;
        double a = z.s / (z.liv * z.qe), b = z.s / z.qe;
        o.A += z.s / z.liv; o.B += z.s;
        if (o.lato == 1) { S.AL += a; S.BL += b; } else { S.AS += a; S.BS += b; }
        S.R -= z.s * S.comm;
        ord.on = false;
    } else {                                              // richiude
        double liv = ord.liv; size_t n = 0; o.A = 0; o.B = 0; o.inv = 0;
        for (size_t i = 0; i < o.p.size(); i++) {
            Pezzo z = o.p[i];
            if (richiudibile(o, z, liv)) {
                o.realizzato += z.s * o.lato * (liv / z.liv - 1.0);
                chiudi_pezzo(S, o, z, liv, 1);
            } else { o.p[n++] = z; o.A += z.s / z.liv; o.B += z.s; o.inv += z.s; }
        }
        o.p.resize(n);
        ord.on = false;
    }
    if (o.p.empty()) { o.realizzato = 0; o.inv = 0; o.A = o.B = 0; o.compra.on = o.vende.on = false; }
    if (dir == 1) o.vende.on = false; else o.compra.on = false;
    return true;
}

static void passi56(Sim &S, Op &o, double p, const int *ev) {
    int f = fascia(o.inv);
    if (ev[f]) { metti(o); return; }
    if (S.versione != 3 && !o.p.empty() && o.realizzato + o.lato * (p * o.A - o.B) >= o.obiettivo) {
        for (const Pezzo &z : o.p) chiudi_pezzo(S, o, z, p, 2);
        o.p.clear(); o.realizzato = 0; o.inv = 0; o.A = o.B = 0; S.n_obiettivi++;
        metti(o);
        return;
    }
    sposta(o, o.c[f].dc);
}

static inline bool passato(const Sim &S, const Op &o, int dir, double p) {
    if (dir == 1) return o.compra.on && !S.bloccato && p * (1 + S.m) <= o.compra.liv * (1 - S.diff);
    return o.vende.on && p >= o.vende.liv * (1 + S.diff);
}
static inline int toccato(const Op &o, double p) {
    if (o.compra.on && p <= o.compra.liv) return 1;
    if (o.vende.on && p >= o.vende.liv) return -1;
    return 0;
}

static void prezzo(Sim &S, Op &o, double p, bool opera) {
    agitazione(o.ag, p);
    int ev[3];
    for (int i = 0; i < 3; i++) ev[i] = contatore(o.c[i], p);
    if (!opera) return;
    if (!o.via) { o.via = true; metti(o); return; }
    if (o.attesa) for (int i = 0; i < 3; i++) { o.acc[i] |= ev[i]; ev[i] = o.acc[i]; }
    int dir = passato(S, o, 1, p) ? 1 : (passato(S, o, -1, p) ? -1 : 0);
    if (dir) {
        o.attesa = 0;
        esegui(S, o, dir);
        passi56(S, o, p, ev);
        return;
    }
    if (o.attesa) {
        bool torna = o.attesa == 1 ? p >= o.compra.liv * (1 + S.diff) : p <= o.vende.liv * (1 - S.diff);
        if (!torna) return;
        int altro = o.attesa == 1 ? (o.vende.on && p >= o.vende.liv ? -1 : 0) : (o.compra.on && p <= o.compra.liv ? 1 : 0);
        o.attesa = altro;
        if (altro) { for (int i = 0; i < 3; i++) o.acc[i] = ev[i]; return; }
        passi56(S, o, p, ev);
        return;
    }
    int t = toccato(o, p);
    if (t) { o.attesa = t; for (int i = 0; i < 3; i++) o.acc[i] = ev[i]; return; }
    passi56(S, o, p, ev);
}

static inline void tratto(Sim &S, Op &o, double a, double b, bool opera) {
    if (a == b) return;
    int n = (int)std::ceil(std::fabs(b / a - 1.0) / PASSO);
    for (int j = 1; j < n; j++) prezzo(S, o, a + (b - a) * j / n, opera);
    prezzo(S, o, b, opera);
}

static void avvia(Sim &S, double p0) {
    static const double mult[2][3][4] = {{{1, 1, 1, 1}, {0.75, 1.50, 0.75, 0.75}, {0.50, 2.00, 0.50, 0.50}},
                                          {{1, 1, 1, 1}, {1.50, 0.75, 0.75, 0.75}, {2.00, 0.50, 0.50, 0.50}}};
    for (int n = 0; n < 8; n++) {
        Op &o = S.op[n];
        o.lato = n < 4 ? 1 : -1; o.soglia = n % 4; o.d = SOGLIE[n % 4];
        for (int i = 0; i < 3; i++) {
            const double *x = mult[n < 4 ? 0 : 1][i];
            Contatore &c = o.c[i];
            c.fu = std::exp(x[0] * o.d); c.fg = std::exp(-x[1] * o.d); c.fsu = std::exp(x[2] * o.d); c.fsg = std::exp(-x[3] * o.d);
            c.verso = 1; c.est = p0; c.dc = p0 * c.fg; c.sc = p0 * c.fsu;
        }
        o.ag = {std::exp(o.d), std::exp(-o.d), std::exp(2.525729 * o.d), std::exp(-2.525729 * o.d), p0, p0, 0.0, 0.0, -1};
        o.compra = {false, 0, 0, 0}; o.vende = {false, 0, 0, 0};
        o.p.clear(); o.inv = 0; o.A = o.B = 0; o.realizzato = 0; o.obiettivo = 0; o.via = false; o.attesa = 0;
    }
}

static std::vector<Rec> ULTIMI;

// n minuti; g[i] = giorno (0..ng-1) non decrescente; inizio = primo minuto in cui si opera.
// Uscite per giorno (ng): conto, netto (unita' comprate - vendute), lordo (unita' aperte). Per minuto (se emin non nullo): conto e unita' aperte.
extern "C" int64_t simula(int64_t n, const double *o_, const double *h, const double *l, const double *c, const double *diff, const double *m,
                          const double *sk, const uint8_t *blocc, const int32_t *g, int32_t ng, const double *q, const double *r_tasso,
                          const double *r_marg, const double *r_lira, int64_t inizio, int versione, double comm,
                          double *conto, double *netto, double *lordo, float *emin, int32_t *umin, int64_t *conti) {
    static Sim S;
    S.versione = versione; S.comm = comm; S.q = q; S.tot = 0; S.k = 0;
    for (int j = 0; j < 2; j++) S.I[j] = S.J[j] = S.L[j] = 0;
    S.AL = S.BL = S.AS = S.BS = S.R = 0; S.rec.clear(); S.n_aperture = S.n_rifiuti = S.n_obiettivi = S.massimo = 0;
    avvia(S, o_[0]);
    double ultimo = o_[0], um = 0, somma_unita = 0; int64_t contati = 0;
    auto fine_giorno = [&](int k) {
        // interessi sui pezzi aperti, al prezzo e cambio del giorno; r_* ha due colonne (comprato, venduto)
        S.k = k;
        for (int j = 0; j < 2; j++) {
            double vi = ultimo * q[k] * r_tasso[2 * k + j], vj = ultimo * q[k] * r_marg[2 * k + j], vl = ultimo * q[k] * r_lira[2 * k + j];
            S.I[j] += vi; S.J[j] += vj; S.L[j] += vl;
            S.R += (j == 0 ? S.AL : S.AS) * (vi + vj);
        }
        double nr = q[k] * (ultimo * (S.AL - (1 + um) * S.AS) - (S.BL - S.BS)) - comm * q[k] * ultimo * (S.AL + S.AS);
        if (inizio < n && k >= g[inizio]) {
            conto[k] = S.R + nr;
            double lu = 0, sh = 0;
            for (int i = 0; i < 8; i++) (i < 4 ? lu : sh) += S.op[i].inv;
            netto[k] = (lu - sh) / 40.0; lordo[k] = (lu + sh) / 40.0;
        }
    };
    int k = 0;
    for (int64_t i = 0; i < n; i++) {
        while (k < g[i]) { fine_giorno(k); k++; }
        S.k = k; S.minuto = i; S.diff = diff[i]; S.m = m[i]; S.sk = sk[i]; S.bloccato = blocc[i];
        bool opera = i >= inizio;
        double O = o_[i], H = h[i], Lo = l[i], C = c[i];
        for (int a = 0; a < 8; a++) {
            Op &op = S.op[a];
            double x1 = op.lato == 1 ? H : Lo, x2 = op.lato == 1 ? Lo : H;
            prezzo(S, op, O, opera);
            tratto(S, op, O, x1, opera); tratto(S, op, x1, x2, opera); tratto(S, op, x2, C, opera);
        }
        ultimo = C; um = m[i];
        if (opera) { somma_unita += S.tot; contati++; }
        if (emin) {
            emin[i] = (float)(S.R + q[k] * (C * (S.AL - (1 + um) * S.AS) - (S.BL - S.BS)) - comm * q[k] * C * (S.AL + S.AS));
            umin[i] = S.tot;
        }
    }
    while (k < ng) { fine_giorno(k); k++; }
    // pezzi ancora aperti, valutati alla fine
    S.k = ng - 1; S.minuto = n - 1;
    for (int a = 0; a < 8; a++) {
        Op &o = S.op[a]; int li = o.lato == 1 ? 0 : 1;
        for (const Pezzo &z : o.p) {
            double qq = q[ng - 1], v = z.s * qq / z.qe, rr = ultimo / z.liv, w = z.s / (z.liv * z.qe);
            double lor = v * o.lato * (rr - 1), mer = o.lato == 1 ? 0.0 : v * rr * um;
            S.rec.push_back({z.t0, -1, o.soglia, o.lato, z.s, 3, lor, z.s * comm + v * rr * comm, mer, w * (S.I[li] - z.i0), w * (S.J[li] - z.j0), w * (S.L[li] - z.k0)});
        }
    }
    ULTIMI.swap(S.rec);
    conti[0] = S.n_aperture; conti[1] = S.n_rifiuti; conti[2] = S.n_obiettivi; conti[3] = S.massimo; conti[4] = (int64_t)somma_unita; conti[5] = contati;
    return (int64_t)ULTIMI.size();
}

extern "C" void registro(Rec *fuori) { if (!ULTIMI.empty()) std::memcpy(fuori, ULTIMI.data(), ULTIMI.size() * sizeof(Rec)); }
