"""Document retrieval module for RAG."""

from pathlib import Path
from typing import List, Dict, Optional
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DocumentRetriever:
    """Retrieves relevant documents from vector store."""
    
    def __init__(
        self,
        collection_name: str = "defi_auditor_docs",
        embedding_model: str = "all-MiniLM-L6-v2",
        persist_directory: str = "vector_store"
    ):
        """
        Initialize document retriever.
        
        Args:
            collection_name: Name of ChromaDB collection
            embedding_model: Sentence Transformers model name
            persist_directory: Directory where ChromaDB is persisted
        """
        self.collection_name = collection_name
        self.persist_directory = persist_directory
        
        # Initialize embedding model
        logger.info(f"Loading embedding model: {embedding_model}")
        self.embedding_model = SentenceTransformer(embedding_model)
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get collection
        try:
            self.collection = self.client.get_collection(name=collection_name)
            logger.info(f"Loaded collection: {collection_name}")
        except Exception as e:
            logger.error(f"Failed to load collection: {e}")
            raise
    
    def embed_query(self, query: str) -> List[float]:
        """
        Generate embedding for query.
        
        Args:
            query: Query text
            
        Returns:
            Embedding vector
        """
        embedding = self.embedding_model.encode(query, convert_to_numpy=True)
        return embedding.tolist()
    
    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        filter_metadata: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Retrieve top-k relevant documents.
        
        Args:
            query: Query text
            top_k: Number of documents to retrieve
            filter_metadata: Optional metadata filters
            
        Returns:
            List of retrieved documents with content, metadata, and distance
        """
        # Embed query
        query_embedding = self.embed_query(query)
        
        # Build query
        query_kwargs = {
            "query_embeddings": [query_embedding],
            "n_results": top_k,
        }
        
        if filter_metadata:
            query_kwargs["where"] = filter_metadata
        
        # Query collection
        results = self.collection.query(**query_kwargs)
        
        # Format results
        retrieved_docs = []
        
        if results['ids'] and len(results['ids'][0]) > 0:
            for i in range(len(results['ids'][0])):
                doc = {
                    'content': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'distance': results['distances'][0][i] if 'distances' in results else None,
                    'id': results['ids'][0][i]
                }
                retrieved_docs.append(doc)
        
        logger.info(f"Retrieved {len(retrieved_docs)} documents for query")
        return retrieved_docs
    
    def retrieve_with_scores(
        self,
        query: str,
        top_k: int = 5,
        min_score: float = 0.0
    ) -> List[Dict]:
        """
        Retrieve documents with similarity scores.
        
        Args:
            query: Query text
            top_k: Number of documents to retrieve
            min_score: Minimum similarity score threshold
            
        Returns:
            List of retrieved documents with scores
        """
        docs = self.retrieve(query, top_k=top_k)
        
        # Filter by minimum score (lower distance = higher similarity)
        # ChromaDB uses cosine distance, so 0 = identical, 1 = orthogonal
        filtered_docs = []
        for doc in docs:
            if doc['distance'] is not None:
                # Convert distance to similarity score (1 - distance)
                similarity = 1.0 - doc['distance']
                doc['similarity'] = similarity
                if similarity >= min_score:
                    filtered_docs.append(doc)
            else:
                filtered_docs.append(doc)
        
        return filtered_docs
    
    def format_context(self, retrieved_docs: List[Dict], max_length: int = 4000) -> str:
        """
        Format retrieved documents as context string.
        
        Args:
            retrieved_docs: List of retrieved documents
            max_length: Maximum length of context in characters
            
        Returns:
            Formatted context string
        """
        context_parts = []
        current_length = 0
        
        for i, doc in enumerate(retrieved_docs):
            source = doc['metadata'].get('source', 'Unknown')
            content = doc['content']
            
            doc_text = f"[Source: {source}]\n{content}\n\n"
            
            if current_length + len(doc_text) > max_length:
                break
            
            context_parts.append(doc_text)
            current_length += len(doc_text)
        
        return "\n".join(context_parts)
    
    def get_collection_stats(self) -> Dict:
        """Get statistics about the collection."""
        count = self.collection.count()
        return {
            'collection_name': self.collection_name,
            'document_count': count
        }

