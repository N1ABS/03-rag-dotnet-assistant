import json
import sys
import os
from typing import List, Dict, Tuple
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

sys.path.append(os.path.dirname(os.path.dirname(__file__)))


def load_test_dataset(filepath: str = "evaluation/test_dataset.json") -> List[Dict]:
    """Load test queries and ground truth"""
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data['test_queries']


def calculate_recall_at_k(retrieved_docs: List[str], relevant_docs: List[str], k: int = 3) -> float:
    """
    Calculate Recall@k: whether at least one relevant document is in top-k results
    
    Args:
        retrieved_docs: List of retrieved document sources (e.g., ["async_await.md_0", "gc.md_1"])
        relevant_docs: List of relevant document sources (e.g., ["async_await.md"])
        k: Number of top results to consider
        
    Returns:
        1.0 if at least one relevant doc is found in top-k, 0.0 otherwise
    """
    
    retrieved_sources = set()
    for doc_id in retrieved_docs[:k]:
        if '_' in doc_id and doc_id[-1].isdigit():
            source = doc_id.rsplit('_', 1)[0]
        else:
            source = doc_id
        retrieved_sources.add(source)
    
    relevant_set = set(relevant_docs)
    return 1.0 if retrieved_sources.intersection(relevant_set) else 0.0


def evaluate_answer_relevance(query: str, answer: str, client: OpenAI) -> float:
    """
    Use LLM-as-judge to evaluate answer relevance
    
    Returns a score from 0.0 to 1.0
    """
    judge_prompt = f"""You are an expert evaluator of question-answering systems.

Evaluate the following answer's relevance to the given question on a scale from 0.0 to 1.0:
- 1.0: Perfectly relevant, directly answers the question with accurate information
- 0.7-0.9: Mostly relevant, answers the question but may miss some details
- 0.4-0.6: Partially relevant, provides some related information
- 0.1-0.3: Barely relevant, mostly off-topic
- 0.0: Completely irrelevant or "I don't know" type response

Question: {query}

Answer: {answer}

Provide only a numeric score (e.g., 0.85). No explanation needed."""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "user", "content": judge_prompt}
        ],
        temperature=0
    )
    
    try:
        score = float(response.choices[0].message.content.strip())
        return max(0.0, min(1.0, score))
    except:
        return 0.5


def evaluate_rag_system(rag_module, test_queries: List[Dict], output_file: str = None) -> Dict:
    """
    Evaluate RAG system on test dataset
    
    Args:
        rag_module: The RAG module to evaluate (must have ask() and collection)
        test_queries: List of test query dictionaries
        output_file: Optional file to save detailed results
        
    Returns:
        Dictionary with evaluation metrics
    """
    client = OpenAI()
    
    results = {
        'timestamp': datetime.now().isoformat(),
        'total_queries': len(test_queries),
        'recall_at_3_scores': [],
        'answer_relevance_scores': [],
        'detailed_results': []
    }
    
    print(f"\n{'='*60}")
    print(f"Starting RAG Evaluation - {len(test_queries)} queries")
    print(f"{'='*60}\n")
    
    for i, test_case in enumerate(test_queries, 1):
        query_id = test_case['id']
        query = test_case['query']
        relevant_docs = test_case['relevant_docs']
        
        print(f"[{i}/{len(test_queries)}] Testing: {query[:60]}...")
        
        answer = rag_module.ask(query)
        
        query_embedding = client.embeddings.create(
            model="text-embedding-3-small",
            input=query
        ).data[0].embedding
        
        retrieval_results = rag_module.collection.query(
            query_embeddings=[query_embedding],
            n_results=3
        )
        
        retrieved_ids = retrieval_results['ids'][0]
        
        recall_score = calculate_recall_at_k(retrieved_ids, relevant_docs, k=3)
        results['recall_at_3_scores'].append(recall_score)
        
        relevance_score = evaluate_answer_relevance(query, answer, client)
        results['answer_relevance_scores'].append(relevance_score)
        
        detailed = {
            'query_id': query_id,
            'query': query,
            'relevant_docs': relevant_docs,
            'retrieved_ids': retrieved_ids,
            'recall_at_3': recall_score,
            'answer': answer[:200] + '...' if len(answer) > 200 else answer,
            'answer_relevance': relevance_score
        }
        results['detailed_results'].append(detailed)
        
        print(f"  ✓ Recall@3: {recall_score:.2f} | Answer Relevance: {relevance_score:.2f}")
    
    results['avg_recall_at_3'] = sum(results['recall_at_3_scores']) / len(results['recall_at_3_scores'])
    results['avg_answer_relevance'] = sum(results['answer_relevance_scores']) / len(results['answer_relevance_scores'])
    
    print(f"\n{'='*60}")
    print("EVALUATION SUMMARY")
    print(f"{'='*60}")
    print(f"Average Recall@3:          {results['avg_recall_at_3']:.2%}")
    print(f"Average Answer Relevance:  {results['avg_answer_relevance']:.2%}")
    print(f"{'='*60}\n")
    
    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"✓ Detailed results saved to: {output_file}")
    
    return results


def compare_results(baseline_file: str, enhanced_file: str):
    """Compare baseline and enhanced results"""
    with open(baseline_file, 'r', encoding='utf-8') as f:
        baseline = json.load(f)
    
    with open(enhanced_file, 'r', encoding='utf-8') as f:
        enhanced = json.load(f)
    
    print(f"\n{'='*60}")
    print("COMPARISON: Baseline vs Enhanced")
    print(f"{'='*60}")
    
    baseline_recall = baseline['avg_recall_at_3']
    enhanced_recall = enhanced['avg_recall_at_3']
    recall_improvement = ((enhanced_recall - baseline_recall) / baseline_recall) * 100 if baseline_recall > 0 else 0
    
    print(f"\nRecall@3:")
    print(f"  Baseline:   {baseline_recall:.2%}")
    print(f"  Enhanced:   {enhanced_recall:.2%}")
    print(f"  Change:     {recall_improvement:+.1f}%")
    
    baseline_relevance = baseline['avg_answer_relevance']
    enhanced_relevance = enhanced['avg_answer_relevance']
    relevance_improvement = ((enhanced_relevance - baseline_relevance) / baseline_relevance) * 100 if baseline_relevance > 0 else 0
    
    print(f"\nAnswer Relevance:")
    print(f"  Baseline:   {baseline_relevance:.2%}")
    print(f"  Enhanced:   {enhanced_relevance:.2%}")
    print(f"  Change:     {relevance_improvement:+.1f}%")
    
    print(f"\n{'='*60}\n")
    
    return {
        'recall_improvement_pct': recall_improvement,
        'relevance_improvement_pct': relevance_improvement
    }


if __name__ == "__main__":
    print("RAG Evaluation Framework")
    print("========================")
    print("\nUsage:")
    print("  from evaluation.test_rag import evaluate_rag_system, load_test_dataset")
    print("  import rag")
    print("  test_queries = load_test_dataset()")
    print("  results = evaluate_rag_system(rag, test_queries, 'results_baseline.json')")
