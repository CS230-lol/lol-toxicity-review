"""USD per 1M tokens, from each model's Bedrock marketplace offer rate card (us-west-2, `us.` regional profile, standard
tier, short context). `global.` profiles are 10% cheaper ($0.10 / $0.125 / $0.01 / $0.50) but may route outside the US."""
PRICES = {
    "haiku": {"input": 0.11, "cache_write": 0.1375, "cache_read": 0.011, "output": 0.55},   # offer-u3aih6zr7uw5u, 5-min write
    "luna": {"input": 0.11, "cache_write": 0.1375, "cache_read": 0.011, "output": 0.55},    # offer-gmo53nkzc5or6, 30-min write
}
CAP_USD = 3.00


def cost(model, u):
    """u: {input (uncached, not written), cache_write, cache_read, output (incl. reasoning)} -> USD."""
    p = PRICES[model]
    return sum(u.get(k, 0) * p[k] for k in p) / 1e6
