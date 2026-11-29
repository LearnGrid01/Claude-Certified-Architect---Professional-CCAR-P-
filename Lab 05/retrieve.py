import json, math, os, re
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
tok = lambda s: re.findall(r"[a-z0-9]+", s.lower())

def load_corpus():
    return json.load(open(os.path.join(HERE, "corpus.json")))

def bm25_scores(query, docs, k1=1.5, b=0.75):
    toks = [tok(d["title"] + " " + d["text"]) for d in docs]; avg = sum(map(len, toks)) / max(1, len(toks))
    df = Counter(t for ts in toks for t in set(ts)); n = len(docs); scores = []
    for ts in toks:
        tf = Counter(ts); s = 0.0
        for q in set(tok(query)):
            if q in tf:
                idf = math.log(1 + (n - df[q] + 0.5) / (df[q] + 0.5))
                s += idf * tf[q] * (k1 + 1) / (tf[q] + k1 * (1 - b + b * len(ts) / avg))
        scores.append(s)
    return scores

def cosine_scores(query, docs):                       # stand-in for embedding similarity (TF cosine)
    q = Counter(tok(query)); out = []
    for d in docs:
        v = Counter(tok(d["title"] + " " + d["text"]))
        num = sum(q[t] * v[t] for t in q); den = math.sqrt(sum(x*x for x in q.values())) * math.sqrt(sum(x*x for x in v.values()))
        out.append(num / den if den else 0.0)
    return out

def rrf(rankings, k=60):
    sc = {}
    for ranking in rankings:
        for pos, doc_id in enumerate(ranking, start=1): sc[doc_id] = sc.get(doc_id, 0) + 1 / (k + pos)
    return sorted(sc, key=sc.get, reverse=True)

def retrieve(query, user_groups, top_k=3, prefilter=True):
    corpus = load_corpus()
    docs = [d for d in corpus if set(d["acl"]) & set(user_groups)] if prefilter else corpus      # PRE-FILTER by entitlement
    kw = bm25_scores(query, docs); vec = cosine_scores(query, docs)
    by_kw = [docs[i]["id"] for i in sorted(range(len(docs)), key=lambda i: kw[i], reverse=True) if kw[i] > 0]
    by_vec = [docs[i]["id"] for i in sorted(range(len(docs)), key=lambda i: vec[i], reverse=True) if vec[i] > 0]
    ids = rrf([by_kw, by_vec])[:top_k]
    byid = {d["id"]: d for d in docs}
    return [byid[i] for i in ids]
