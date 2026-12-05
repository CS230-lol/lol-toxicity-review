# Porting Kev to a Llama Backbone: Plan

Nov 18, 2026 · @Someone

## Goal and scope

The port delivers a Kev checkpoint (LoRA adapter + pointer head + calibration temperature) trained on a Llama backbone, evaluated against the published Qwen-based Kev models. Do it in two stages: Llama-3.2-3B first, then Llama-3.1-8B.

| Stage | Base model | Hidden size | Why |
| --- | --- | --- | --- |
| 1 | meta-llama/Llama-3.2-3B | 3,072 | Same head width as Kev-4B, fits the default fp32 recipe on a 45 GB L40S, runs take 1.5–2.5 h. Use it to debug the port cheaply. |
| 2 | meta-llama/Llama-3.1-8B | 4,096 | Stronger knowledge, comparable to Kev-8B/9B. Needs bf16 base weights on an L40S, or an H100. |

Success criteria:

- The port trains end to end with the published recipe and no code paths still tied to Qwen.
- Packed (block-causal) and per-row forward passes give the same option scores to within bf16 tolerance.
- On the repo’s held-out suites, the 8B port is within a few points of the Qwen Kev model of similar size, or better.
- Probabilities are calibrated after temperature fitting (expected calibration error no worse than the Qwen checkpoint).

Use the base (non-Instruct) checkpoints, as Kev does with Qwen. Out of scope: full DeepSeek-V2/V3 (different attention and MoE module names), and changes to the training data.

## What changes with the backbone

Kev’s backbone code is mostly architecture-neutral, so a Llama port is a handful of targeted changes rather than a rewrite. `DecisionModel` loads any `AutoModelForCausalLM`, drops the vocab head, wraps it in a PEFT LoRA, and reads `<decide>` and `</opt>` hidden states into a 256-dimension pointer head sized from `config.hidden_size`. Llama is attention-only, so `is_hybrid()` returns false and records run in the faster packed block-causal form.

| Component | Qwen3.5 Kev today | Llama port | Action |
| --- | --- | --- | --- |
| Delimiter tokens (`SPECIAL` in `kev/model.py`) | Reuses 5 rare Qwen tokens (`<\|fim_prefix\|>`, `<\|box_start\|>`…) | Those tokens do not exist in the Llama 3 tokenizer | Map to 5 Llama reserved tokens; train their embeddings |
| Pad token | Defined by the Qwen tokenizer | Llama 3 base defines none; code falls back to id 0 | Set explicitly to `<\|finetune_right_pad_id\|>` |
| LoRA targets | Attention + MLP + DeltaNet projections | Attention + MLP only (`q/k/v/o_proj`, `gate/up/down_proj`) | None: the `all` set already matches Llama names |
| Forward form | Row form (DeltaNet cannot follow the mask) | Packed block-causal mask via SDPA | Verify parity (Phase 2) |
| Pointer head input | 2,560–3,072 dims | 3,072 (3B) or 4,096 (8B) | None: sized from config; train from scratch |
| Base pin | Suite manifest pins Qwen revisions | Not pinned | Pass `--base_revision` |
| Context admission | Suite records admitted under Qwen tokenizers | Llama counts tokens differently | Pre-scan for overflow (Phase 1) |
| Apple Silicon serving | MLX backend | MLX path is Qwen3.5-only | Serve with the torch backend |

## Phase 0: Environment setup (day 1, plus quota wait)

Start the quota request and the Llama license request on day 1; both gate everything else.

- [ ] Accept the Meta Llama license on the Hugging Face model pages for both bases, and create an HF read token. Kev also downloads its training partition from the `jaredpalmer/kev-suites` dataset on first use, so the instance needs HF access.
- [ ] Request EC2 quota: “Running On-Demand G and VT instances” ≥ 8 vCPUs for g6e.2xlarge, and “Running On-Demand P instances” ≥ 16 vCPUs if you want p5.4xlarge for the 8B fp32 run.
- [ ] Launch g6e.2xlarge with an NVIDIA Deep Learning Base AMI (Ubuntu). Attach a 200 GB gp3 EBS volume for the repo, HF cache and runs.
- [ ] Use on-demand, not spot. `--resume` in `kev.train` only works for full-weight runs, so an interrupted LoRA run restarts from zero.

The repo pins Python 3.12–3.13, `torch>=2.6,<2.9`, `transformers>=5.17,<6` and `peft>=0.21`, managed with `uv`:

