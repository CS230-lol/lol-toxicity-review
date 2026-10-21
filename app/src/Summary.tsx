import { useMemo, useState } from "react";
import { compare, num, pct, type Pair, type Stats } from "./metrics";
import { type Game, type Labels, type LedgerTotals, type Results, isLabeled, runShort } from "./types";
import { SEV_CLS } from "./GameView";

// Mean typed all-chat lines per game in the 2026-10-18 release (120,292 lines / 10,390 games), for the $/1k games projection.
const RELEASE_LINES_PER_GAME = 120292 / 10390;

interface Props {
  games: Game[]; runs: string[]; results: Results; labels: Labels; ledger: LedgerTotals; texts: Record<string, string>;
  jump: (gid: number, seq: number) => void;
}

export default function Summary({ games, runs, results, labels, ledger, texts, jump }: Props) {
  const [filter, setFilter] = useState<"hand" | "models">("hand");
  const allKeys = useMemo(() => Object.keys(texts), [texts]);
  const labeledKeys = allKeys.filter((k) => isLabeled(labels[k]));
  const lab = (k: string) => labels[k] as Labels[string] & { toxic: boolean; severity: number };

  const vsHand = runs.map((r) => {
    const pairs: Pair[] = [];
    for (const k of labeledKeys) {
      const v = results[r]?.[k]?.verdict;
      if (v) pairs.push({ a: lab(k), b: v });
    }
    return { run: r, s: compare(pairs) };
  });
  const modelPairs: { a: string; b: string; s: Stats }[] = [];
  for (let i = 0; i < runs.length; i++) for (let j = i + 1; j < runs.length; j++) {
    const pairs: Pair[] = [];
    for (const k of allKeys) {
      const va = results[runs[i]]?.[k]?.verdict, vb = results[runs[j]]?.[k]?.verdict;
      if (va && vb) pairs.push({ a: va, b: vb });
    }
    modelPairs.push({ a: runs[i], b: runs[j], s: compare(pairs) });
  }

  const disagreements = allKeys.filter((k) => {
    const vs = runs.map((r) => results[r]?.[k]?.verdict).filter(Boolean);
    if (filter === "hand") return isLabeled(labels[k]) && vs.some((v) => v!.toxic !== labels[k].toxic);
    return vs.length > 1 && new Set(vs.map((v) => v!.toxic)).size > 1;
  });
  const gameOf = Object.fromEntries(games.map((g) => [g.game_id, g]));

  return (
    <div className="p-4 overflow-y-auto h-full space-y-6">
      <section>
        <h2 className="text-lg font-semibold mb-1">Models vs hand labels</h2>
        <p className="text-sm text-slate-500 mb-2">{labeledKeys.length} of {allKeys.length} lines hand-labeled ({labeledKeys.filter((k) => labels[k].toxic).length} toxic). Stats use lines that have both a hand label and a model verdict. "Toxic" is the positive class.</p>
        <div className="flex flex-wrap gap-4">
          {vsHand.map(({ run, s }) => <StatsCard key={run} title={run} s={s} refName="hand" />)}
        </div>
      </section>

      <section>
        <h2 className="text-lg font-semibold mb-1">Model vs model (all lines)</h2>
        <div className="flex flex-wrap gap-4">
          {modelPairs.map(({ a, b, s }) => <StatsCard key={a + b} title={`${a} vs ${b}`} s={s} refName={a} />)}
          {!modelPairs.length && <p className="text-sm text-slate-500">Needs at least two runs.</p>}
        </div>
      </section>

      <section>
        <h2 className="text-lg font-semibold mb-1">Cost and tokens</h2>
        <table className="text-sm bg-white border rounded">
          <thead className="text-slate-500 text-xs"><tr>
            {["run", "calls", "lines", "errors", "input", "cache write", "cache read", "output", "reasoning", "cache hit", "billed $", "API-equiv $", "equiv $/line", "equiv $/1k games*", "s/call"].map((h) => <th key={h} className="px-2 py-1 text-right first:text-left">{h}</th>)}
          </tr></thead>
          <tbody>
            {Object.entries(ledger).map(([run, t]) => {
              const totalIn = t.input + t.cache_write + t.cache_read;
              const perLine = t.lines ? t.api_equiv_usd / t.lines : 0;
              return (
                <tr key={run} className="border-t mono text-right">
                  <td className="px-2 py-1 text-left font-sans font-medium">{run}</td>
                  <td className="px-2">{t.calls}</td><td className="px-2">{t.lines}</td><td className="px-2">{t.errors}</td>
                  <td className="px-2">{t.input.toLocaleString()}</td><td className="px-2">{t.cache_write.toLocaleString()}</td>
                  <td className="px-2">{t.cache_read.toLocaleString()}</td><td className="px-2">{t.output.toLocaleString()}</td>
                  <td className="px-2">{t.reasoning ? t.reasoning.toLocaleString() : "–"}</td>
                  <td className="px-2">{pct(totalIn ? t.cache_read / totalIn : null)}</td>
                  <td className="px-2">${t.cost_usd.toFixed(4)}</td><td className="px-2">${t.api_equiv_usd.toFixed(4)}</td><td className="px-2">${perLine.toFixed(6)}</td>
                  <td className="px-2">${(perLine * RELEASE_LINES_PER_GAME * 1000).toFixed(2)}</td>
                  <td className="px-2">{t.calls ? (t.latency_s / t.calls).toFixed(1) : "–"}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
        <p className="text-xs text-slate-500 mt-1">* $/line × {RELEASE_LINES_PER_GAME.toFixed(1)} typed lines per game (release average) × 1000. Prefix length also grows with game length and pings, so treat it as a rough projection. Bedrock Haiku's output includes thinking tokens with no separate count; the claude CLI reports thinking tokens. CLI runs (claude -p, codex exec) make one call per game and bill to the subscription (billed $0). API-equiv uses each CLI's reported cost for Claude, and Luna's Bedrock rate for codex. Their input includes each CLI's fixed tool/system overhead (~8–15k tokens per call). Subagent and pasted runs have no usage and don't appear.</p>
      </section>

      <section>
        <div className="flex items-baseline gap-3 mb-1">
          <h2 className="text-lg font-semibold">Disagreements</h2>
          {(["hand", "models"] as const).map((f) => (
            <button key={f} onClick={() => setFilter(f)} className={`text-xs px-2 py-0.5 rounded-full border ${filter === f ? "bg-slate-800 text-white" : "bg-white"}`}>
              {f === "hand" ? "a model ≠ hand label" : "models disagree"}
            </button>
          ))}
          <span className="text-sm text-slate-500">{disagreements.length}</span>
        </div>
        <div className="bg-white border rounded divide-y">
          {disagreements.map((k) => {
            const [gid, seq] = k.split(":").map(Number);
            return (
              <button key={k} onClick={() => jump(gid, seq)} className="w-full text-left px-2 py-1 hover:bg-indigo-50 flex gap-2 items-center text-sm">
                <span className="text-xs text-slate-400 w-40 truncate">{gameOf[gid]?.why} · #{seq}</span>
                <span className="flex-1 truncate font-medium">{texts[k]}</span>
                {isLabeled(labels[k]) && <span className={`text-xs px-1.5 rounded ${SEV_CLS[lab(k).severity]}`}>hand {lab(k).severity}</span>}
                {runs.map((r) => {
                  const v = results[r]?.[k]?.verdict;
                  return <span key={r} className={`text-xs px-1.5 rounded ${v ? SEV_CLS[v.severity] : "bg-slate-100"}`}>{runShort(r)} {v ? v.severity : "–"}</span>;
                })}
              </button>
            );
          })}
          {!disagreements.length && <div className="px-2 py-2 text-sm text-slate-500">None.</div>}
        </div>
      </section>
    </div>
  );
}

function StatsCard({ title, s, refName }: { title: string; s: Stats; refName: string }) {
  return (
    <div className="bg-white border rounded p-3 text-sm min-w-72">
      <div className="font-semibold mb-1">{title} <span className="text-slate-400 font-normal">n={s.n}</span></div>
      <div className="grid grid-cols-2 gap-x-4 mono text-[13px]">
        <span>agreement</span><span className="text-right">{pct(s.n ? s.agree / s.n : null, 1)}</span>
        <span>Cohen's κ</span><span className="text-right">{num(s.kappa)}</span>
        <span>precision</span><span className="text-right">{pct(s.precision, 1)}</span>
        <span>recall</span><span className="text-right">{pct(s.recall, 1)}</span>
        <span>F1</span><span className="text-right">{num(s.f1)}</span>
        <span>TP/FP/FN/TN</span><span className="text-right">{s.tp}/{s.fp}/{s.fn}/{s.tn}</span>
        <span>severity exact</span><span className="text-right">{pct(s.sevExact, 1)}</span>
        <span>severity MAE</span><span className="text-right">{num(s.sevMae)}</span>
      </div>
      <table className="mt-2 mono text-xs">
        <thead><tr><td className="pr-1 text-slate-400">{refName}↓ / pred→</td>{[0, 1, 2, 3].map((i) => <td key={i} className="px-1.5 text-center text-slate-500">{i}</td>)}</tr></thead>
        <tbody>
          {s.sevConf.map((row, i) => (
            <tr key={i}><td className="text-slate-500 text-right pr-2">{i}</td>
              {row.map((c, j) => <td key={j} className={`px-1.5 text-center ${i === j ? "bg-emerald-100" : c ? "bg-orange-50" : ""}`}>{c || "·"}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
