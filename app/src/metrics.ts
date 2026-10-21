/** Binary and severity agreement between two raters over the keys both have. */
export interface Pair { a: { toxic: boolean; severity: number }; b: { toxic: boolean; severity: number } }

export interface Stats {
  n: number; agree: number; kappa: number | null; tp: number; fp: number; fn: number; tn: number;
  precision: number | null; recall: number | null; f1: number | null; sevConf: number[][]; sevMae: number | null;
  sevExact: number | null;
}

const div = (x: number, y: number) => (y ? x / y : null);

/** a = reference (hand), b = prediction (model). */
export function compare(pairs: Pair[]): Stats {
  let tp = 0, fp = 0, fn = 0, tn = 0, absErr = 0, exact = 0;
  const sevConf = [0, 1, 2, 3].map(() => [0, 0, 0, 0]);
  for (const { a, b } of pairs) {
    if (a.toxic && b.toxic) tp++; else if (!a.toxic && b.toxic) fp++; else if (a.toxic && !b.toxic) fn++; else tn++;
    sevConf[clamp(a.severity)][clamp(b.severity)]++;
    absErr += Math.abs(a.severity - b.severity); exact += a.severity === b.severity ? 1 : 0;
  }
  const n = pairs.length;
  const po = div(tp + tn, n);
  const pe = n ? ((tp + fn) * (tp + fp) + (tn + fp) * (tn + fn)) / (n * n) : null;
  const kappa = po !== null && pe !== null && pe < 1 ? (po - pe) / (1 - pe) : null;
  const precision = div(tp, tp + fp), recall = div(tp, tp + fn);
  const f1 = precision !== null && recall !== null && precision + recall > 0 ? (2 * precision * recall) / (precision + recall) : null;
  return { n, agree: tp + tn, kappa, tp, fp, fn, tn, precision, recall, f1, sevConf, sevMae: div(absErr, n), sevExact: div(exact, n) };
}

const clamp = (s: number) => Math.max(0, Math.min(3, Math.round(s)));

export const pct = (x: number | null, digits = 0) => (x === null ? "–" : `${(x * 100).toFixed(digits)}%`);
export const num = (x: number | null, digits = 2) => (x === null ? "–" : x.toFixed(digits));
