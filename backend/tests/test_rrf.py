import pytest
from app.utils.rrf import reciprocal_rank_fusion


def test_rrf_basic():
    # chunk_1: rank 1 in dense, rank 2 in sparse
    # chunk_2: rank 2 in dense, rank 1 in sparse
    dense = [{"chunk_id": "chunk_1"}, {"chunk_id": "chunk_2"}]
    sparse = [{"chunk_id": "chunk_2"}, {"chunk_id": "chunk_1"}]
    
    results = reciprocal_rank_fusion(dense, sparse, k=60, limit=10)
    assert len(results) == 2
    
    # Combined score: 1/(60+1) + 1/(60+2)
    expected_score = (1.0 / 61) + (1.0 / 62)
    assert results[0]["rrf_score"] == pytest.approx(expected_score)
    assert results[1]["rrf_score"] == pytest.approx(expected_score)


def test_rrf_disjoint_lists():
    # Only unique elements in both lists
    dense = [{"chunk_id": "chunk_1"}, {"chunk_id": "chunk_2"}]
    sparse = [{"chunk_id": "chunk_3"}]
    
    results = reciprocal_rank_fusion(dense, sparse, k=60, limit=10)
    assert len(results) == 3
    
    # chunk_1 and chunk_3 should tie for top rank
    # chunk_1: 1/(60+1) = 1/61
    # chunk_3: 1/(60+1) = 1/61
    # chunk_2: 1/(60+2) = 1/62
    top_scores = [r["chunk_id"] for r in results if r["rrf_score"] == pytest.approx(1.0 / 61)]
    assert "chunk_1" in top_scores
    assert "chunk_3" in top_scores
    
    assert results[2]["chunk_id"] == "chunk_2"
    assert results[2]["rrf_score"] == pytest.approx(1.0 / 62)


def test_rrf_limit():
    dense = [{"chunk_id": f"chunk_{i}"} for i in range(15)]
    sparse = []
    
    results = reciprocal_rank_fusion(dense, sparse, k=60, limit=5)
    assert len(results) == 5
    assert results[0]["chunk_id"] == "chunk_0"
    assert results[4]["chunk_id"] == "chunk_4"
