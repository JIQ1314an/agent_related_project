# -*- coding: utf-8 -*-
"""D2 步骤：把 data/ 下的文档灌进干净的新集合。

用修复后的 vector_store.py（标准 schema 建空集合，无占位删除）。
运行：
  D:/DevTools/anaconda3/envs/py312_env/python.exe -u rebuild_collection.py

会看到每一步：切分 → 建集合 → 双路写入 → load 验证。
"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from config import MILVUS_COLLECTION, get_embeddings, logger
from vector_store import load_and_split_industrial_docs, _batch_hybrid_store
from pymilvus import connections, utility, Collection
from elasticsearch import Elasticsearch
from config import MILVUS_HOST, MILVUS_PORT, ES_URL, ES_INDEX

def main():
    print("="*70)
    print("灌库到新集合：%s" % MILVUS_COLLECTION)
    print("="*70)
    t0=time.time()

    print("\n[1/4] 切分文档（data/*.md，chunk=600 overlap=60）...",flush=True)
    docs=load_and_split_industrial_docs(os.path.join(HERE,"data"))
    print("      → %d 个 chunk" % len(docs),flush=True)

    print("\n[2/4] 初始化 embedding（bge-m3）...",flush=True)
    emb=get_embeddings()
    print("      → embedding 就绪",flush=True)

    print("\n[3/4] 灌入 Milvus + ES（无占位删除，干净建表）...",flush=True)
    vs=_batch_hybrid_store(docs,emb)
    print("      → 写入完成",flush=True)

    print("\n[4/4] 验证 load 状态（关键：必须是 Loaded 不是 Loading）...",flush=True)
    connections.connect(alias="default",host=MILVUS_HOST,port=MILVUS_PORT)
    # 新集合要显式 load 一次（鸾库刚写完）
    c=Collection(MILVUS_COLLECTION)
    c.load(timeout=30)
    state=utility.load_state(MILVUS_COLLECTION)
    print("      Milvus 集合：%s rows=%d load=%s" % (MILVUS_COLLECTION,c.num_entities,state),flush=True)
    es=Elasticsearch(ES_URL)
    print("      ES 索引：%s docs=%d" % (ES_INDEX,es.count(index=ES_INDEX)["count"]["value"]),flush=True)

    print("\n"+"="*70)
    print("完成，用时 %.1fs" % (time.time()-t0),flush=True)
    print("下一步：ONE=1 python experiment_hybrid.py  （单题验证实验流程）",flush=True)

if __name__=="__main__":
    main()
