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