```bash
git clone https://github.com/jaredpalmer/kev && cd kev
curl -LsSf https://astral.sh/uv/install.sh | sh
uv sync
export HF_TOKEN=hf_...  HF_HOME=/data/hf   # /data = the EBS volume
# pin the base commits for --base_revision
uv run python -c "from huggingface_hub import model_info as m; [print(n, m(n).sha) for n in ('meta-llama/Llama-3.2-3B','meta-llama/Llama-3.1-8B')]"
# baseline: the repo's own smoke run must pass before any change (~1 min)
uv run python -m kev.train --n_per_source 40 --accum 4 --out runs/smoke
```

## Phase 1: Code changes (days 2–3)

Three real code changes, one data check, and the right flags. Everything else (LoRA targets, head sizing, mask) already works for Llama. Work on a branch and keep Qwen behavior bit-identical.

1. **Delimiter tokens.** `kev/model.py` hard-codes five Qwen tokens in `SPECIAL`, used in `encode()` and in the LoRA `trainable_token_indices`. Llama 3 has none of them, so `convert_tokens_to_ids` returns `None`. Pick the delimiter set from the tokenizer:

   ```python
   SPECIAL = ["<|fim_prefix|>", "<|fim_middle|>", "<|box_start|>", "<|box_end|>", "<|fim_suffix|>"]
   # Llama 3.1/3.2 reserved tokens (state, q, opt, /opt, decide). Their embeddings are untrained: use --special_embeddings 1
   LLAMA_SPECIAL = [f"<|reserved_special_token_{i}|>" for i in range(10, 15)]
   _DELIMS = {}
   
   def special_tokens(tok):
       if id(tok) not in _DELIMS:
           vocab = tok.get_vocab()
           found = next((s for s in (SPECIAL, LLAMA_SPECIAL) if all(t in vocab for t in s)), None)
           if found is None: raise ValueError(f"no delimiter set for {tok.name_or_path}")
           _DELIMS[id(tok)] = found
       return _DELIMS[id(tok)]
   ```

   Replace `SPECIAL` with `special_tokens(tok)` at the three call sites (two in `encode()`, one in `DecisionModel.__init__`). The input sanitizer `user_tokens()` already rewrites any `<|name|>` string, so user text still cannot forge Llama delimiters.
2. **Pad token.** Make `pad_id()` return `<|finetune_right_pad_id|>` when the tokenizer has no pad. Pads are masked keys, so id 0 is harmless, but an explicit pad avoids surprises in logs and tests.
3. **BOS token (Llama only).** Llama is trained with `<|begin_of_text|>` first, and Kev’s encoder never adds it. Prepend `tok.bos_token_id` to the state when the delimiter set is `LLAMA_SPECIAL`, and subtract one from the state budget. Gate it on the Llama set so Qwen encodings stay unchanged; Phase 3 ablates it.
4. **Context pre-scan.** `decision-v7` records were admitted under Qwen tokenizers, and `kev.train` only re-filters on-the-fly records, not frozen suites. A Llama-tokenized branch over the limit raises `ContextOverflow` mid-epoch. Count them first:

   ```python
   from kev.suite import load_split; from kev.data import materialize
   from kev.model import fits, load_tokenizer, training_context
   tok = load_tokenizer("meta-llama/Llama-3.1-8B", revision=REV)
   c = training_context(); c["max_branch"] -= 64   # the suite's admission headroom for augmentation
   recs = load_split("evals/v7/decision-v7", "train")
   print(sum(not fits(materialize(r), tok, **c) for r in recs), "of", len(recs), "overflow")
   ```

   If any overflow, extend the existing filter in `kev/train.py` (`if not manifest or a.data:`) to also run when the base is not pinned by the suite manifest, and log how many were dropped.
5. **Flags, no code.** `--base_revision <sha>` (the suite does not pin Llama), `--special_embeddings 1` (train the five reserved-token rows), and `--weights_dtype bf16` for the 8B on an L40S. LoRA and the head stay fp32 either way.

## Phase 2: Verify before training (days 3–4)

The gate for Phase 3 is packed-versus-row parity on Llama. A mask bug does not crash; it silently lets questions see each other, and every later number is wrong. Use Llama-3.2-1B for these checks: same tokenizer as the 3B, and fast on CPU or one GPU.

