# -*- coding: utf-8 -*-
"""D2 实验：对照「纯向量 / 纯BM25 / 当前拼接去重」，看谁把正确答案捞回来了。

不改任何业务代码。只做一件事：同一批问题，用三种方式各检索一次，
数一数 top-5 里覆盖了几个 required_entities，输出对比表。

运行：
  D:/DevTools/anaconda3/envs/py312_env/python.exe experiment_hybrid.py
"""
import json, os, sys
from elasticsearch import Elasticsearch
from pymilvus import connections, utility, Collection

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from config import (
    MILVUS_HOST, MILVUS_PORT, MILVUS_COLLECTION,
    ES_URL, ES_INDEX, get_embeddings, logger,
)

K = 5  # 只看 top-5，面试也常说 top-5


def load_eval():
    with open(os.path.join(HERE, "data", "eval_dataset.json"), encoding="utf-8") as f:
        cases = json.load(f)
    return [c for c in cases if c.get("required_entities")]  # 只留 3 条检索题


def text_of_milvus_hit(hit):
    """不同 pymilvus 版本返回结构不同，兼容取文本。"""
    ent = hit.entity if hasattr(hit, "entity") else hit
    for field in ("text", "content", "page_content"):
        if hasattr(ent, field):
            return str(getattr(ent, field))
    return str(ent)


def search_vector(query, emb, coll, k=K):
    """纯向量：用 embedding 在 Milvus 里搜 top-k。"""
    vec = emb.embed_query(query)
    # metric_type 必须和建索引时一致（当前集合是 L2）
    res = coll.search(
        data=[vec], anns_field="vector", param={"metric_type": "L2", "params": {}},
        limit=k, output_fields=["text"],
    )
    return [text_of_milvus_hit(h) for h in res[0]]


def search_bm25(query, es, k=K):
    """纯 BM25：ES 倒排索引关键词匹配 top-k。"""
    res = es.search(index=ES_INDEX, query={"match": {"text": query}}, size=k)
    return [h["_source"]["text"] for h in res["hits"]["hits"]]


def merge_concat(vector_docs, bm25_docs):
    """复刻当前代码：两路拼接 + 按文本去重（不是 RRF）。"""
    seen, out = set(), []
    for d in vector_docs + bm25_docs:
        if d not in seen:
            seen.add(d)
            out.append(d)
    return out


def rrf_fuse(vector_docs, bm25_docs, k=60):
    """真正的 RRF：按排名位置算分数 score=1/(k+rank)，再按分数重排。"""
    scores = {}
    for docs in (vector_docs, bm25_docs):
        for rank, d in enumerate(docs, start=1):
            scores[d] = scores.get(d, 0.0) + 1.0 / (k + rank)
    return [d for d, _ in sorted(scores.items(), key=lambda x: -x[1])]


def coverage(docs, entities):
    """top-5 里命中了几个必需要素 —— 这就是我们的评价指标。"""
    joined = "\n".join(docs)
    hit = [e for e in entities if e in joined]
    return len(hit), len(entities), hit


def main():
    print("=" * 70)
    print("D2 混合检索对照实验  |  top-%d  |  指标=required_entities 覆盖率" % K)
    print("=" * 70)

    cases = load_eval()
    if os.environ.get("ONE"):
        cases = cases[:1]
    print("评测题数：%d（每条都带标准答案要素）\n" % len(cases))

    # 连接（分步打印，卡在哪一眼看到）
    print("[1/5] 连接 Milvus…", flush=True)
    connections.connect(alias="default", host=MILVUS_HOST, port=MILVUS_PORT)
    print("      集合：%s 存在=%s" % (MILVUS_COLLECTION, utility.has_collection(MILVUS_COLLECTION)), flush=True)
    coll = Collection(MILVUS_COLLECTION)
    print("      向量数：%d，加载中…" % coll.num_entities, flush=True)
    coll.load()
    print("      load 完成", flush=True)

    print("[2/5] 连接 ES…", flush=True)
    es = Elasticsearch(ES_URL)
    cnt = es.count(index=ES_INDEX)
    cnt = dict(cnt)["count"]  # ES 8 ObjectApiResponse: {"count": N}
    cnt = int(cnt["value"]) if isinstance(cnt, dict) else int(cnt)
    print("      文档数：%d" % cnt, flush=True)

    print("[3/5] 初始化 Embedding（Ollama bge-m3）…", flush=True)
    emb = get_embeddings()
    print("      Embedding 就绪", flush=True)
    print("[4/5] 开始检索…\n", flush=True)

    rows = []
    for c in cases:
        q = c["query"]
        ents = c["required_entities"]
        print("-" * 70)
        print("题：%s" % c["id"])
        print("问：%s" % q)
        print("必需要素：%s" % "、".join(ents))

        v = search_vector(q, emb, coll)
        b = search_bm25(q, es)
        concat = merge_concat(v, b)
        fused = rrf_fuse(v, b)

        res = {}
        for name, docs in (("纯向量", v), ("纯BM25", b), ("拼接去重(当前)", concat), ("RRF融合", fused)):
            n, total, hit = coverage(docs, ents)
            res[name] = n
            print("  %-14s top%d 命中 %d/%d  %s" % (name, K, n, total, "命中:"+",".join(hit) if hit else "无"))
            if name in ("纯向量", "纯BM25"):
                print("      ↑ 该路 top1 前 60 字：%s…" % docs[0][:60].replace("\n", " ") if docs else "      ↑ 空")
        rows.append((c["id"], res))

    print("\n" + "=" * 70)
    print("汇总（命中数 / %d）" % len(cases[0]["required_entities"]))
    print("%-22s %s" % ("策略", "  ".join(r[0].replace("test_case_", "") for r in rows)))
    for name in ("纯向量", "纯BM25", "拼接去重(当前)", "RRF融合"):
        nums = [r[1][name] for r in rows]
        print("%-22s %s  合计=%d" % (name, "  ".join(str(x).center(12) for x in nums), sum(nums)))
    print("=" * 70)
    print("\n怎么读这张表：")
    print("1. 纯向量 vs 纯BM25 —— 看两种召回各擅长什么题（语义题 / 实体题）")
    print("2. 拼接去重 vs RRF —— 如果 RRF 没赢，说明‘排名信息’没被用上，值得深挖")
    print("3. 某题全策略都低 —— 不是检索的锅，可能是切片或文档本身没写这个答案")


if __name__ == "__main__":
    main()
