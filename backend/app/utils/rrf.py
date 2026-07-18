from typing import List, Dict, Any


def reciprocal_rank_fusion(
    dense_results: List[Dict[str, Any]],
    sparse_results: List[Dict[str, Any]],
    k: int = 60,
    limit: int = 10
) -> List[Dict[str, Any]]:
    """
    Blend and rank dense pgvector and sparse Elasticsearch BM25 retrieval results.
    RRF Score = Sum( 1 / (k + rank_in_list_i) )
    """
    rrf_scores = {}
    item_map = {}

    def process_list(results: List[Dict[str, Any]]) -> None:
        for idx, item in enumerate(results):
            # Normalize identifier access
            item_id = item.get("chunk_id") or item.get("id")
            if not item_id:
                continue
                
            item_id_str = str(item_id)
            if item_id_str not in item_map:
                item_map[item_id_str] = item
                
            rank = idx + 1
            # Accumulate reciprocal rank score contribution
            rrf_scores[item_id_str] = rrf_scores.get(item_id_str, 0.0) + (1.0 / (k + rank))

    process_list(dense_results)
    process_list(sparse_results)

    # Sort keys by highest RRF score descending
    sorted_keys = sorted(rrf_scores.keys(), key=lambda x: rrf_scores[x], reverse=True)

    fused_results = []
    for key in sorted_keys[:limit]:
        fused_item = dict(item_map[key])
        fused_item["rrf_score"] = rrf_scores[key]
        fused_results.append(fused_item)

    return fused_results
