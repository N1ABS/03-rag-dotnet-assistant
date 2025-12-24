import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import rag
from evaluation.test_rag import load_test_dataset, evaluate_rag_system

if __name__ == "__main__":
    print("Running BASELINE RAG Evaluation")
    print("="*60)
    
    test_queries = load_test_dataset()
    
    results = evaluate_rag_system(
        rag_module=rag,
        test_queries=test_queries,
        output_file="evaluation/results_baseline.json"
    )
    
    print("\n✓ Baseline evaluation complete!")
    print(f"  Recall@3: {results['avg_recall_at_3']:.2%}")
    print(f"  Answer Relevance: {results['avg_answer_relevance']:.2%}")