- [ ] **Regression.** `uv run pytest tests/test_unit.py tests/test_model.py` passes unchanged, so Qwen behavior is intact.
- [ ] **Delimiters.** Encode one record with the Llama tokenizer. Every `decide_idx` points at `<|reserved_special_token_14|>`, every `opt_idx` at token 13, and a state containing the literal text `<|reserved_special_token_14|>` produces no delimiter ids.
- [ ] **Packed = rows.** Copy `test_rows_match_packed` in `tests/test_model.py` with `meta-llama/Llama-3.2-1B`. Packed and row probabilities must agree within 1e-4 in fp32, on CPU and on CUDA (SDPA). If CUDA fails, check that transformers did not select an attention backend that ignores 4D float masks.
- [ ] **Smoke train.** `uv run python -m kev.train --base meta-llama/Llama-3.2-1B --base_revision <sha> --n_per_source 40 --accum 4 --special_embeddings 1 --device cuda --out runs/llama-smoke` finishes and writes a checkpoint that `kev.benchmark` can load.
- [ ] **Overfit.** Train the 1B on a tiny set (`--n_per_source 8 --epochs 20`). Training accuracy should approach 100%. If not, the head, LoRA or delimiter wiring is broken.
- [ ] **Speed and memory probe.** On the real instance, run the Phase 3 command with `--max_steps 50`. Record seconds per step and peak memory, then extrapolate the full run time before committing to it.

## Phase 3: Training runs (days 4–6)

Use the released Kev-4B recipe unchanged except for the Llama flags, so differences in results come from the backbone. Pick winners on the `decision-v7` development partition only; the test partition stays locked until Phase 4.

```bash
# R1: Llama-3.2-3B, released recipe (g6e.2xlarge, fp32 frozen weights fit in 45 GB)
nohup uv run python -m kev.train --suite evals/v7/decision-v7 \
  --base meta-llama/Llama-3.2-3B --base_revision <sha> \
  --epochs 2 --lr 5e-5 --batch 4 --accum 2 --dtype bf16 --checkpointing 1 \
  --p_none_pair 0.25 --special_embeddings 1 --device cuda --out runs/llama-3b-r1 > r1.log 2>&1 &

# score a run on the development partition
uv run python -m kev.benchmark --run runs/llama-3b-r1 --suite evals/v7/decision-v7 --out runs/llama-3b-r1/dev
```

| Run | Base | Change from R1 | Instance | Est. time |
| --- | --- | --- | --- | --- |
| R1 | Llama-3.2-3B | Released recipe, BOS on | g6e.2xlarge | 1.5–2.5 h |
| R2 | Llama-3.2-3B | BOS off (ablation) | g6e.2xlarge | 1.5–2.5 h |
| R3 | Llama-3.2-3B | `--lr 1e-4` (optional) | g6e.2xlarge | 1.5–2.5 h |
| R4 | Llama-3.1-8B | Best of R1–R3, plus `--weights_dtype bf16` | g6e.2xlarge | 3–5 h |
| R4 alt | Llama-3.1-8B | Best of R1–R3, fp32 weights (exact recipe) | p5.4xlarge | 1.5–2 h |

Times are estimates from the published H100 runs; replace them with the Phase 2 probe numbers. Copy each `runs/<name>` directory to S3 when it finishes, because the instance’s local NVMe is wiped on stop. The released models also get short follow-up fine-tunes through `--init_from`; treat those as optional after the base port works.

## Phase 4: Calibration and evaluation (days 6–7)

Compare the Llama-3.1-8B port against the Qwen3-based Kev-8B (`docs/model-cards/kev-8b-qwen3.md`). It is the fairest baseline: also attention-only, same recipe (two epochs, LoRA r16, lr 5e-5), about 70 minutes on one H100. The current Qwen3.5 models add four follow-up fine-tuning stages, so they are not a like-for-like target. Compare the 3B port against the Qwen3-based Kev-4B the same way.

1. **Fit the temperature on held-out datasets.** `scripts/calibrate_checkpoint.py` writes one temperature into `head.pt`. It refuses rows from the checkpoint’s own training suite by default, and the Kev-8B card notes that an in-domain temperature does not transfer. `transfer-v4` (QNLI, SciQ, PAWS, MMLU and other sources never trained on) ships a public calibration partition, so fit there:

   ```bash
   uv run python -m kev.benchmark --run runs/llama-8b-r4 --suite evals/v4/transfer-v4 --split calibration --out runs/llama-8b-r4/t4-cal
   uv run python scripts/calibrate_checkpoint.py --run runs/llama-8b-r4 --rows runs/llama-8b-r4/t4-cal/rows.json
   ```
2. **Score the development partitions** with `KEV_DTYPE=fp32` (the exact path the model cards use).
3. **Read each test partition once**, at the end, with `--allow-test`. Never use test results to pick between runs.

| Suite | What it measures | Access |
| --- | --- | --- |
| `evals/v7/decision-v7` development | In-distribution accuracy | Public, in the repo |
| `evals/v4/transfer-v4` development | Out-of-domain accuracy and ECE (Kev-8B: 0.796) | Public, in the repo |
| `evals/hard-v1` development | Rule, date and arithmetic skills | Public, in the repo |
| `breadth-v1`, `tasksource-heldout-v1`, `ood-v2` | Held-out datasets and task families | Private mirror (`jaredpalmer/kev-private-evals`); ask the author or skip |

