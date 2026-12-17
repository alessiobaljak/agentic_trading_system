'use client';

import { useMemo, useState } from 'react';
import { Info, soldi } from '../comuni';
import s from './Strategie.module.css';
import datiGrezzi from './strategie.json';

/**
 * La pagina «Strategie» dell'area Azioni (17 dicembre 2026, rifatta a schede: «sembra una tabella incollata»). Una sintesi in cima
 * (quante prove, quante passano, la borsa come riferimento), poi una scheda per prova con l'esito in parole, i numeri grandi, la
 * striscia degli anni 2016-2026 (2025 e 2026 a parte: il periodo chiuso, visto dopo) con il segno della borsa per confronto, e,
 * aperta, la crescita dei 10.000 $ contro la borsa e i dettagli. I dati li scrive `stock/strategie_dashboard.py` in
 * `strategie.json` (si rilancia quando la tabella cambia): la pagina non legge Firebase.
 */
interface Motivo { lettera: string; frase: string }
interface Capitale { iniziale: number; finale: number | null; profitto: number | null; dal: string | null; al: string | null }
interface Chiuso {
  versione: string; sharpe: number | null; annuo: number | null; discesa: number | null; giorni_guadagno: number | null; fine: string | null; file: string;
  spy_sharpe?: number | null; tipo?: string | null; giorni_con_posizione?: number | null; nota?: string | null;
}
interface Prova {
  numero: number | string; nome: string; esito: string; perche: string; motivi: Motivo[]; con_numeri: boolean;
  riga_tabella: string | null; versione: string | null; sharpe: number | null; annuo: number | null; discesa: number | null;
  giorni_guadagno: number | null; giorni_n: number | null; giorni_nota: string | null;
  anni: Record<string, number | null>; chiuso: Chiuso | null; capitale: Capitale;
  /** la parola della colonna «2025-26» di ELENCO_PROVE.md e la regola di promozione del 17 dicembre */
  parola_2025_26?: string | null; promossa?: boolean;
}
interface Dati {
  aggiornato: string; aggiornato_elenco: string; fonte: string; capitale_ipotesi: number; fine_2026: string | null;
  motivi: Motivo[]; spy: Prova; prove: Prova[];
}

const dati = datiGrezzi as unknown as Dati;
const PRIMA = ['2016', '2017', '2018', '2019', '2020', '2021', '2022', '2023', '2024'];
const DOPO = ['2025', '2026'];
const ANNI = [...PRIMA, ...DOPO];
/** la scala delle barre, uguale per tutte le schede: oltre il 35% la barra si ferma e porta una freccia */
const SCALA = 35;
const SPY = dati.spy;

type Filtro = 'tutte' | 'numeri' | 'non' | 'meglio';
type Ordine = 'numero' | 'sharpe' | 'valore';
type Gruppo = 'numeri' | 'non_misurabile' | 'senza_serie' | 'servizio';

/* ------------------------------------------------------------------ formati */
function num(x: number | null | undefined, cifre = 2, segno = false): string {
  if (x == null || !Number.isFinite(x)) return '—';
  const t = Math.abs(x).toFixed(cifre).replace('.', ',');
  if (x < 0 && Number(t.replace(',', '.')) !== 0) return `−${t}`;
  return segno && x > 0 ? `+${t}` : t;
}
const perc = (x: number | null | undefined, cifre = 1) => (x == null || !Number.isFinite(x) ? '—' : `${num(x, cifre, true)}%`);
const dollari = (x: number | null | undefined) => (x == null || !Number.isFinite(x) ? '—'
  : `${x < 0 ? '−' : ''}${soldi(Math.abs(Math.round(x)), '$', 0)}`);
const dataIt = (iso: string | null | undefined) => {
  const m = iso ? /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso) : null;
  return m ? `${Number(m[3])}/${Number(m[2])}/${m[1]}` : iso ?? '—';
};
const tono = (x: number | null | undefined) => (x == null || !Number.isFinite(x) || x === 0 ? undefined : x > 0 ? s.su : s.giu);

