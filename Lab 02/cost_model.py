PRICE_IN, PRICE_OUT = 2.00, 10.00                 # ILLUSTRATIVE $ per million tokens - replace with current prices
WRITE_MULT, READ_MULT, BATCH_DISC = 1.25, 0.10, 0.5

def request_cost(stable_tokens, dynamic_tokens, output_tokens, cache_hit_rate=0.0, batch=False):
    if cache_hit_rate > 0:
        per_stable = PRICE_IN * (cache_hit_rate * READ_MULT + (1 - cache_hit_rate) * WRITE_MULT)
    else:
        per_stable = PRICE_IN
    cost = (stable_tokens * per_stable + dynamic_tokens * PRICE_IN + output_tokens * PRICE_OUT) / 1e6
    return cost * (BATCH_DISC if batch else 1.0)

def monthly(requests, **kw):
    return requests * request_cost(**kw)

if __name__ == "__main__":
    N = 120_000
    base = monthly(N, stable_tokens=0, dynamic_tokens=50_500, output_tokens=400)
    steps = [("Baseline: all history attached", base),
             ("1. Select relevant history only", monthly(N, stable_tokens=0, dynamic_tokens=14_500, output_tokens=400)),
             ("2. Cache the stable prefix (90% hits)", monthly(N, stable_tokens=9_000, dynamic_tokens=5_500, output_tokens=400, cache_hit_rate=0.9)),
             ("3. Tighter output (350 tokens)", monthly(N, stable_tokens=9_000, dynamic_tokens=5_500, output_tokens=350, cache_hit_rate=0.9)),
             ("4. 20% of volume in batch", monthly(96_000, stable_tokens=9_000, dynamic_tokens=5_500, output_tokens=350, cache_hit_rate=0.9)
                                          + monthly(24_000, stable_tokens=9_000, dynamic_tokens=5_500, output_tokens=350, cache_hit_rate=0.9, batch=True))]
    print(f"{'Change (cumulative)':<42}{'Monthly $':>11}{'Saved':>9}")
    for name, v in steps: print(f"{name:<42}{v:>11,.0f}{(1 - v/base):>9.1%}")
