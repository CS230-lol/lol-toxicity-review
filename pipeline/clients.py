"""One call per chat line. Each client returns {verdict, raw, reasoning, usage{input, cache_write, cache_read, output,
reasoning}, stop, error}. Credentials come from the environment (run under `aws-vault exec CS230-TIJA --no-session --`)."""
import json, re, time
import boto3, httpx
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest
from anthropic import AnthropicBedrock, APIStatusError

from .prompt import RUBRIC, SCHEMA

REGION = "us-west-2"


def parse_verdict(text):
    """JSON object from model text (tolerates code fences / leading prose). Raises ValueError."""
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m: raise ValueError("no JSON object in output")
    v = json.loads(m.group(0))
    missing = [k for k in SCHEMA["required"] if k not in v]
    if missing: raise ValueError(f"missing {missing}")
    v["severity"] = int(v["severity"]); v["toxic"] = bool(v["toxic"])
    return v


class Haiku:
    """Claude Haiku 5.5 through bedrock-runtime InvokeModel (the Mantle endpoint has no Haiku 5.5). Adaptive thinking at
    effort low with summarized display; budget_tokens is rejected on this model."""
    key = "haiku"
    model = "us.anthropic.claude-haiku-5-5"

    def __init__(self, effort="low", structured=True):
        self.c = AnthropicBedrock(aws_region=REGION, max_retries=4)
        self.effort, self.structured = effort, structured

    def call(self, roster, chunks, question):
        content = [{"type": "text", "text": roster}]
        content += [{"type": "text", "text": c} for c in chunks]
        content[-1]["cache_control"] = {"type": "ephemeral"}      # read last line's entry, write this one
        content.append({"type": "text", "text": question})
        oc = {"effort": self.effort}
        if self.structured: oc["format"] = {"type": "json_schema", "schema": SCHEMA}
        kw = dict(model=self.model, max_tokens=4000, thinking={"type": "adaptive", "display": "summarized"},
                  output_config=oc, system=[{"type": "text", "text": RUBRIC, "cache_control": {"type": "ephemeral"}}],
                  messages=[{"role": "user", "content": content}])
        t0 = time.time()
        r = self.c.messages.create(**kw)
        u = r.usage
        out = {"latency_s": round(time.time() - t0, 2), "stop": r.stop_reason, "model_id": r.model,
               "usage": {"input": u.input_tokens, "cache_write": u.cache_creation_input_tokens or 0,
                         "cache_read": u.cache_read_input_tokens or 0, "output": u.output_tokens, "reasoning": None},
               "reasoning": "\n\n".join(b.thinking for b in r.content if b.type == "thinking" and b.thinking),
               "raw": "".join(b.text for b in r.content if b.type == "text")}
        if r.stop_reason == "refusal":
            out["error"] = f"refusal: {getattr(r, 'stop_details', None)}"
        else:
            try: out["verdict"] = parse_verdict(out["raw"])
            except Exception as e: out["error"] = f"parse: {e}"
        return out


class Luna:
    """GPT-6 Luna through the bedrock-runtime OpenAI Responses endpoint, SigV4-signed. Reasoning effort + summary,
    json_schema output, explicit cache breakpoints."""
    key = "luna"
    model = "us.openai.gpt-6-luna"
    url = f"https://bedrock-runtime.{REGION}.amazonaws.com/openai/v1/responses"

    def __init__(self, effort="low"):
        self.creds = boto3.Session(region_name=REGION).get_credentials()
        self.http = httpx.Client(timeout=180)
        self.effort = effort

    def _post(self, body):
        data = json.dumps(body)
        req = AWSRequest("POST", self.url, data=data, headers={"Content-Type": "application/json"})
        SigV4Auth(self.creds.get_frozen_credentials(), "bedrock", REGION).add_auth(req)
        return self.http.post(self.url, content=data, headers=dict(req.headers))

    def call(self, roster, chunks, question, cache_key=None):
        bp = {"mode": "explicit"}
        parts = [{"type": "input_text", "text": roster}] + [{"type": "input_text", "text": c} for c in chunks]
        parts[-1]["prompt_cache_breakpoint"] = bp
        parts.append({"type": "input_text", "text": question})
        body = {"model": self.model, "reasoning": {"effort": self.effort, "summary": "auto"}, "max_output_tokens": 4000,
                "text": {"format": {"type": "json_schema", "name": "verdict", "schema": SCHEMA, "strict": True}},
                "store": False,
                "input": [{"role": "system", "content": [{"type": "input_text", "text": RUBRIC, "prompt_cache_breakpoint": bp}]},
                          {"role": "user", "content": parts}]}
        if cache_key: body["prompt_cache_key"] = cache_key
        t0 = time.time()
        for attempt in range(5):
            r = self._post(body)
            if r.status_code in (429, 500, 502, 503, 504):
                time.sleep(2 ** attempt * 2); continue
            break
        if r.status_code != 200:
            raise RuntimeError(f"HTTP {r.status_code}: {r.text[:500]}")
        d = r.json(); u = d.get("usage") or {}
        itd, otd = u.get("input_tokens_details") or {}, u.get("output_tokens_details") or {}
        cached, written = itd.get("cached_tokens", 0) or 0, itd.get("cache_write_tokens", u.get("cache_write_tokens", 0)) or 0
        summary, raw = [], []
        for o in d.get("output", []):
            if o.get("type") == "reasoning": summary += [s.get("text", "") for s in o.get("summary") or []]
            if o.get("type") == "message":
                for c in o.get("content", []):
                    if c.get("type") == "output_text": raw.append(c.get("text", ""))
                    if c.get("type") == "refusal": raw.append("REFUSAL: " + c.get("refusal", ""))
        out = {"latency_s": round(time.time() - t0, 2), "stop": d.get("status"), "model_id": d.get("model"),
               "usage": {"input": (u.get("input_tokens", 0) or 0) - cached - written, "cache_write": written,
                         "cache_read": cached, "output": u.get("output_tokens", 0) or 0,
                         "reasoning": otd.get("reasoning_tokens")},
               "usage_raw": u, "reasoning": "\n\n".join(summary), "raw": "".join(raw)}
        if d.get("status") != "completed": out["error"] = f"status {d.get('status')}: {d.get('incomplete_details')}"
        try: out["verdict"] = parse_verdict(out["raw"])
        except Exception as e: out.setdefault("error", f"parse: {e}")
        return out
