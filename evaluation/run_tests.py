"""Evaluation script for RAG engine."""

import json
import sys
from pathlib import Path
from typing import Dict, List
import logging

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.rag_engine import RAGEngine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Evaluator:
    """Evaluates RAG engine performance."""
    
    def __init__(self):
        """Initialize evaluator."""
        self.rag_engine = RAGEngine()
        self.results = []
    
    def load_test_queries(self, test_file: Path) -> Dict:
        """
        Load test queries from JSON file.
        
        Args:
            test_file: Path to test queries JSON file
            
        Returns:
            Dictionary of test queries
        """
        with open(test_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def evaluate_contract_audit(self, test_case: Dict) -> Dict:
        """
        Evaluate contract audit test case.
        
        Args:
            test_case: Test case dictionary
            
        Returns:
            Evaluation result
        """
        logger.info(f"Evaluating: {test_case['name']}")
        
        try:
            result = self.rag_engine.analyze_contract(
                test_case['contract_code'],
                query_type="contract_audit"
            )
            
            # Check if expected findings are mentioned
            report_lower = result['report'].lower()
            findings_found = []
            findings_missing = []
            
            for finding in test_case.get('expected_findings', []):
                if finding.lower() in report_lower:
                    findings_found.append(finding)
                else:
                    findings_missing.append(finding)
            
            score = len(findings_found) / len(test_case['expected_findings']) if test_case['expected_findings'] else 0
            
            return {
                'test_id': test_case['id'],
                'test_name': test_case['name'],
                'status': 'passed' if score >= 0.5 else 'partial' if score > 0 else 'failed',
                'score': score,
                'findings_found': findings_found,
                'findings_missing': findings_missing,
                'expected_severity': test_case.get('severity', 'unknown'),
                'report_length': len(result['report']),
                'docs_retrieved': len(result['retrieved_docs'])
            }
        except Exception as e:
            logger.error(f"Error evaluating {test_case['name']}: {e}")
            return {
                'test_id': test_case['id'],
                'test_name': test_case['name'],
                'status': 'error',
                'error': str(e)
            }
    
    def evaluate_defi_query(self, test_case: Dict) -> Dict:
        """
        Evaluate DeFi query test case.
        
        Args:
            test_case: Test case dictionary
            
        Returns:
            Evaluation result
        """
        logger.info(f"Evaluating: {test_case['name']}")
        
        try:
            result = self.rag_engine.evaluate_defi_protocol(test_case['query'])
            
            # Check if expected topics are mentioned
            report_lower = result['report'].lower()
            topics_found = []
            topics_missing = []
            
            for topic in test_case.get('expected_topics', []):
                if topic.lower() in report_lower:
                    topics_found.append(topic)
                else:
                    topics_missing.append(topic)
            
            score = len(topics_found) / len(test_case['expected_topics']) if test_case['expected_topics'] else 0
            
            return {
                'test_id': test_case['id'],
                'test_name': test_case['name'],
                'status': 'passed' if score >= 0.5 else 'partial' if score > 0 else 'failed',
                'score': score,
                'topics_found': topics_found,
                'topics_missing': topics_missing,
                'report_length': len(result['report']),
                'docs_retrieved': len(result['retrieved_docs'])
            }
        except Exception as e:
            logger.error(f"Error evaluating {test_case['name']}: {e}")
            return {
                'test_id': test_case['id'],
                'test_name': test_case['name'],
                'status': 'error',
                'error': str(e)
            }
    
    def evaluate_general_question(self, test_case: Dict) -> Dict:
        """
        Evaluate general question test case.
        
        Args:
            test_case: Test case dictionary
            
        Returns:
            Evaluation result
        """
        logger.info(f"Evaluating: {test_case['name']}")
        
        try:
            result = self.rag_engine.answer_question(test_case['query'])
            
            # Check if expected topics are mentioned
            answer_lower = result['answer'].lower()
            topics_found = []
            topics_missing = []
            
            for topic in test_case.get('expected_topics', []):
                if topic.lower() in answer_lower:
                    topics_found.append(topic)
                else:
                    topics_missing.append(topic)
            
            score = len(topics_found) / len(test_case['expected_topics']) if test_case['expected_topics'] else 0
            
            return {
                'test_id': test_case['id'],
                'test_name': test_case['name'],
                'status': 'passed' if score >= 0.5 else 'partial' if score > 0 else 'failed',
                'score': score,
                'topics_found': topics_found,
                'topics_missing': topics_missing,
                'answer_length': len(result['answer']),
                'docs_retrieved': len(result['retrieved_docs'])
            }
        except Exception as e:
            logger.error(f"Error evaluating {test_case['name']}: {e}")
            return {
                'test_id': test_case['id'],
                'test_name': test_case['name'],
                'status': 'error',
                'error': str(e)
            }
    
    def run_all_tests(self, test_file: Path) -> Dict:
        """
        Run all test cases.
        
        Args:
            test_file: Path to test queries file
            
        Returns:
            Summary of all test results
        """
        test_queries = self.load_test_queries(test_file)
        all_results = []
        
        # Contract audits
        logger.info("Running contract audit tests...")
        for test_case in test_queries.get('contract_audits', []):
            result = self.evaluate_contract_audit(test_case)
            all_results.append(result)
        
        # DeFi queries
        logger.info("Running DeFi query tests...")
        for test_case in test_queries.get('defi_queries', []):
            result = self.evaluate_defi_query(test_case)
            all_results.append(result)
        
        # General questions
        logger.info("Running general question tests...")
        for test_case in test_queries.get('general_questions', []):
            result = self.evaluate_general_question(test_case)
            all_results.append(result)
        
        # Calculate summary
        total = len(all_results)
        passed = sum(1 for r in all_results if r.get('status') == 'passed')
        partial = sum(1 for r in all_results if r.get('status') == 'partial')
        failed = sum(1 for r in all_results if r.get('status') == 'failed')
        errors = sum(1 for r in all_results if r.get('status') == 'error')
        
        avg_score = sum(r.get('score', 0) for r in all_results if 'score' in r) / total if total > 0 else 0
        
        summary = {
            'total_tests': total,
            'passed': passed,
            'partial': partial,
            'failed': failed,
            'errors': errors,
            'average_score': avg_score,
            'results': all_results
        }
        
        return summary
    
    def print_report(self, summary: Dict):
        """
        Print evaluation report.
        
        Args:
            summary: Test summary dictionary
        """
        print("\n" + "="*60)
        print("EVALUATION REPORT")
        print("="*60)
        print(f"Total Tests: {summary['total_tests']}")
        print(f"Passed: {summary['passed']} ({summary['passed']/summary['total_tests']*100:.1f}%)")
        print(f"Partial: {summary['partial']} ({summary['partial']/summary['total_tests']*100:.1f}%)")
        print(f"Failed: {summary['failed']} ({summary['failed']/summary['total_tests']*100:.1f}%)")
        print(f"Errors: {summary['errors']} ({summary['errors']/summary['total_tests']*100:.1f}%)")
        print(f"Average Score: {summary['average_score']:.2%}")
        print("="*60)
        
        print("\nDetailed Results:")
        print("-"*60)
        for result in summary['results']:
            status_icon = "✅" if result['status'] == 'passed' else "⚠️" if result['status'] == 'partial' else "❌" if result['status'] == 'failed' else "💥"
            print(f"{status_icon} {result['test_name']} ({result['test_id']})")
            if 'score' in result:
                print(f"   Score: {result['score']:.2%}")
            if 'findings_found' in result:
                print(f"   Found: {', '.join(result['findings_found'])}")
            if 'findings_missing' in result:
                print(f"   Missing: {', '.join(result['findings_missing'])}")
            if 'error' in result:
                print(f"   Error: {result['error']}")
            print()


def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Evaluate RAG engine')
    parser.add_argument('--test-file', type=str, default='evaluation/test_queries.json',
                       help='Path to test queries JSON file')
    parser.add_argument('--output', type=str, default='evaluation/results.json',
                       help='Path to save results JSON file')
    
    args = parser.parse_args()
    
    evaluator = Evaluator()
    summary = evaluator.run_all_tests(Path(args.test_file))
    
    # Print report
    evaluator.print_report(summary)
    
    # Save results
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    
    print(f"\nResults saved to: {output_path}")


if __name__ == '__main__':
    main()

