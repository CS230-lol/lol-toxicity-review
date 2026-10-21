# Bedrock notes (us-west-2, account CS230-TIJA), 2026-10-20

## Access

- Profiles: `us.anthropic.claude-haiku-5-5` and `us.openai.gpt-6-luna` (also `global.*`). Both are SYSTEM_DEFINED and ACTIVE.
- At first both returned 403 "not available for this account" while Haiku 4.5 and gpt-oss worked. `get-foundation-model-availability`
  showed `agreementAvailability: NOT_AVAILABLE`. Each model has a pay-as-you-go Marketplace offer that has to be accepted first.
  With the user's OK (2026-10-20) I ran
  `aws bedrock create-foundation-model-agreement --model-id <id> --offer-token <from list-foundation-model-agreement-offers>`
  for both: haiku `offer-u3aih6zr7uw5u` and luna `offer-gmo53nkzc5or6`. Status went PENDING → AVAILABLE in about a minute.
- `get-use-case-for-model-access` says the Anthropic use-case form was never filled in for this account. (Haiku 4.5 works anyway.)

## Prices (USD per 1M tokens, from the offers' rate cards, standard tier)

| | input | cache write | cache read | output |
|---|---|---|---|---|
| `us.` profile, both models | 0.11 | 0.1375 (Haiku 5-min / Luna 30-min TTL) | 0.011 | 0.55 |
| `global.` profile, both models | 0.10 | 0.125 | 0.01 | 0.50 |

The brief's $0.10 / $0.01 / $0.50 are the `global.` numbers. The `us.` profile we use is 10% more.

## Claude Haiku 5.5

- The Mantle endpoint (`AnthropicBedrockMantle`) returns 404 "model does not exist" for both `anthropic.claude-haiku-5-5` and
  `us.anthropic.claude-haiku-5-5`, so we use `AnthropicBedrock` (bedrock-runtime InvokeModel) with the `us.` profile.
- Thinking: `budget_tokens` is rejected on Haiku 5.5. We use `thinking: {type: "adaptive", display: "summarized"}` plus
  `output_config.effort: "low"`. Without `display: "summarized"` the thinking text comes back empty. Usage has no separate
  thinking-token count: `output_tokens` includes the thinking.
- Prompt cache: `cache_control` on the system rubric and on the last events block. Minimum cacheable prefix is 512 tokens.
- Structured output: `output_config.format` (json_schema).

## GPT-6 Luna

- Called via bedrock-runtime `POST /openai/v1/responses`, SigV4 (service `bedrock`). In us-west-2 Luna is only on
  bedrock-runtime with the `us.`/`global.` profile; Mantle has it in us-east-1 only.
- `reasoning: {effort: "low", summary: "auto"}`. Accepted efforts: none/low/medium/high/xhigh/max (the default is medium).
  Raw reasoning stays hidden; you get a summary only (Responses, Converse) or nothing (Chat Completions).
- Structured output: `text.format: {type: "json_schema", strict: true}`.
- Prompt cache: implicit by default. We add explicit `prompt_cache_breakpoint: {mode: "explicit"}` on the rubric and on the
  last events part. Minimum prefix is 1,024 tokens, at most 4 writes per request. Usage: `input_tokens_details.cached_tokens`,
  `cache_write_tokens`, `output_tokens_details.reasoning_tokens`.

(Findings from the actual runs are appended below.)

## Still blocked after the agreements (2026-10-20 17:28 PT)

- 6+ minutes after both agreements read AVAILABLE (and authorization, entitlement and region all AVAILABLE), every call to
  `us.anthropic.claude-haiku-5-5` and `us.openai.gpt-6-luna` still returns 403 "<model> is not available for this account …
  contact AWS Sales". The account is on the PAID plan. Haiku 4.5 and gpt-oss work.
- Service Quotas (us-west-2) show an account-level restriction:

  | Quota | Code | Account | AWS default |
  |---|---|---|---|
  | Cross-region tokens/min, Claude Haiku 5.5 | L-47520EB7 | **0** | 10,000,000 |
  | Global cross-region tokens/min, Claude Haiku 5.5 | L-F26CA8D1 | **0** | 10,000,000 |
  | Cross-region tokens/min, GPT-6 Luna | L-AB39D760 | 4,000,000 | 4,000,000 |
  | Global cross-region tokens/day, GPT-6 Luna | L-C0FA489B | 216,000,000 | 5,760,000,000 |
  | Model invocation max tokens/day, GPT-6 Luna | L-F3D482FA | 108,000,000 | 2,880,000,000 |

