"""RAG engine that orchestrates retrieval and LLM reasoning."""

from typing import Optional, Dict, List
import logging

from src.retriever import DocumentRetriever
from src.prompt_templates import PromptTemplates, get_prompt_template
from src.llm_deepseek import DeepSeekLLM
from src.blockchain_api import DeFiAPIClient

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RAGEngine:
    """Main RAG engine for contract analysis and DeFi evaluation."""
    
    def __init__(
        self,
        collection_name: str = "defi_auditor_docs",
        embedding_model: str = "all-MiniLM-L6-v2",
        persist_directory: str = "vector_store",
        top_k: int = 5,
        llm_model: str = "deepseek-chat"
    ):
        """
        Initialize RAG engine.
        
        Args:
            collection_name: ChromaDB collection name
            embedding_model: Sentence Transformers model name
            persist_directory: ChromaDB persist directory
            top_k: Number of documents to retrieve
            llm_model: DeepSeek model name
        """
        self.top_k = top_k
        
        # Initialize components
        logger.info("Initializing RAG engine components...")
        self.retriever = DocumentRetriever(
            collection_name=collection_name,
            embedding_model=embedding_model,
            persist_directory=persist_directory
        )
        
        self.llm = DeepSeekLLM(model=llm_model)
        
        self.blockchain_client = DeFiAPIClient()
        
        logger.info("RAG engine initialized")
    
    def analyze_contract(
        self,
        contract_code: str,
        contract_address: Optional[str] = None,
        query_type: str = "contract_audit"
    ) -> Dict:
        """
        Analyze smart contract code.
        
        Args:
            contract_code: Smart contract code to analyze
            contract_address: Optional contract address for on-chain data
            query_type: Type of analysis (contract_audit, code_optimization)
            
        Returns:
            Analysis result with report and metadata
        """
        logger.info(f"Analyzing contract (type: {query_type})...")
        
        # Retrieve relevant context
        query = self._build_retrieval_query(contract_code, query_type)
        retrieved_docs = self.retriever.retrieve_with_scores(query, top_k=self.top_k)
        
        # Format context
        context = self.retriever.format_context(retrieved_docs)
        
        # Get on-chain data if address provided
        on_chain_data = None
        if contract_address:
            logger.info(f"Fetching on-chain data for address: {contract_address}")
            on_chain_data = self.blockchain_client.format_on_chain_data(contract_address)
        
        # Get appropriate prompt template
        template_func = get_prompt_template(query_type)
        
        if query_type == "contract_audit":
            prompt = template_func(context, contract_code, on_chain_data)
        elif query_type == "code_optimization":
            prompt = template_func(context, contract_code)
        else:
            prompt = template_func(context, contract_code, on_chain_data)
        
        # Generate response
        logger.info("Generating analysis with LLM...")
        report = self.llm.generate(
            prompt,
            temperature=0.7,
            max_tokens=4000
        )
        
        return {
            "report": report,
            "retrieved_docs": [
                {
                    "content": doc["content"][:200] + "..." if len(doc["content"]) > 200 else doc["content"],
                    "source": doc["metadata"].get("source", "Unknown"),
                    "similarity": doc.get("similarity", 0.0)
                }
                for doc in retrieved_docs
            ],
            "on_chain_data": on_chain_data,
            "query_type": query_type
        }
    
    def evaluate_defi_protocol(
        self,
        protocol_query: str,
        protocol_address: Optional[str] = None
    ) -> Dict:
        """
        Evaluate DeFi protocol.
        
        Args:
            protocol_query: Query about the DeFi protocol
            protocol_address: Optional protocol contract address
            
        Returns:
            Evaluation result with report and metadata
        """
        logger.info("Evaluating DeFi protocol...")
        
        # Retrieve relevant context
        retrieved_docs = self.retriever.retrieve_with_scores(
            protocol_query,
            top_k=self.top_k
        )
        
        # Format context
        context = self.retriever.format_context(retrieved_docs)
        
        # Get on-chain data if address provided
        on_chain_data = None
        if protocol_address:
            logger.info(f"Fetching on-chain data for address: {protocol_address}")
            on_chain_data = self.blockchain_client.format_on_chain_data(protocol_address)
        
        # Generate prompt
        prompt = PromptTemplates.defi_protocol_prompt(
            context,
            protocol_query,
            on_chain_data
        )
        
        # Generate response
        logger.info("Generating evaluation with LLM...")
        report = self.llm.generate(
            prompt,
            temperature=0.7,
            max_tokens=4000
        )
        
        return {
            "report": report,
            "retrieved_docs": [
                {
                    "content": doc["content"][:200] + "..." if len(doc["content"]) > 200 else doc["content"],
                    "source": doc["metadata"].get("source", "Unknown"),
                    "similarity": doc.get("similarity", 0.0)
                }
                for doc in retrieved_docs
            ],
            "on_chain_data": on_chain_data,
            "query_type": "defi_protocol"
        }
    
    def answer_question(self, question: str) -> Dict:
        """
        Answer a general question.
        
        Args:
            question: User's question
            
        Returns:
            Answer with context
        """
        logger.info("Answering question...")
        
        # Retrieve relevant context
        retrieved_docs = self.retriever.retrieve_with_scores(question, top_k=self.top_k)
        
        # Format context
        context = self.retriever.format_context(retrieved_docs)
        
        # Generate prompt
        prompt = PromptTemplates.general_query_prompt(context, question)
        
        # Generate response
        logger.info("Generating answer with LLM...")
        answer = self.llm.generate(
            prompt,
            temperature=0.7,
            max_tokens=2000
        )
        
        return {
            "answer": answer,
            "retrieved_docs": [
                {
                    "content": doc["content"][:200] + "..." if len(doc["content"]) > 200 else doc["content"],
                    "source": doc["metadata"].get("source", "Unknown"),
                    "similarity": doc.get("similarity", 0.0)
                }
                for doc in retrieved_docs
            ],
            "query_type": "general"
        }
    
    def _build_retrieval_query(self, contract_code: str, query_type: str) -> str:
        """
        Build retrieval query from contract code.
        
        Args:
            contract_code: Contract code
            query_type: Type of query
            
        Returns:
            Query string for retrieval
        """
        # Extract key terms from contract code
        lines = contract_code.split('\n')[:20]  # First 20 lines
        code_snippet = '\n'.join(lines)
        
        if query_type == "contract_audit":
            return f"smart contract security audit vulnerabilities {code_snippet}"
        elif query_type == "code_optimization":
            return f"solidity gas optimization best practices {code_snippet}"
        else:
            return code_snippet
    
    def get_engine_info(self) -> Dict:
        """Get information about the RAG engine."""
        stats = self.retriever.get_collection_stats()
        return {
            **stats,
            "top_k": self.top_k,
            "llm_model": self.llm.model
        }

