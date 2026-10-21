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
