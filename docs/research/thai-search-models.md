# Thai search on CPU: embeddings, rerankers, BM25, tokenizers, pgvector

Checked on 2026-12-27. Every link below was read on that date.

## Summary

1. **Embedding:** try `intfloat/multilingual-e5-small` first (MIT, 118 MB as int8, Thai MIRACL nDCG@10 0.750). Try `BAAI/bge-m3` int8 second (MIT, 569 MB, Thai 0.827), when the machine has 4 GB or more. bge-m3 is the only one of the two with published Thai legal results.
2. **Reranker:** try `Horizon-Labs/multilingual-reranker-small` first (Apache-2.0, 268 MB, Thai 0.814 by the vendor's own test). Try `BAAI/bge-reranker-v2-m3` int8 second (Apache-2.0, 571 MB, Thai 0.878 in the same test). Also measure "no reranker".
3. **BM25:** the simplest route is PyThaiNLP `newmm` plus `bm25s` inside the Python process. It needs no PostgreSQL extension, so it works on any host and in GitHub Actions.
4. **pgvector:** use exact search. A few thousand vectors take about 8 to 21 MB (estimate), so no HNSW index is needed.
5. No published test covers small models, int8 files and Thai law together. The choice has to be confirmed on the Golden Dataset.

How to read this file:

- MB means 10^6 bytes. Sizes come from the Hugging Face API, `https://huggingface.co/api/models/<id>?blobs=true`, and licenses from the same metadata.
- nDCG@10 is on a 0 to 1 scale, higher is better.
- "Estimate" marks a number calculated here, with the calculation shown.
- No model was downloaded or run for this note. One PostgreSQL parser check was run locally and is marked "measured".

## 1. Embedding models

### Size, limits and license

| Model | Params | Full weights | Smaller file | Dim | Max tokens | License | Prefix |
|---|---|---|---|---|---|---|---|
| [intfloat/multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small) | 118M | 471 MB | [official ONNX int8, 118 MB](https://huggingface.co/intfloat/multilingual-e5-small/tree/main/onnx) | 384 | 512, longer text is cut | MIT | `query: ` and `passage: `, required |
| [intfloat/multilingual-e5-base](https://huggingface.co/intfloat/multilingual-e5-base) | 278M | 1,112 MB | [official ONNX int8, 279 MB](https://huggingface.co/intfloat/multilingual-e5-base/tree/main/onnx) | 768 | 512 | MIT | same as above |
| [BAAI/bge-m3](https://huggingface.co/BAAI/bge-m3) | about 568M | 2,271 MB | [third-party ONNX int8, 569 MB](https://huggingface.co/Xenova/bge-m3/tree/main/onnx) | 1024 | 8,192 | MIT | none |
| [Qwen/Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | 596M | 1,192 MB | [official GGUF Q8, 639 MB](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B-GGUF/tree/main) | 32 to 1024 | 32k | Apache-2.0 | instruction on the query only, recommended |
| [google/embeddinggemma-2](https://huggingface.co/google/embeddinggemma-2) (Sept 2026), text part only | 270M of 744M | 1,489 MB for all modalities | [community ONNX, text only, 314 MB](https://huggingface.co/onnx-community/embeddinggemma-2-ONNX/tree/main/onnx) | 768, can be cut to 512, 256 or 128 | 8,192 | Apache-2.0, card also points to a prohibited use policy | task text on query, `title: none \| text: ` on document |
| [google/embeddinggemma-300m](https://huggingface.co/google/embeddinggemma-300m) (2025) | 303M | 1,212 MB | [community ONNX, 309 MB](https://huggingface.co/onnx-community/embeddinggemma-300m-ONNX/tree/main/onnx) | not confirmed, card is gated | not confirmed, card is gated | **Gemma terms**, not an open source license, download is gated | not confirmed |
| [ibm-granite/granite-embedding-97m-multilingual-r2](https://huggingface.co/ibm-granite/granite-embedding-97m-multilingual-r2) (2026) | 97M | 195 MB | official ONNX int8, 98 MB | 384 | 32,768 | Apache-2.0 | none |
| [ibm-granite/granite-embedding-311m-multilingual-r2](https://huggingface.co/ibm-granite/granite-embedding-311m-multilingual-r2) (2026) | 312M | 623 MB | official ONNX int8, 313 MB | 768 | 32,768 | Apache-2.0 | none |
| [microsoft/harrier-oss-v1-270m](https://huggingface.co/microsoft/harrier-oss-v1-270m) (2026) | 268M | 536 MB | [community ONNX, 344 MB](https://huggingface.co/onnx-community/harrier-oss-v1-270m-ONNX/tree/main/onnx) | 640 | 32,768 | MIT | instruction on the query only |
| [aisingapore/SEA-LION-ModernBERT-Embedding-300M](https://huggingface.co/aisingapore/SEA-LION-ModernBERT-Embedding-300M) (2026) | 312M | 1,247 MB | none found | 768 in the pooling config, 1024 in the card example | 8,192 | MIT | none |
| [hotchpotch/bekko-embedding-v1-a25m](https://huggingface.co/hotchpotch/bekko-embedding-v1-a25m) (2026) | 123M, 25M active | 493 MB | official OpenVINO or ONNX, about 199 MB | 384 | 8,192 | MIT | none |
| [Alibaba-NLP/gte-multilingual-base](https://huggingface.co/Alibaba-NLP/gte-multilingual-base) | 305M | 611 MB | [community ONNX int8, 340 MB](https://huggingface.co/onnx-community/gte-multilingual-base/tree/main/onnx) | 768 | 8,192 | Apache-2.0 | not checked |
| [Snowflake/snowflake-arctic-embed-m-v2.0](https://huggingface.co/Snowflake/snowflake-arctic-embed-m-v2.0) | 305M | 1,222 MB | official ONNX int8, 311 MB | 768 | 8,192 | Apache-2.0 | `query: ` on the query |

**Not usable or not suitable:**

- [jina-embeddings-v3](https://huggingface.co/jinaai/jina-embeddings-v3), [v5-text-nano](https://huggingface.co/jinaai/jina-embeddings-v5-text-nano) and [v5-text-small](https://huggingface.co/jinaai/jina-embeddings-v5-text-small) are **CC-BY-NC-4.0, non-commercial**.
- [nvidia/Nemotron-3-Embed-1B-BF16](https://huggingface.co/nvidia/Nemotron-3-Embed-1B-BF16) is 2.28 GB, too large for this budget.

### Published Thai retrieval scores

Source: Thai subsets in the [MTEB results repository](https://github.com/embeddings-benchmark/results/tree/main/results). Each model name links to its result folder. All values are nDCG@10 for full precision models, not int8. MIRACL here is the `MIRACLRetrievalHardNegatives` task, dev split.

| Model | MIRACL | Belebele | XQuAD | WebFAQ | MultiLongDoc |
|---|---|---|---|---|---|
| [bge-m3](https://github.com/embeddings-benchmark/results/tree/main/results/BAAI__bge-m3) | **0.827** | 0.914 | 0.955 | 0.754 | 0.352 |
| [embeddinggemma-300m](https://github.com/embeddings-benchmark/results/tree/main/results/google__embeddinggemma-300m) | 0.766 | 0.914 | 0.952 | 0.765 | not found |
| [embeddinggemma-2](https://github.com/embeddings-benchmark/results/tree/main/results/google__embeddinggemma-2) | 0.764 | 0.911 | not found | not found | not found |
| [multilingual-e5-base](https://github.com/embeddings-benchmark/results/tree/main/results/intfloat__multilingual-e5-base) | 0.753 | 0.899 | 0.950 | 0.752 | 0.135 |
| [multilingual-e5-small](https://github.com/embeddings-benchmark/results/tree/main/results/intfloat__multilingual-e5-small) | **0.750** | 0.876 | 0.948 | 0.721 | not found |
| [gte-multilingual-base](https://github.com/embeddings-benchmark/results/tree/main/results/Alibaba-NLP__gte-multilingual-base) | 0.745 | not found | 0.909 | 0.681 | not found |
| [snowflake-arctic-embed-m-v2.0](https://github.com/embeddings-benchmark/results/tree/main/results/Snowflake__snowflake-arctic-embed-m-v2.0) | 0.745 | 0.865 | 0.922 | not found | not found |
| [Qwen3-Embedding-0.6B](https://github.com/embeddings-benchmark/results/tree/main/results/Qwen__Qwen3-Embedding-0.6B) | 0.739 | 0.892 | 0.910 | 0.738 | 0.325 |
| [harrier-oss-v1-270m](https://github.com/embeddings-benchmark/results/tree/main/results/microsoft__harrier-oss-v1-270m) | 0.730 | 0.813 | 0.929 | not found | not found |
| [granite-embedding-311m-r2](https://github.com/embeddings-benchmark/results/tree/main/results/ibm-granite__granite-embedding-311m-multilingual-r2) | 0.717 | 0.842 | not found | not found | not found |
| [bekko-embedding-v1-a25m](https://github.com/embeddings-benchmark/results/tree/main/results/hotchpotch__bekko-embedding-v1-a25m) | 0.698 | 0.875 | 0.932 | 0.706 | 0.274 |
| [granite-embedding-97m-r2](https://github.com/embeddings-benchmark/results/tree/main/results/ibm-granite__granite-embedding-97m-multilingual-r2) | 0.652 | 0.767 | not found | not found | not found |

### Notes on embeddings

- **A better multilingual average does not mean better Thai.** The [Granite 97M card](https://huggingface.co/ibm-granite/granite-embedding-97m-multilingual-r2) reports 59.6 against 50.9 for e5-small on multilingual retrieval. On the Thai subsets above, e5-small wins on both tasks that have scores for both models.
- **MIRACL favours e5 and bge-m3.** The [e5-small card](https://huggingface.co/intfloat/multilingual-e5-small) lists MIRACL in its fine-tuning data, and so does the [bge-m3 training data](https://huggingface.co/datasets/Shitao/bge-m3-data). Read the gap with newer models with care.
- **Thai legal evidence exists only for bge-m3 in this list.** On NitiBench-CCL (Thai corporate and commercial law), hit rate at 5 was 0.658 for BM25 and 0.880 for bge-m3 with its dense, sparse and multi-vector scores combined ([NitiBench, EMNLP 2025](https://aclanthology.org/2025.emnlp-main.1739.pdf)). With dense vectors only, as pgvector would use it, another paper reports 0.861 when each chunk is one law section, and 0.594 with naive line chunks ([StrucChunk, Table 18](https://arxiv.org/abs/2610.26313)).
- **Chunking by law section (มาตรา) may matter more than the model.** The 0.594 to 0.861 gap above comes from chunking alone, with the same model.
- **There is a bge-m3 fine-tuned on Thai law:** [WangchanX-Legal-ThaiCCL-Retriever](https://huggingface.co/airesearch/WangchanX-Legal-ThaiCCL-Retriever), MIT, same size as bge-m3. It reached 0.906 hit rate at 5 on NitiBench-CCL, but it did worse than the base model on the tax question set ([NitiBench](https://aclanthology.org/2025.emnlp-main.1739.pdf)). No small version was found.
- **CPU speed.** The [bekko card](https://huggingface.co/hotchpotch/bekko-embedding-v1-a25m) reports documents per second on a 16-core Ryzen 9 7950X with OpenVINO: e5-small 226, bekko-a25m 134, granite-97m 125, granite-311m 38, e5-large 21. A small cloud machine will be much slower. bge-m3 is not in that table.

## 2. Rerankers

| Model | Params | Full weights | Smaller file | Max tokens | License | Thai MIRACL nDCG@10 (A) | Thai MIRACL nDCG@10 (B) |
|---|---|---|---|---|---|---|---|
| [BAAI/bge-reranker-v2-m3](https://huggingface.co/BAAI/bge-reranker-v2-m3) | 568M | 2,271 MB | [community ONNX int8, 571 MB](https://huggingface.co/onnx-community/bge-reranker-v2-m3-ONNX/tree/main/onnx) | 8,192, card examples use 512 and 1,024 | Apache-2.0 | **0.878** | 0.845 |
| [Qwen/Qwen3-Reranker-0.6B](https://huggingface.co/Qwen/Qwen3-Reranker-0.6B) | 596M | 1,192 MB | [GGUF Q8, 639 MB](https://huggingface.co/ggml-org/Qwen3-Reranker-0.6B-Q8_0-GGUF) | 32k | Apache-2.0 | not published | 0.848 |
| [Horizon-Labs/multilingual-reranker-base](https://huggingface.co/Horizon-Labs/multilingual-reranker-base) (Oct 2026) | 308M | 1,230 MB | official ONNX, 641 MB | 8,192 in config | Apache-2.0 | 0.847 | not tested |
| [Horizon-Labs/multilingual-reranker-small](https://huggingface.co/Horizon-Labs/multilingual-reranker-small) (Oct 2026) | 141M | 563 MB | official ONNX, 268 MB, or [third-party int8, 171 MB](https://huggingface.co/sno-lab/multilingual-reranker-small-int8) | 8,192 in config, trained at 384 per pair | Apache-2.0 | **0.814** | not tested |
| [syntriq/lupe-multilingual-reranker-small](https://huggingface.co/syntriq/lupe-multilingual-reranker-small) (Nov 2026) | 141M | 563 MB | official ONNX int8, 142 MB | trained at 512 per pair | Apache-2.0 | not published | not tested |
| [Alibaba-NLP/gte-multilingual-reranker-base](https://huggingface.co/Alibaba-NLP/gte-multilingual-reranker-base) | 306M | 612 MB | [community ONNX int8, 341 MB](https://huggingface.co/onnx-community/gte-multilingual-reranker-base/tree/main/onnx) | 8,192 | Apache-2.0 | not published | 0.789 |
| [cross-encoder/mmarco-mMiniLMv2-L12-H384-v1](https://huggingface.co/cross-encoder/mmarco-mMiniLMv2-L12-H384-v1) | 118M | 471 MB | official ONNX int8, 119 MB | 512 (config lists 514 positions) | Apache-2.0 | not published, Thai is not in its 14 training languages | not tested |

- **(A)** comes from the [Horizon-Labs cards](https://huggingface.co/Horizon-Labs/multilingual-reranker-base): the vendor's own test, 60 Thai queries, 100 candidates each.
- **(B)** comes from [Table 4 of a separate reranker paper](https://arxiv.org/abs/2606.22807). Before reranking, the Thai score there was 0.702. A and B use different candidates, so do not compare across the two columns.

**Not usable or not suitable:**

- [jina-reranker-v2-base-multilingual](https://huggingface.co/jinaai/jina-reranker-v2-base-multilingual) and [v3](https://huggingface.co/jinaai/jina-reranker-v3) are **CC-BY-NC-4.0, non-commercial**. The [ContextualAI ctxl-rerank](https://huggingface.co/ContextualAI/ctxl-rerank-v2-instruct-multilingual-1b) models are **CC-BY-NC-SA-4.0**.
- [hindsight-ai/hs-rerank-1](https://huggingface.co/hindsight-ai/hs-rerank-1) is small and MIT, but its 8 languages do not include Thai.
- [nvidia/Nemotron-3.5-Rerank-1B-BF16](https://huggingface.co/nvidia/Nemotron-3.5-Rerank-1B-BF16) is 3.1 GB.

### Notes on rerankers

- **A small reranker may add nothing on top of bge-m3.** Across 18 languages, the [Horizon small card](https://huggingface.co/Horizon-Labs/multilingual-reranker-small) reports 0.797 for bge-m3 similarity alone and 0.779 for its own small reranker. The card says a reranker helps most after BM25 or a small embedding model. This fits e5-small plus the small reranker.
- **CPU speed is mostly unpublished.** The only figures found are on the [lupe card](https://huggingface.co/syntriq/lupe-multilingual-reranker-small): 19.2 pairs per second in PyTorch and 14.2 with ONNX int8, at 512 tokens per pair on an Apple M5. At 19.2 pairs per second, 20 pairs take about 1.0 s and 50 pairs about 2.6 s (estimate: pairs divided by speed). A cheap cloud CPU will probably be slower. Start with 20 candidates.
- **int8 files depend on the CPU.** ONNX Runtime warns that int8 on AVX2 and AVX-512 machines without VNNI can saturate and lose accuracy ([ONNX Runtime docs](https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html)). The [sno-lab card](https://huggingface.co/sno-lab/multilingual-reranker-small-int8) says signed int8 weights "flatten every score" on such CPUs. Check the CPU flags on both the cloud machine and the GitHub Actions runner, and compare int8 scores with full precision once.

### Memory for each pair

Estimate: the sum of the weight files only. The Python runtime, tokenizer and working memory come on top and must be measured.

| Pair | Weights in RAM (estimate) | Suggested machine |
|---|---|---|
| e5-small int8 + Horizon small ONNX | 118 + 268 = 386 MB | 2 GB is tight, 4 GB is comfortable |
| e5-small int8 + bge-reranker-v2-m3 int8 | 118 + 571 = 689 MB | 4 GB |
| bge-m3 int8 + Horizon small ONNX | 569 + 268 = 837 MB | 4 GB |
| bge-m3 int8 + bge-reranker-v2-m3 int8 | 569 + 571 = 1,140 MB | 4 to 8 GB |
| bge-m3 + bge-reranker-v2-m3, full precision | 2,271 + 2,271 = 4,542 MB | 8 GB |

The machine column is a judgement, not a measurement.

## 3. BM25 with Thai text

| Option | Real BM25 | License | Takes text already split by Python | Managed PostgreSQL | State |
|---|---|---|---|---|---|
| [bm25s](https://github.com/xhluca/bm25s) (Python) | yes | MIT | yes, a list of token lists | not needed, runs in the app | 0.3.17, Nov 2026 |
| [rank-bm25](https://github.com/dorianbrown/rank_bm25) (Python) | yes | Apache-2.0 | yes, lists of tokens | not needed, runs in the app | last release 0.2.2, Feb 2022 |
| PostgreSQL `tsvector` with `ts_rank` | **no**, ranking uses [no global information](https://www.postgresql.org/docs/current/textsearch-controls.html), so rare words get no extra weight | PostgreSQL | yes, see the parser check below | every provider | part of PostgreSQL |
| [pg_textsearch](https://github.com/timescale/pg_textsearch) | yes | PostgreSQL | yes, space-joined tokens with the `simple` config | Tiger Cloud and [Google Cloud SQL](https://cloud.google.com/sql/docs/postgres/extensions). Not on the AWS RDS, Supabase or Neon lists | 1.7.0, Dec 2026, PostgreSQL 17 to 19 |
| [ParadeDB pg_search](https://github.com/paradedb/paradedb) | yes | **AGPL-3.0** | yes, with the [whitespace tokenizer](https://www.paradedb.com/docs/reference/tokenizers/available-tokenizers/whitespace) | ParadeDB Cloud only, [by their own choice](https://www.paradedb.com/docs/llms.txt). [Unavailable on Neon](https://neon.com/docs/extensions/pg-extensions.md) | 0.28.4, Dec 2026 |
| [VectorChord-bm25](https://github.com/supervc-stack/VectorChord-bm25) | yes | **AGPL-3.0 or Elastic License 2.0** | yes, but as integer token ids, so the app must keep a word-to-id map | none found | 0.3.0, Dec 2025. README says only tested against English |

Provider lists checked: [AWS RDS](https://docs.aws.amazon.com/AmazonRDS/latest/PostgreSQLReleaseNotes/postgresql-extensions.html), [Supabase](https://supabase.com/docs/guides/database/extensions), [Neon](https://neon.com/docs/extensions/pg-extensions.md), [Google Cloud SQL](https://cloud.google.com/sql/docs/postgres/extensions). All four offer pgvector.

### Notes on BM25

- **Thai must be split first.** On full MIRACL Thai, BM25 scored nDCG@10 0.484 with a Thai-aware Lucene analyzer ([MIRACL paper, Table 2](https://arxiv.org/abs/2210.09984)) and 0.315 with the default `bm25s` word pattern ([MTEB result](https://github.com/embeddings-benchmark/results/blob/main/results/mteb__baseline-bm25s/0_1_10/MIRACLRetrieval.json)). The two runs use different BM25 software, so not all of the gap comes from splitting.
- **Do not use the default `bm25s.tokenize` on Thai.** Its [default pattern](https://github.com/xhluca/bm25s/blob/main/bm25s/tokenization.py) uses Python `\w`, which does not match Thai vowel and tone marks above or below the line, so words are cut in the middle. Pass token lists from PyThaiNLP instead.
- **Trade-off of bm25s:** the index lives in app memory and must be rebuilt or reloaded when a Document is added. At a few hundred pages this is a small cost, but two app processes would hold two copies.
- **When to prefer pg_textsearch:** if BM25 should live in SQL and PostgreSQL is self-hosted. It needs `shared_preload_libraries`, and its memory cap defaults to 2 GB, so lower it on a small machine ([README](https://github.com/timescale/pg_textsearch)).
- **AGPL** covers the extension itself, not MIT app code that talks to it over SQL. This is a plain reading of the license, not legal advice.

### PostgreSQL parser check (measured)

Run on 2026-12-27 in a temporary `postgres:16-alpine` container (PostgreSQL 16.16), with the default locale and again with locale `C`. Both gave the same result:

```sql
select to_tsvector('simple', 'ผู้ถือหุ้น ที่ดิน พ.ศ. 2535 มาตรา 112/1 สัญญา ซื้อขาย');
-- '112/1':7 '2535':5 'ซื้อขาย':9 'ที่ดิน':2 'ผู้ถือหุ้น':1 'พ':3 'มาตรา':6 'ศ':4 'สัญญา':8
```

- Thai words joined with spaces stay whole, and so does `112/1`.
- `พ.ศ.` is split into `พ` and `ศ`. Normalize such abbreviations first.
- Thai text without spaces becomes one single token, so PostgreSQL does not split Thai by itself.

## 4. Thai tokenizers

| Tokenizer | Method | License | Maintained | Notes |
|---|---|---|---|---|
| [PyThaiNLP](https://github.com/PyThaiNLP/pythainlp) `newmm` | dictionary, maximal matching | Apache-2.0 code, CC0 data | yes, 5.4.1 in Dec 2026 | default engine, accepts a custom dictionary |
| PyThaiNLP `newmm-safe` | same, with a guard against very slow input | same | yes | useful for long messy PDF text |
| [nlpO3](https://github.com/PyThaiNLP/nlpo3) | `newmm` in Rust | Apache-2.0 | yes, 1.4.0 in Feb 2026 | faster option. PyThaiNLP docs say [2.5x](https://github.com/PyThaiNLP/pythainlp/blob/dev/pythainlp/tokenize/core.py), its own notebook shows about 4x on one example. Ships no dictionary |
| [DeepCut](https://github.com/rkcosmos/deepcut) | neural network | MIT | original last pushed in 2020, now bundled in PyThaiNLP as ONNX | no custom dictionary through PyThaiNLP |
| [AttaCut](https://github.com/PyThaiNLP/attacut) | neural network | MIT | last PyPI release in 2019 | about 6x faster than DeepCut, [2 points less accurate on BEST](https://pythainlp.github.io/attacut/benchmark.html) |
| [OSKut](https://github.com/mrpeerat/OSKut), [SEFR CUT](https://github.com/mrpeerat/SEFR_CUT) | neural network | MIT | last pushed in Feb 2024 | available through PyThaiNLP |

- **Start with `newmm`.** The neural tokenizers score higher on the BEST corpus they were trained on, but `newmm` was best on two of the three other corpora in the [AttaCut benchmark](https://pythainlp.github.io/attacut/benchmark.html) (2019).
- **Its custom dictionary is the useful part for law.** Legal terms can be added so they are not cut. [PyThaiNLP supports this](https://github.com/PyThaiNLP/pythainlp/blob/dev/pythainlp/tokenize/core.py) for `newmm`, `newmm-safe`, `mm` and `longest` only.
- **Use the same tokenizer, version and dictionary for the Corpus and for questions.** Changing any of them means rebuilding the BM25 index.
- No published accuracy on Thai legal text was found for any tokenizer.

## 5. pgvector: exact search or HNSW

| | Exact search (default) | HNSW index |
|---|---|---|
| Result | [perfect recall](https://github.com/pgvector/pgvector) | approximate, trades some recall for speed |
| Setup | none | slower to build, uses more memory, needs tuning (`hnsw.ef_search`, default 40) |
| Fit here | a few thousand vectors | not needed yet |

- The [pgvector README](https://github.com/pgvector/pgvector) (1.0.0, Dec 2026) says a table scan may be faster when the table is small. It gives no row count for "small".
- One vector takes `4 * dimensions + 8` bytes (README). For 5,000 vectors (estimate): 384 dimensions is 7.7 MB, 768 is 15.4 MB, 1,024 is 20.5 MB.
- Exact search also keeps the Eval Gate stable: a score change cannot come from the index missing a row.

## Open points

**These could change the choice:**

1. No Thai legal score was found for e5-small, EmbeddingGemma 2, Qwen3-Embedding-0.6B, Granite, or any reranker.
2. No published test shows how much Thai quality is lost with int8 files. All scores above are for full precision.
3. No CPU latency was found for `bge-reranker-v2-m3` or `Qwen3-Reranker-0.6B`, and none for any reranker on a 2 to 4 vCPU cloud machine.
4. The Thai score of the Horizon small reranker is the vendor's own, on 60 queries. The model is under three months old.
5. How many tokens one Thai law section uses is not measured. Sections longer than 512 tokens would be cut by e5, and the small reranker was trained at 384 tokens per pair.
6. Real memory use, including the runtime, is not measured.

**Smaller gaps:**

7. The community ONNX copies of bge-reranker-v2-m3 and the two GTE models carry no license metadata. The original models are Apache-2.0. Exporting the ONNX file from the original avoids the question.
8. The EmbeddingGemma 300M card is gated, so its token limit, dimension and prompts were not confirmed.
9. NitiBench reports different MRR values for the same model in different tables, so only hit rates are quoted here. The text does not say which tokenizer its BM25 used.
10. pg_textsearch on AlloyDB and Azure HorizonDB: secondary, unverified. On Azure Flexible Server, a [Microsoft Q&A answer](https://learn.microsoft.com/en-us/answers/questions/5760513/pg-textsearch-extension-support-on-azure-database) from Feb 2026 says it is not on the roadmap.
11. The PostgreSQL parser check used the Alpine image only. A Debian image or a managed service uses another locale library and should be checked again.

**Suggested first experiment:** run e5-small and bge-m3, each with and without the small reranker, on the Golden Dataset with chunks split by law section. Record Recall@K, latency and memory for each.