Re-score the Qwen baseline yourself in the same checkout so both models see identical items. Report paired differences with the repo’s bootstrap intervals, not single numbers.

## Phase 5: Packaging and serving (day 8)

A finished port is a checkpoint directory: the LoRA adapter, `head.pt` (pointer head weights plus the fitted temperature) and metadata recording the base, its revision, `special_embeddings` and `weights_dtype`. Loaders read that metadata, so the Llama base is fetched automatically at load time.

- [ ] Serve with the torch backend: `kev.serve` on CUDA (or MPS on a Mac). The MLX backend only supports Qwen3.5. CUDA graphs only apply to hybrid backbones, so Llama uses the eager path.
- [ ] Expect the adapter to stay unmerged at load time: `kev/checkpoint.py` skips merging adapters with trained token embeddings.
- [ ] Write a model card modeled on `docs/model-cards/kev-8b-qwen3.md`: base and revision, recipe, every Phase 4 number with its suite.
- [ ] Licensing: Kev’s code is Apache-2.0, but the adapter is derived from Llama, so the Llama 3.1/3.2 Community License applies to any release. It requires “Built with Llama” attribution and a model name that starts with “Llama” (for example `Llama-Kev-8B`). Read the license before publishing.
- [ ] Upload to the Hub privately first (`kev/publish.py`), and load it back on a clean machine before making it public.

## Timeline and budget

Plan on about eight working days and under $100 of on-demand GPU time on the g6e.2xlarge path. The EC2 quota wait (3–7 business days for P5, often shorter for G instances) can overlap Phase 1, since the code changes need no GPU.

&#91;embedded content: port plan · 6 phases, 2 gates\]

The parity gate is the one that matters most: it is cheap to run and protects every paid run after it.

| Line item | Instance | Instance hours | Cost (USD, on-demand) |
| --- | --- | --- | --- |
| Phases 0–2: setup, tests, smoke and overfit runs, probes | g6e.2xlarge at $2.24/h | \~10 | \~$22 |
| R1–R3: three 3B runs | g6e.2xlarge | 4.5–7.5 | $10–17 |
| R4: one 8B run, bf16 weights | g6e.2xlarge | 3–5 | $7–11 |
| Phase 4: calibration and scoring, ports plus Qwen baselines | g6e.2xlarge | \~6 | \~$13 |
| 200 GB gp3 EBS volume, one month | — | — | \~$16 |
| **Total, g6e path** |  | **\~24–29** | **\~$70–80** |
| Optional: R4 alt, 8B with fp32 weights | p5.4xlarge at $6.88/h | 1.5–2 | $10–14 |

Hours are estimates scaled from published H100 runs; the instance is assumed stopped between jobs. Replace them with the Phase 2 probe numbers. Prices: [g6e.2xlarge](https://idlefy.com/cloud-costs/aws/g6e.2xlarge/) and [p5.4xlarge](https://www.thundercompute.com/blog/aws-p5-vs-thunder-compute) us-east-1 on-demand rates, checked Nov 2026; confirm on the AWS pricing page before you budget.

## Risks and mitigations

The two risks most likely to waste a run are a silent mask bug and untrained delimiter embeddings; Phase 2 exists to catch both before any paid training.

| Risk | How you notice | Mitigation |
| --- | --- | --- |
| Packed mask not honored by the attention backend | Packed and row probabilities disagree; dev accuracy oddly high on multi-question records | Phase 2 parity test on CUDA; force `attn="sdpa"` |
| Reserved-token embeddings untrained in Llama 3 | Loss stalls or NaNs early; overfit test fails | `--special_embeddings 1`; if needed, initialize the 5 rows from the mean embedding |
| Missing BOS hurts Llama | R2 (BOS off) beats R1 or both lag the Qwen baseline | Keep the BOS change; compare R1 vs R2 on dev |
| Branch overflow under the Llama tokenizer | `ContextOverflow` mid-epoch | Phase 1 pre-scan; filter and log dropped records |
| 8B does not fit on the L40S | CUDA out-of-memory in the probe | `--weights_dtype bf16`, then `--batch 2 --accum 4`; or move to p5.4xlarge |
| Run lost to instance stop | Empty or partial `runs/` directory | On-demand instances (LoRA runs cannot resume); sync `runs/` to S3 |
| Port trails the Qwen baseline | Paired deltas below zero on transfer-v4 and hard-v1 | Expected on knowledge-light suites; try lr 1e-4 at 3B, then accept or stop |
| Llama license terms for release | — | Name and attribution per the Community License; check before publishing |