/* ------------------------------------------------------------------ i conti */
function gruppo(p: Prova): Gruppo {
  if (p.con_numeri) return 'numeri';
  if (p.motivi.some((m) => m.lettera === 'F')) return 'non_misurabile';
  if (p.esito === '—') return 'servizio';
  return 'senza_serie';
}

/** I 10.000 $ anno per anno, come `capitale()` dello script: dal primo anno coperto, fermi al primo buco. */
function percorso(anni: Record<string, number | null>, soloAnni?: string[]): { anno: string; valore: number }[] {
  const elenco = soloAnni ?? ANNI;
  const punti: { anno: string; valore: number }[] = [];
  let valore = dati.capitale_ipotesi;
  for (const a of elenco) {
    const v = anni[a];
    if (v == null) { if (punti.length) break; continue; }
    if (!punti.length) punti.push({ anno: String(Number(a) - 1), valore });
    valore *= 1 + v / 100;
    punti.push({ anno: a, valore });
  }
  return punti;
}

function anniCoperti(p: Prova): string[] {
  const c = p.capitale;
  if (!c.dal || !c.al) return [];
  return ANNI.filter((a) => a >= c.dal! && a <= c.al!);
}

/** «A, E (guadagno 2 centesimi)» → «guadagno 2 centesimi»: la parte del perché che non è già detta dalle lettere. */
function notaPerche(p: Prova): string {
  const t = p.perche.replace(/^\s*[A-F](\s*,\s*[A-F])*\s*/, '').trim().replace(/^[(;]\s*/, '').replace(/\)\s*$/, '').trim();
  return t;
}

const meglioDellaBorsa = (p: Prova) => p.sharpe != null && SPY.sharpe != null && p.sharpe > SPY.sharpe;

/* ------------------------------------------------------------------ la striscia degli anni */
function Barra({ v, borsa, confronto }: { v: number | null; borsa: number | null; confronto: boolean }) {
  const h = (x: number) => `${(Math.min(Math.abs(x), SCALA) / SCALA) * 50}%`;
  return (
    <div className={s.campo} aria-hidden>
      <div className={s.zeroLinea} />
      {v == null ? <div className={s.vuoto} /> : (
        <div className={`${s.barra} ${v >= 0 ? s.barraSu : s.barraGiu}`}
          style={{ height: v === 0 ? 1 : `max(2px, ${h(v)})` }} />
      )}
      {v != null && Math.abs(v) > SCALA ? (
        <div className={s.oltre} style={v > 0 ? { top: 0 } : { bottom: 0 }}>{v > 0 ? '▲' : '▼'}</div>
      ) : null}
      {confronto && borsa != null ? (
        <div className={s.segnoBorsa} style={{ top: `calc(${50 - (Math.max(-SCALA, Math.min(SCALA, borsa)) / SCALA) * 50}% - 1px)` }} />
      ) : null}
    </div>
  );
}

