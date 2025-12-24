import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import rag_enhanced_v2
from evaluation.test_rag import load_test_dataset, evaluate_rag_system, compare_results

if __name__ == "__main__":
    print("Running ENHANCED V2 RAG Evaluation")
    print("="*60)
    
    test_queries = load_test_dataset()
    
    results = evaluate_rag_system(
        rag_module=rag_enhanced_v2,
        test_queries=test_queries,
        output_file="evaluation/results_enhanced_v2.json"
    )
    
    print("\n✓ Enhanced V2 evaluation complete!")
    print(f"  Recall@3: {results['avg_recall_at_3']:.2%}")
    print(f"  Answer Relevance: {results['avg_answer_relevance']:.2%}")
    
    print("\n" + "="*60)
    print("Comparing with Baseline...")
    print("="*60)
    
    comparison = compare_results(
        baseline_file="evaluation/results_baseline.json",
        enhanced_file="evaluation/results_enhanced_v2.json"
    )
    
    if comparison['relevance_improvement_pct'] >= 30:
        print("SUCCESS: Achieved >30% improvement in Answer Relevance!")
    else:
        print(f"Answer Relevance improved by {comparison['relevance_improvement_pct']:.1f}% (target: 30%)")
