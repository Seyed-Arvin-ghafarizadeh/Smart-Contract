"""Build vector store from processed documents using ChromaDB."""

import json
import os
from pathlib import Path
from typing import List, Dict, Optional
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VectorStoreBuilder:
    """Builds and manages ChromaDB vector store."""
    
    def __init__(
        self,
        collection_name: str = "defi_auditor_docs",
        embedding_model: str = "all-MiniLM-L6-v2",
        persist_directory: str = "vector_store"
    ):
        """
        Initialize vector store builder.
        
        Args:
            collection_name: Name of ChromaDB collection
            embedding_model: Sentence Transformers model name
            persist_directory: Directory to persist ChromaDB
        """
        self.collection_name = collection_name
        self.persist_directory = persist_directory
        self.embedding_model_name = embedding_model
        
        # Initialize embedding model
        logger.info(f"Loading embedding model: {embedding_model}")
        self.embedding_model = SentenceTransformer(embedding_model)
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        try:
            self.collection = self.client.get_collection(name=collection_name)
            logger.info(f"Loaded existing collection: {collection_name}")
        except Exception:
            self.collection = self.client.create_collection(
                name=collection_name,
                metadata={"description": "DeFi Auditor knowledge base"}
            )
            logger.info(f"Created new collection: {collection_name}")
    
    def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for text.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
        """
        embedding = self.embedding_model.encode(text, convert_to_numpy=True)
        return embedding.tolist()
    
    def add_documents(self, chunks: List[Dict]) -> None:
        """
        Add documents to vector store.
        
        Args:
            chunks: List of chunk dictionaries with 'content' and 'metadata'
        """
        if not chunks:
            logger.warning("No chunks to add")
            return
        
        logger.info(f"Adding {len(chunks)} chunks to vector store...")
        
        # Prepare data
        ids = []
        documents = []
        metadatas = []
        embeddings = []
        
        for i, chunk in enumerate(chunks):
            chunk_id = f"chunk_{i}_{chunk['metadata'].get('chunk_index', i)}"
            content = chunk['content']
            metadata = chunk['metadata']
            
            # Generate embedding
            embedding = self.embed_text(content)
            
            ids.append(chunk_id)
            documents.append(content)
            metadatas.append(metadata)
            embeddings.append(embedding)
        
        # Add to collection in batches
        batch_size = 100
        for i in range(0, len(ids), batch_size):
            batch_ids = ids[i:i + batch_size]
            batch_docs = documents[i:i + batch_size]
            batch_metas = metadatas[i:i + batch_size]
            batch_embeds = embeddings[i:i + batch_size]
            
            self.collection.add(
                ids=batch_ids,
                documents=batch_docs,
                metadatas=batch_metas,
                embeddings=batch_embeds
            )
            logger.info(f"Added batch {i // batch_size + 1} ({len(batch_ids)} chunks)")
        
        logger.info(f"Successfully added {len(chunks)} chunks to vector store")
    
    def load_from_json(self, json_path: Path) -> None:
        """
        Load chunks from JSON file and add to vector store.
        
        Args:
            json_path: Path to JSON file with processed chunks
        """
        if not json_path.exists():
            raise FileNotFoundError(f"JSON file not found: {json_path}")
        
        logger.info(f"Loading chunks from: {json_path}")
        with open(json_path, 'r', encoding='utf-8') as f:
            chunks = json.load(f)
        
        self.add_documents(chunks)
    
    def get_collection_info(self) -> Dict:
        """Get information about the collection."""
        count = self.collection.count()
        return {
            'collection_name': self.collection_name,
            'document_count': count,
            'embedding_model': self.embedding_model_name,
            'persist_directory': self.persist_directory
        }
    
    def clear_collection(self) -> None:
        """Clear all documents from the collection."""
        logger.warning("Clearing collection...")
        self.client.delete_collection(name=self.collection_name)
        self.collection = self.client.create_collection(
            name=self.collection_name,
            metadata={"description": "DeFi Auditor knowledge base"}
        )
        logger.info("Collection cleared")


def main():
    """Main function for command-line usage."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Build vector store from processed documents')
    parser.add_argument('--input', type=str, default='data/clean/processed_chunks.json',
                       help='Input JSON file with processed chunks')
    parser.add_argument('--collection', type=str, default='defi_auditor_docs',
                       help='ChromaDB collection name')
    parser.add_argument('--model', type=str, default='all-MiniLM-L6-v2',
                       help='Sentence Transformers model name')
    parser.add_argument('--persist-dir', type=str, default='vector_store',
                       help='Directory to persist ChromaDB')
    parser.add_argument('--clear', action='store_true',
                       help='Clear existing collection before adding')
    
    args = parser.parse_args()
    
    builder = VectorStoreBuilder(
        collection_name=args.collection,
        embedding_model=args.model,
        persist_directory=args.persist_dir
    )
    
    if args.clear:
        builder.clear_collection()
    
    input_path = Path(args.input)
    builder.load_from_json(input_path)
    
    # Print collection info
    info = builder.get_collection_info()
    print("\n" + "="*50)
    print("Vector Store Information:")
    print("="*50)
    for key, value in info.items():
        print(f"  {key}: {value}")
    print("="*50)


if __name__ == '__main__':
    main()

