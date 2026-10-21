import { defineConfig, type Plugin } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import fs from "node:fs";
import path from "node:path";

const ROOT = __dirname;
const PILOT = path.join(ROOT, "data", "pilot");
const RESULTS = path.join(ROOT, "results");
const LABELS = path.join(ROOT, "labels.json");

const readJson = (f: string, dflt: unknown) => (fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, "utf8")) : dflt);

/** results/<run>/<game>/<seq>.json -> {run: {"game:seq": slim result}} */
function loadResults() {
  const out: Record<string, Record<string, unknown>> = {};
  if (!fs.existsSync(RESULTS)) return out;
  for (const run of fs.readdirSync(RESULTS)) {
    const rd = path.join(RESULTS, run);
    if (!fs.statSync(rd).isDirectory()) continue;
    const m: Record<string, unknown> = (out[run] = {});
    for (const gid of fs.readdirSync(rd)) {
      const gd = path.join(rd, gid);
      if (!fs.statSync(gd).isDirectory()) continue;
      for (const f of fs.readdirSync(gd)) {
        if (!f.endsWith(".json")) continue;
        const r = JSON.parse(fs.readFileSync(path.join(gd, f), "utf8"));
        m[`${r.game_id}:${r.seq}`] = {
          verdict: r.verdict ?? null, reasoning: r.reasoning ?? "", error: r.error ?? null,
          usage: r.usage, cost_usd: r.cost_usd, latency_s: r.latency_s,
        };
      }
    }
  }
  return out;
}

/** results/ledger.jsonl -> per-run totals (every billed call, including errors) */
/** results/ledger.jsonl (Bedrock, one row per line, billed) + results/cli_ledger.jsonl (claude/codex CLI, one row per
 *  game, subscription: cost 0, api_equiv_usd = what the same tokens would cost on the API) -> per-run totals */
function loadLedger() {
  const runs: Record<string, Record<string, number>> = {};
  for (const name of ["ledger.jsonl", "cli_ledger.jsonl"]) {
    const f = path.join(RESULTS, name);
    if (!fs.existsSync(f)) continue;
    for (const line of fs.readFileSync(f, "utf8").split("\n")) {
      if (!line.trim()) continue;
      const r = JSON.parse(line);
      const t = (runs[r.run] ??= { calls: 0, lines: 0, errors: 0, cost_usd: 0, api_equiv_usd: 0, input: 0, cache_write: 0, cache_read: 0, output: 0, reasoning: 0, latency_s: 0 });
      t.calls++; t.lines += r.lines ?? 1; if (r.error) t.errors++;
      t.cost_usd += r.cost_usd ?? 0; t.api_equiv_usd += r.api_equiv_usd ?? r.cost_usd ?? 0; t.latency_s += r.latency_s ?? 0;
      for (const k of ["input", "cache_write", "cache_read", "output", "reasoning"]) t[k] += r.usage?.[k] ?? 0;
    }
  }
  return runs;
}

function api(): Plugin {
  return {
    name: "pilot-api",
    configureServer(server) {
      server.middlewares.use("/api", (req, res) => {
        const send = (body: unknown, code = 200) => {
          res.statusCode = code; res.setHeader("Content-Type", "application/json"); res.end(JSON.stringify(body));
        };
        try {
          const url = req.url ?? "/";
          if (req.method === "GET" && url === "/games") return send(readJson(path.join(PILOT, "games.json"), []));
          const ev = url.match(/^\/events\/(\d+)$/);
          if (req.method === "GET" && ev) return send(readJson(path.join(PILOT, "events", `${ev[1]}.json`), []));
          if (req.method === "GET" && url === "/chats") {
            // every chat line as "game:seq" -> text, for counts and the disagreement list
            const out: Record<string, string> = {};
            for (const g of readJson(path.join(PILOT, "games.json"), []) as { game_id: number }[])
              for (const e of readJson(path.join(PILOT, "events", `${g.game_id}.json`), []) as { type: string; seq: number; text: string }[])
                if (e.type === "chat") out[`${g.game_id}:${e.seq}`] = e.text;
            return send(out);
          }
          if (req.method === "GET" && url === "/results") return send(loadResults());
          if (req.method === "GET" && url === "/ledger") return send(loadLedger());
          if (req.method === "GET" && url === "/labels") return send(readJson(LABELS, {}));
          if (req.method === "POST" && url === "/labels") {
            let body = "";
            req.on("data", (c) => (body += c));
            req.on("end", () => {
              // body: {key: "game:seq", label: {...} | null}; merged into the file so two tabs can't clobber each other
              const { key, label } = JSON.parse(body);
              const labels = readJson(LABELS, {}) as Record<string, unknown>;
              if (label) labels[key] = label; else delete labels[key];
              const sorted = Object.fromEntries(Object.entries(labels).sort(([a], [b]) => a.localeCompare(b)));
              fs.writeFileSync(LABELS + ".tmp", JSON.stringify(sorted, null, 1) + "\n");
              fs.renameSync(LABELS + ".tmp", LABELS);
              send({ ok: true, n: Object.keys(sorted).length });
            });
            return;
          }
          send({ error: "not found" }, 404);
        } catch (e) {
          send({ error: String(e) }, 500);
        }
      });
    },
  };
}

export default defineConfig({
  root: "app",
  plugins: [react(), tailwindcss(), api()],
  server: { port: 5178, host: "127.0.0.1" },
});
