'use client';

import type { ReactNode } from 'react';
import type { MesePerMese as DatiMesi } from '../../lib/dettagli';
import { giornoBreve } from '../../lib/strategie';

/**
 * Il guadagno di ogni mese dal 2021, i mesi in riga e gli anni in colonna (il proprietario, 23 dicembre 2026: «una visualizzazione come
 * l'immagine che mi hai creato»): blu in guadagno, rosso in perdita, più forte più il numero è grande; il numero è sempre scritto, quindi il
 * colore non è mai l'unico segno. La cornice dice quali mesi hanno giorni veri del bot: gli altri sono un calcolo sul passato.
 * Sotto ogni percentuale il valore del portafoglio a fine mese (il proprietario, 24 dicembre 2026: «parti da 10k e poi riporti a fine mese il
 * valore del portafoglio»): da 10.000 a gennaio 2021, reinvestendo tutto. Sempre 10.000 per tutte le strategie, anche per i demo che
 * lavorano con 1.000.
 */
const MESI = ['Gen', 'Feb', 'Mar', 'Apr', 'Mag', 'Giu', 'Lug', 'Ago', 'Set', 'Ott', 'Nov', 'Dic'];
// il colore pieno: da +50% in su e da −25% in giù (una perdita pesa più di un guadagno uguale)
const PIENO_SU = 0.5;
const PIENO_GIU = 0.25;

const numero = (r: number, cifre: number) => {
  const v = Math.abs(100 * r).toLocaleString('it-IT', { minimumFractionDigits: cifre, maximumFractionDigits: cifre });
  return Number(v.replace(',', '.')) === 0 ? v : `${r > 0 ? '+' : '−'}${v}`;
};

const PARTENZA = 10_000;

/** I dollari in poco spazio: «88.217», «1,25 mln», «248 mln». */
function dollari(a: number): string {
  return a >= 999_500 ? `${(a / 1e6).toLocaleString('it-IT', { maximumFractionDigits: a < 9_995_000 ? 2 : a < 99_950_000 ? 1 : 0 })} mln`
    : Math.round(a).toLocaleString('it-IT', { useGrouping: 'always' } as unknown as Intl.NumberFormatOptions);
}

export default function MesePerMese({ dati, pieno = [PIENO_SU, PIENO_GIU], chi = 'bot', avviso, nota }: {
  dati: DatiMesi;
  /** da quale guadagno e da quale perdita il colore è pieno (le azioni si muovono meno delle crypto) */
  pieno?: [number, number];
  /** chi fa i giorni veri: «giorni veri del bot», «giorni veri del demo» */
  chi?: string;
  /** la frase sulle cifre grandi, che vale solo per le crypto */
  avviso?: ReactNode;
  /** una frase in più, in fondo: per esempio perché mancano dei mesi */
  nota?: ReactNode;
}) {
  const { anni, mesi, perAnno, primoVero } = dati;
  // il portafoglio a fine mese partendo da 10.000; in fondo quello a fine anno
  const saldo: Record<string, number> = {};
  const saldoAnno: Record<number, number> = {};
  let conto = PARTENZA;
  for (const k of Object.keys(mesi).sort()) {
    conto *= 1 + mesi[k].r;
    saldo[k] = conto;
    saldoAnno[Number(k.slice(0, 4))] = conto;
  }
  const chiave = (a: number, m: number) => `${a}-${String(m + 1).padStart(2, '0')}`;
  const elenco = Object.entries(mesi);
  const interi = elenco.filter(([, x]) => !x.parziale).map(([k, x]) => ({ k, r: x.r })).sort((a, b) => a.r - b.r);
  const su = elenco.filter(([, x]) => x.r > 0).length;
  const mediano = interi.length ? (interi[Math.floor((interi.length - 1) / 2)].r + interi[Math.ceil((interi.length - 1) / 2)].r) / 2 : null;
  const nome = (k: string) => `${MESI[Number(k.slice(5)) - 1].toLowerCase()} ${k.slice(0, 4)}`;
  return (
    <div className="dt-mesi">
      <div className="cr-scorre">
      <table className="cr-mesi">
        <thead>
          <tr><th scope="col"><span className="cr-solo-lettore">Mese</span></th>{anni.map((a) => <th key={a} scope="col">{a}</th>)}</tr>
        </thead>
        <tbody>
          {MESI.map((n, m) => (
            <tr key={n}>
              <th scope="row">{n}</th>
              {anni.map((a) => {
                const x = mesi[chiave(a, m)];
                if (!x) return <td key={a} className="vuoto" />;
                const forza = Math.round(100 * Math.min(1, Math.abs(x.r) / (x.r >= 0 ? pieno[0] : pieno[1])));
                return (
                  <td key={a} className={`${forza >= 85 ? 'forte' : ''}${x.delBot ? ' del-bot' : ''}`}
                    style={{ background: `color-mix(in srgb, var(--mese-${x.r >= 0 ? 'su' : 'giu'}) ${forza}%, var(--mese-zero))` }}>
                    {numero(x.r, 1)}{x.parziale ? '*' : ''}
                    <span className="cr-mesi-soldi">{dollari(saldo[chiave(a, m)])}</span>
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
        <tfoot>
          <tr><th scope="row">Anno</th>{anni.map((a) => (
            <td key={a}>{numero(perAnno[a], 0)}%
              <span className="cr-mesi-soldi">{dollari(saldoAnno[a])}</span>
            </td>
          ))}</tr>
        </tfoot>
      </table>
      </div>
      <div className="dt-mesi-lato">
      <div className="cr-riquadri">
        <div className="cr-riquadro"><span>Mesi in guadagno</span><b>{su} su {elenco.length}</b></div>
        {mediano != null && <div className="cr-riquadro"><span>Il mese tipico</span><b>{numero(mediano, 1)}%</b></div>}
        {interi.length > 0 && (
          <>
            <div className="cr-riquadro"><span>Il migliore, {nome(interi[interi.length - 1].k)}</span><b>{numero(interi[interi.length - 1].r, 1)}%</b></div>
            <div className="cr-riquadro"><span>Il peggiore, {nome(interi[0].k)}</span><b>{numero(interi[0].r, 1)}%</b></div>
          </>
        )}
      </div>
      <p className="cr-sotto cr-mesi-nota">
        {primoVero ? (
          <><span className="cr-mesi-cornice" aria-hidden="true" /> Con la cornice: ci sono giorni veri del {chi}, dal {giornoBreve(primoVero)}. Gli altri mesi
            sono un <b>calcolo sul passato</b>, non soldi guadagnati.</>
        ) : <>Tutto <b>calcolo sul passato</b>: il {chi} non ha ancora numeri suoi.</>}{' '}
        * Mese non intero.
      </p>
      <p className="cr-sotto cr-mesi-nota">
        Sotto ogni percentuale c&apos;è il <b>valore del portafoglio a fine mese</b> in dollari, partendo da 10.000 a gennaio 2021.{' '}
        {avviso ?? 'Le cifre molto grandi non sono realistiche: con tanti soldi i tuoi stessi ordini muoverebbero il prezzo.'}
      </p>
      {nota && <p className="cr-sotto cr-mesi-nota">{nota}</p>}
      </div>
    </div>
  );
}