function Striscia({ p, confronto = true }: { p: Prova; confronto?: boolean }) {
  const [scelto, setScelto] = useState<string | null>(null);
  const colonna = (a: string) => {
    const v = p.anni[a] ?? null;
    const b = SPY.anni[a] ?? null;
    return (
      <button key={a} type="button" className={`${s.anno} ${scelto === a ? s.annoSel : ''}`}
        onClick={() => setScelto((x) => (x === a ? null : a))} aria-pressed={scelto === a}
        aria-label={`${a}: ${v == null ? 'non coperto' : perc(v)}${confronto ? `, borsa ${perc(b)}` : ''}`}>
        <Barra v={v} borsa={b} confronto={confronto} />
        <span className={s.annoNome}>{`’${a.slice(2)}`}</span>
        <span className={`${s.annoValore} ${tono(v) ?? ''}`}>{v == null ? '·' : num(v, 1, true)}</span>
        {confronto ? <span className={s.annoBorsa}>{b == null ? '' : num(b, 0, true)}</span> : null}
      </button>
    );
  };
  const v = scelto ? p.anni[scelto] ?? null : null;
  const b = scelto ? SPY.anni[scelto] ?? null : null;
  return (
    <div className={s.striscia}>
      <div className={s.strisciaTesta}>
        <span>Anno per anno, 2016-2024</span>
        <span className={s.dopoNome}>2025-26: anni chiusi, visti dopo</span>
      </div>
      <div className={s.anni}>
        <div className={`${s.gruppo} ${s.gruppoPrima}`}>{PRIMA.map(colonna)}</div>
        <div className={`${s.gruppo} ${s.gruppoDopo}`}>{DOPO.map(colonna)}</div>
      </div>
      <div className={s.lettura} aria-live="polite">
        {scelto ? (
          <>
            <b>{scelto}{scelto === '2026' && dati.fine_2026 ? ` (fino al ${dataIt(dati.fine_2026)})` : ''}</b>:{' '}
            <b className={tono(v)}>{v == null ? 'non coperto' : perc(v)}</b>
            {confronto ? <> · la borsa <b className={tono(b)}>{perc(b)}</b></> : null}
            {DOPO.includes(scelto) ? <small> · anno chiuso, visto dopo</small> : null}
          </>
        ) : (
          <small>Tocca un anno per il numero{confronto ? '. La lineetta scura è la borsa nello stesso anno.' : '.'}</small>
        )}
      </div>
    </div>
  );
}