- AWS documents this message as an extra per-account access check that Marketplace agreements don't grant
  (https://docs.aws.amazon.com/bedrock/latest/userguide/model-access.html). AWS can lower an account's defaults based on
  account age, usage and payment history (https://docs.aws.amazon.com/bedrock/latest/userguide/quotas.html). Community cases
  with the same message were cleared through an AWS Support case. Quota-increase requests alone got template denials.
- The Anthropic one-time use-case form has never been submitted. AWS says it's required before using Anthropic models. A
  missing form normally returns `FTUFormNotFilled`, though, so it is likely not the (only) cause.

## Interim runs through the local CLIs (2026-10-20; runs renamed from claude-haiku / codex-luna-low)

All runs used the same rubric, one whole-game prompt per call ("judge each line only from what came before it"), 633/633
lines, 0 errors or parse failures, and 0 toxic/severity mismatches. None of it was billed to AWS.

| run | how | toxic lines | sev 0/1/2/3 | tokens in / out | API-equiv $ | ≈ $/1k games |
|---|---|---|---|---|---|---|
| haiku-low | `claude -p --model haiku --effort low`, rubric as `--system-prompt`, `--json-schema` | 288 | 345/241/46/1 | 603k (34% cache reads) / 135k (43k thinking) | 0.149 | 2.73 |
| luna-low | `codex exec -m gpt-6-luna` effort low, rubric as `model_instructions_file`, `--output-schema` | 249 | 384/184/57/8 | 744k (28% cached) / 43k (0 reasoning) | 0.084 (Luna Bedrock rate) | 1.54 |
| sonnet-low | `claude -p --model sonnet --effort low`, same setup as haiku-low | 283 | 350/235/46/2 | 478k (21% cache reads) / 52k | 2.045 | 37.40 |
| sol-low | `codex exec -m gpt-6-sol` effort low, same setup as luna-low | 278 | 355/211/63/4 | 740k (40% cached) / 44k (4k reasoning) | 1.520 (Sol Bedrock rate) | 27.79 |

- Toxic yes/no agreement: haiku vs luna 80.6%, haiku vs sol 80.7%, haiku vs sonnet 83.4%, luna vs sonnet 83.9%,
  sol vs sonnet 86.6%, luna vs sol 87.2%. Severity exact: 75–82%. The two GPT-6 models agree most with each other.
- Codex on the ChatGPT account offers gpt-6-luna, gpt-6-sol, gpt-6.1-sol and gpt-6-astra, but no gpt-6-terra (400). A
  terra-low run on gpt-5.6-terra was started and then deleted, since it isn't GPT-6. Bedrock rates per 1M tokens (in / out):
  Luna $0.11 / $0.55, Sol and 6.1-Sol $2.20 / $11, Astra $11 / $55.
- Two Claude Code subagent runs (Haiku, Sonnet; 5–6 games per context, rubric read from a file) were also made and then
  removed at the user's request (they are in git history). The Haiku subagent agreed with haiku-low (then called claude-haiku) on 87.8% of lines.
  All 77 disagreements were severity 0 vs 1, so the mild band is where setup and sampling noise show up.
- Luna alone rates disability mockery ("palsy", "walter jr") and crude "your mom" sexual taunts as severity 3/slur. The
  Claude run gives them 1–2. The rubric lists ableist slurs under 3, so this is a rubric ambiguity worth settling with hand labels.
- About 40–50% of lines get toxic=true, mostly severity 1 (taunts, "ez", light blame). The sample is skewed toward chatty and
  flagged games. Severity 1 may be too low a bar for "could make a player want to stop playing"; hand labels will tell.
- The CLIs add fixed overhead per call: codex about 15k input tokens of tool and environment context even with
  `--ignore-user-config` and our instructions file; claude about 8k. The claude CLI writes its cache with a 1-hour TTL (2×
  write price), which is in its cost figure. Codex at effort low reported 0 reasoning tokens.
- Codex prints enterprise-policy warnings (`windows.sandbox`, `approval_policy` falling back to required values); harmless.
- Bedrock: the 20-minute retry loop after the agreements never got a 200. The Support API needs a Premium plan
  (`SubscriptionRequiredException` on CreateCase), so a case would have to be filed in the console. Not pursued: the models
  run through the local claude and codex CLIs instead.