/* ------------------------------------------------------------------ la crescita dei 10.000 $ */
function Crescita({ p }: { p: Prova }) {
  const anni = anniCoperti(p);
  const mia = percorso(p.anni, anni);
  const borsa = percorso(SPY.anni, anni);
  if (mia.length < 2) return <p className={s.vuotoTesto}>Non ci sono abbastanza anni per il grafico.</p>;
  const L = 340, H = 170, sx = 8, dx = 76, su = 12, giu = 24;
  const tutti = [...mia, ...borsa].map((x) => x.valore);
  const min = Math.min(...tutti, dati.capitale_ipotesi), max = Math.max(...tutti, dati.capitale_ipotesi);
  const pad = (max - min) * 0.08 || 1000;
  const y0 = min - pad, y1 = max + pad;
  const x = (i: number) => sx + (i / (mia.length - 1)) * (L - sx - dx);
  const y = (v: number) => su + (1 - (v - y0) / (y1 - y0)) * (H - su - giu);
  const linea = (pp: { valore: number }[]) => pp.map((q, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)},${y(q.valore).toFixed(1)}`).join(' ');
  const iChiuso = mia.findIndex((q) => q.anno === '2024');
  const ultimaMia = mia[mia.length - 1], ultimaBorsa = borsa[Math.min(borsa.length, mia.length) - 1];
  // le due etichette in fondo non si sovrappongono
  let yM = y(ultimaMia.valore), yB = ultimaBorsa ? y(ultimaBorsa.valore) : 0;
  if (ultimaBorsa && Math.abs(yM - yB) < 15) { const m = (yM + yB) / 2; if (yM <= yB) { yM = m - 8; yB = m + 8; } else { yM = m + 8; yB = m - 8; } }
  return (
    <div>
      <h4>Come crescono 10.000 $ dal 1° gennaio {anni[0]}</h4>
      <svg viewBox={`0 0 ${L} ${H}`} className={s.grafico} role="img"
        aria-label={`10.000 dollari diventano ${dollari(ultimaMia.valore)} con la prova e ${dollari(ultimaBorsa?.valore)} con la borsa`}>
        {iChiuso >= 0 && iChiuso < mia.length - 1 ? (
          <g>
            <rect x={x(iChiuso)} y={su - 6} width={x(mia.length - 1) - x(iChiuso)} height={H - su - giu + 6}
              fill="var(--accent-soft)" />
            <text x={x(mia.length - 1)} y={su + 4} textAnchor="end" fontSize="9.5" fill="var(--accent)" fontWeight="700">chiusi</text>
          </g>
        ) : null}
        <line x1={sx} x2={L - dx} y1={y(dati.capitale_ipotesi)} y2={y(dati.capitale_ipotesi)} stroke="var(--asse)" strokeDasharray="3 3" />
        <text x={sx} y={y(dati.capitale_ipotesi) + 12} fontSize="9.5" fill="var(--text-faint)">10.000 $</text>
        <path d={linea(borsa.slice(0, mia.length))} fill="none" stroke="var(--text-faint)" strokeWidth="2" strokeDasharray="5 3" />
        <path d={linea(mia)} fill="none" stroke="var(--serie-1)" strokeWidth="2.6" strokeLinejoin="round" />
        {mia.map((q, i) => <circle key={q.anno} cx={x(i)} cy={y(q.valore)} r="2.4" fill="var(--serie-1)" />)}
        <text x={L - dx + 6} y={yM + 4} fontSize="11.5" fontWeight="800" fill="var(--serie-1)">{dollari(ultimaMia.valore)}</text>
        {ultimaBorsa ? <text x={L - dx + 6} y={yB + 4} fontSize="11" fontWeight="600" fill="var(--text-dim)">{dollari(ultimaBorsa.valore)}</text> : null}
        {mia.map((q, i) => (i === 0 || i === mia.length - 1 || (q.anno === '2020' && mia.length - 1 - i >= 3)) ? (
          <text key={q.anno} x={x(i)} y={H - 8} fontSize="10" fill="var(--text-dim)" textAnchor={i === 0 ? 'start' : i === mia.length - 1 ? 'end' : 'middle'}>
            {i === 0 ? `inizio ${anni[0]}` : `fine ${q.anno}`}
          </text>
        ) : null)}
      </svg>
      <div className={s.chiave}>
        <span><i className={s.chiaveLinea} style={{ borderColor: 'var(--serie-1)' }} /> questa prova</span>
        <span><i className={s.chiaveLinea} style={{ borderColor: 'var(--text-faint)', borderTopStyle: 'dashed' }} /> la borsa (SPY) negli stessi anni</span>
      </div>
    </div>
  );
}

/* ------------------------------------------------------------------ una scheda */
function Etichetta({ p }: { p: Prova }) {
  const g = gruppo(p);
  if (p.esito.toLowerCase().startsWith('s') || p.esito.toLowerCase().startsWith('pass')) return <span className={`${s.chip} ${s.chipSi}`}>Passa</span>;
  if (g === 'non_misurabile') return <span className={`${s.chip} ${s.chipGrigio}`}>Non misurabile</span>;
  if (g === 'servizio') return <span className={`${s.chip} ${s.chipBlu}`}>Di servizio</span>;
  return <span className={`${s.chip} ${s.chipNo}`}>Bocciata</span>;
}

function Motivi({ p }: { p: Prova }) {
  const nota = notaPerche(p);
  const frasi = p.motivi.filter((m) => m.frase).map((m) => m.frase);
  if (!frasi.length && !nota) return null;
  return (
    <span className={s.motivo}>
      {frasi.length ? <b>{frasi.map((f, i) => (i ? f[0].toLowerCase() + f.slice(1) : f)).join('; ')}.</b> : null}
      {nota ? <> {nota[0].toUpperCase() + nota.slice(1)}.</> : null}
    </span>
  );
}

function Scheda({ p }: { p: Prova }) {
  const [aperta, setAperta] = useState(false);
  const g = gruppo(p);
  const borsaStessiAnni = percorso(SPY.anni, anniCoperti(p)).slice(-1)[0]?.valore ?? null;
  return (
    <article className={s.scheda} aria-label={`prova ${p.numero}`}>
      <div className={s.testa}>
        <span className={s.numero}>#{p.numero}</span>
        <h3 className={s.nome}>{p.nome}</h3>
        <div className={s.esito}>
          <Etichetta p={p} />
          {p.promossa ? <span className={`${s.chip} ${s.chipSi}`}>Promossa al paper</span> : null}
          <Motivi p={p} />
        </div>
      </div>

      {g === 'numeri' ? (
        <>
          <dl className={s.numeri}>
            <div>
              <dt>Sharpe oltre i contanti</dt>
              <dd className={meglioDellaBorsa(p) ? s.su : undefined}>{num(p.sharpe)}<small>borsa {num(SPY.sharpe)}</small></dd>
            </div>
            <div><dt>Guadagno annuo</dt><dd className={tono(p.annuo)}>{perc(p.annuo)}<small>borsa {perc(SPY.annuo)}</small></dd></div>
            <div><dt>Perdita massima</dt><dd className={tono(p.discesa)}>{perc(p.discesa)}<small>borsa {perc(SPY.discesa)}</small></dd></div>
            <div>
              <dt>10.000 $ diventano</dt>
              <dd>{dollari(p.capitale.finale)}
                <small className={tono(p.capitale.profitto)}>
                  {p.capitale.profitto == null ? '' : `${p.capitale.profitto > 0 ? '+' : ''}${dollari(p.capitale.profitto)}`}
                  {p.capitale.dal ? ` · ${p.capitale.dal}-${p.capitale.al}` : ''}
                </small>
              </dd>
            </div>
          </dl>
          <Striscia p={p} />
          <button type="button" className={s.apri} onClick={() => setAperta((a) => !a)} aria-expanded={aperta}>
            {aperta ? 'Chiudi ▴' : 'Crescita e dettagli ▾'}
          </button>
          {aperta ? (
            <div className={s.aperta}>
              <Crescita p={p} />
              <div className={s.dettagli}>
                <div>Negli stessi anni la borsa porta 10.000 $ a <b>{dollari(borsaStessiAnni)}</b>.</div>
                {p.versione ? <div><b>Versione</b>: {p.versione}{p.riga_tabella && p.riga_tabella !== String(p.numero) ? ` (riga ${p.riga_tabella})` : ''}</div> : null}
                {p.giorni_guadagno != null ? (
                  <div><b>Giorni in guadagno</b>: {num(p.giorni_guadagno, 1)}%{p.giorni_n != null ? ` su ${p.giorni_n.toLocaleString('it-IT')} giorni con una posizione` : ''}</div>
                ) : null}
                {p.giorni_nota ? <div><b>Giorni</b>: {p.giorni_nota}</div> : null}
                {p.chiuso ? (
                  <div>
                    <b>2025-2026, il periodo chiuso</b> (fino al {dataIt(p.chiuso.fine ?? dati.fine_2026)}): Sharpe {p.chiuso.nota ?? num(p.chiuso.sharpe)} (borsa {num(p.chiuso.spy_sharpe ?? SPY.chiuso?.sharpe)})
                    {p.parola_2025_26 ? <> · <b>{p.parola_2025_26}</b></> : null}
                    {p.chiuso.annuo != null ? <> · annuo {perc(p.chiuso.annuo)}</> : null}
                    {p.chiuso.discesa != null ? <> · perdita massima {perc(p.chiuso.discesa)}</> : null}
                    {p.chiuso.giorni_guadagno != null ? <> · giorni in guadagno {num(p.chiuso.giorni_guadagno, 1)}%</> : null}
                    <br />Versione: {p.chiuso.versione}<br /><small>Fonte: {p.chiuso.file}</small>
                  </div>
                ) : <div><b>2025-2026</b>: {p.parola_2025_26 ? `${p.parola_2025_26} (vedi ELENCO_PROVE.md).` : 'il periodo chiuso non è ancora stato aperto per questa prova.'}</div>}
              </div>
            </div>
          ) : null}
        </>
      ) : (
        <p className={s.vuotoTesto}>
          {g === 'non_misurabile' ? 'Nessun numero: i dati per misurarla non c’erano.'
            : g === 'servizio' ? 'Non è una strategia: è una misura che serve alle altre prove.'
              : 'Bocciata senza una serie di numeri salvata per la pagina.'}
        </p>
      )}
    </article>
  );
}

/* ------------------------------------------------------------------ la pagina */
export default function Strategie() {
  const [filtro, setFiltro] = useState<Filtro>('tutte');
  const [ordine, setOrdine] = useState<Ordine>('numero');

  const conti = useMemo(() => {
    const c = { numeri: 0, non_misurabile: 0, senza_serie: 0, servizio: 0, meglio: 0, passano: 0 };
    for (const p of dati.prove) {
      c[gruppo(p)] += 1;
      if (meglioDellaBorsa(p)) c.meglio += 1;
      if (/^(s[iì]|pass)/i.test(p.esito)) c.passano += 1;
    }
    return c;
  }, []);

  const prove = useMemo(() => {
    const scelte = dati.prove.filter((p) => (
      filtro === 'tutte' ? true : filtro === 'numeri' ? gruppo(p) === 'numeri'
        : filtro === 'non' ? gruppo(p) === 'non_misurabile' : meglioDellaBorsa(p)
    ));
    const chiave = (p: Prova) => (ordine === 'sharpe' ? p.sharpe : ordine === 'valore' ? p.capitale.finale : null);
    if (ordine === 'numero') return scelte;
    return [...scelte].sort((a, b) => {
      const ka = chiave(a), kb = chiave(b);
      if (ka == null && kb == null) return Number(a.numero) - Number(b.numero);
      if (ka == null) return 1;
      if (kb == null) return -1;
      return kb - ka;
    });
  }, [filtro, ordine]);

  const pill = <T extends string>(attuale: T, imposta: (v: T) => void, v: T, testo: string) => (
    <button key={v} type="button" className={s.pill} aria-pressed={attuale === v} onClick={() => imposta(v)}>{testo}</button>
  );

  return (
    <div className={s.guscio}>
      <div className={s.pagina}>
        <header>
          <h2 className={s.titolo}>Le prove sulle azioni americane</h2>
          <p className={s.sotto}>
            Per passare, una strategia deve guadagnare ogni anno, avere una probabilità di almeno 0,80 che non sia fortuna e battere la
            borsa con probabilità di almeno 0,80, prima sul 2016-2024 e poi sugli anni chiusi 2025-2026.
          </p>
        </header>

        <section className={s.sintesi} aria-label="sintesi">
          <div className={s.sintesiDentro}>
            <div className={s.conti}>
              <div className={s.conto}><div className={s.contoNum}>{dati.prove.length}</div><div className={s.contoNome}>prove fatte</div></div>
              <div className={s.conto}><div className={`${s.contoNum} ${conti.passano ? s.su : s.zero}`}>{conti.passano}</div><div className={s.contoNome}>passano l&apos;esame</div></div>
              <div className={s.conto}><div className={s.contoNum}>{conti.numeri}</div><div className={s.contoNome}>con i numeri</div></div>
              <div className={s.conto}>
                <div className={s.contoNum}>{conti.non_misurabile}</div>
                <div className={s.contoNome}>non misurabili (altre {conti.senza_serie + conti.servizio} senza numeri salvati)</div>
              </div>
            </div>
            <div className={s.borsa}>
              <div className={s.borsaTesta}>
                <h3>Il riferimento: la borsa tenuta (SPY)</h3>
                <span className={s.borsaValore}>
                  10.000 $ dal 2016 diventano <b>{dollari(SPY.capitale.finale)}</b>{' '}
                  <span className={tono(SPY.capitale.profitto)}>(+{dollari(SPY.capitale.profitto)})</span>
                </span>
              </div>
              <dl className={s.numeri}>
                <div><dt>Sharpe oltre i contanti</dt><dd>{num(SPY.sharpe)}<small>2025-26: {num(SPY.chiuso?.sharpe)}</small></dd></div>
                <div><dt>Guadagno annuo</dt><dd className={tono(SPY.annuo)}>{perc(SPY.annuo)}<small>2016-2024</small></dd></div>
                <div><dt>Perdita massima</dt><dd className={tono(SPY.discesa)}>{perc(SPY.discesa)}<small>2016-2024</small></dd></div>
                <div><dt>Prove con Sharpe più alto</dt><dd>{conti.meglio}<small>su {conti.numeri} con i numeri</small></dd></div>
              </dl>
              <Striscia p={SPY} confronto={false} />
            </div>
          </div>
        </section>

        <div className={s.comandi}>
          <div className={s.riga} role="group" aria-label="quali prove">
            <span className={s.rigaNome}>Mostra</span>
            {pill(filtro, setFiltro, 'tutte', `Tutte ${dati.prove.length}`)}
            {pill(filtro, setFiltro, 'numeri', `Con numeri ${conti.numeri}`)}
            {pill(filtro, setFiltro, 'non', `Non misurabili ${conti.non_misurabile}`)}
            {pill(filtro, setFiltro, 'meglio', `Meglio della borsa ${conti.meglio}`)}
            <Info etichetta="meglio della borsa">
              «Meglio della borsa» = Sharpe oltre i contanti sul 2016-2024 più alto di quello della borsa tenuta ({num(SPY.sharpe)}). Non
              basta per passare: serve anche ogni anno positivo e la probabilità di almeno 0,80.
            </Info>
          </div>
          <div className={s.riga} role="group" aria-label="ordine">
            <span className={s.rigaNome}>Ordina</span>
            {pill(ordine, setOrdine, 'numero', 'Per numero')}
            {pill(ordine, setOrdine, 'sharpe', 'Per Sharpe')}
            {pill(ordine, setOrdine, 'valore', 'Per valore finale')}
          </div>
        </div>

        <div className={s.lista}>
          {prove.map((p) => <Scheda key={String(p.numero)} p={p} />)}
        </div>
        {prove.length === 0 ? <p className={s.vuotoTesto}>Nessuna prova con questo filtro.</p> : null}

        <section className={s.legenda} aria-label="legenda">
          <h3>Come leggere le schede</h3>
          <div><b>Sharpe oltre i contanti</b>: quanto guadagna per ogni unità di rischio, oltre gli interessi dei soldi fermi (2016-2024).
            Più alto è meglio; la borsa tenuta fa {num(SPY.sharpe)}.</div>
          <div><b>Guadagno annuo</b>: quanto è cresciuto il conto in media ogni anno. <b>Perdita massima</b>: il calo più grande dal punto più alto.</div>
          <div><b>La striscia degli anni</b>: una barra per anno, verde se l&apos;anno chiude in guadagno, arancione se in perdita, grigia
            se l&apos;anno non è coperto; la lineetta scura è la borsa nello stesso anno; la freccia vuol dire oltre il {SCALA}%. Il 2025 e il
            2026 sono a parte, in azzurro: sono gli <b>anni chiusi, visti dopo</b>, aperti una prova alla volta; il 2026 arriva fino
            al {dataIt(dati.fine_2026)}.</div>
          <div><b>I motivi</b>: {dati.motivi.map((m) => m.frase).join('; ')}.</div>
          <div className={s.ipotesi}><b>I 10.000 $ sono un&apos;ipotesi di calcolo, non un conto vero</b>: messi il 1° gennaio del primo anno
            coperto dalla prova (al più presto il 2016) e fatti crescere con i guadagni anno per anno che ci sono.</div>
          <div>Per ogni prova c&apos;è la versione con lo Sharpe più alto sul 2016-2024: la più favorevole, quindi i numeri sono più belli del vero.</div>
          <p style={{ margin: '4px 0 0' }}><small>Fonte: {dati.fonte} (elenco aggiornato al {dati.aggiornato_elenco}; dati scritti il {dati.aggiornato} da
            stock/strategie_dashboard.py).</small></p>
        </section>
      </div>
    </div>
  );
}
