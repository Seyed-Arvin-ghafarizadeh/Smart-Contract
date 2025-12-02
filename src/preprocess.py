"""Document preprocessing module for cleaning and chunking documents."""

import os
import json
import re
from pathlib import Path
from typing import List, Dict, Optional
import tiktoken

try:
    import pypdf
    from bs4 import BeautifulSoup
    import markdown
except ImportError:
    print("Warning: Some document processing libraries not installed. Install with: pip install pypdf beautifulsoup4 markdown")


class DocumentPreprocessor:
    """Preprocesses documents for RAG: loads, cleans, and chunks text."""
    
    def __init__(self, chunk_size: int = 600, chunk_overlap: int = 100):
        """
        Initialize preprocessor.
        
        Args:
            chunk_size: Target chunk size in tokens (default: 600)
            chunk_overlap: Overlap between chunks in tokens (default: 100)
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.encoding = tiktoken.get_encoding("cl100k_base")  # GPT-4 tokenizer
    
    def load_document(self, file_path: Path) -> tuple[str, str]:
        """
        Load document from file.
        
        Args:
            file_path: Path to document file
            
        Returns:
            Tuple of (content, doc_type)
        """
        suffix = file_path.suffix.lower()
        
        if suffix == '.pdf':
            return self._load_pdf(file_path), 'pdf'
        elif suffix == '.md' or suffix == '.markdown':
            return self._load_markdown(file_path), 'markdown'
        elif suffix == '.html' or suffix == '.htm':
            return self._load_html(file_path), 'html'
        elif suffix == '.txt':
            return self._load_text(file_path), 'text'
        else:
            # Try as text file
            return self._load_text(file_path), 'text'
    
    def _load_pdf(self, file_path: Path) -> str:
        """Load text from PDF file."""
        try:
            text = ""
            with open(file_path, 'rb') as f:
                pdf_reader = pypdf.PdfReader(f)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            return text
        except Exception as e:
            print(f"Error loading PDF {file_path}: {e}")
            return ""
    
    def _load_markdown(self, file_path: Path) -> str:
        """Load text from Markdown file."""
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        # Convert markdown to plain text (remove formatting)
        html = markdown.markdown(content)
        soup = BeautifulSoup(html, 'html.parser')
        return soup.get_text()
    
    def _load_html(self, file_path: Path) -> str:
        """Load text from HTML file."""
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        soup = BeautifulSoup(content, 'html.parser')
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        return soup.get_text()
    
    def _load_text(self, file_path: Path) -> str:
        """Load text from plain text file."""
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def clean_text(self, text: str) -> str:
        """
        Clean text: remove extra whitespace, normalize.
        
        Args:
            text: Raw text content
            
        Returns:
            Cleaned text
        """
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove leading/trailing whitespace
        text = text.strip()
        # Remove very short lines (likely artifacts)
        lines = text.split('\n')
        lines = [line.strip() for line in lines if len(line.strip()) > 10]
        return '\n'.join(lines)
    
    def chunk_text(self, text: str, metadata: Dict) -> List[Dict]:
        """
        Split text into chunks with overlap.
        
        Args:
            text: Text to chunk
            metadata: Metadata to attach to each chunk
            
        Returns:
            List of chunk dictionaries with content and metadata
        """
        # Tokenize text
        tokens = self.encoding.encode(text)
        
        chunks = []
        start_idx = 0
        
        while start_idx < len(tokens):
            # Get chunk
            end_idx = min(start_idx + self.chunk_size, len(tokens))
            chunk_tokens = tokens[start_idx:end_idx]
            chunk_text = self.encoding.decode(chunk_tokens)
            
            # Create chunk dict
            chunk = {
                'content': chunk_text,
                'metadata': {
                    **metadata,
                    'chunk_index': len(chunks),
                    'start_token': start_idx,
                    'end_token': end_idx,
                }
            }
            chunks.append(chunk)
            
            # Move start index with overlap
            start_idx = end_idx - self.chunk_overlap
            if start_idx >= len(tokens) - self.chunk_overlap:
                break
        
        return chunks
    
    def process_directory(self, input_dir: Path, output_dir: Path) -> List[Dict]:
        """
        Process all documents in a directory.
        
        Args:
            input_dir: Directory containing raw documents
            output_dir: Directory to save processed chunks
            
        Returns:
            List of all processed chunks
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        
        all_chunks = []
        processed_files = []
        
        # Get all files
        file_paths = []
        for ext in ['*.pdf', '*.md', '*.markdown', '*.html', '*.htm', '*.txt']:
            file_paths.extend(input_dir.glob(ext))
            file_paths.extend(input_dir.glob(f'**/{ext}'))  # Recursive
        
        for file_path in file_paths:
            print(f"Processing: {file_path.name}")
            
            # Load document
            content, doc_type = self.load_document(file_path)
            if not content:
                continue
            
            # Clean text
            cleaned = self.clean_text(content)
            if not cleaned:
                continue
            
            # Create metadata
            metadata = {
                'source': str(file_path.relative_to(input_dir)),
                'filename': file_path.name,
                'doc_type': doc_type,
            }
            
            # Chunk text
            chunks = self.chunk_text(cleaned, metadata)
            all_chunks.extend(chunks)
            processed_files.append(file_path.name)
            
            print(f"  Created {len(chunks)} chunks from {file_path.name}")
        
        # Save chunks to JSON
        output_file = output_dir / 'processed_chunks.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(all_chunks, f, indent=2, ensure_ascii=False)
        
        print(f"\nProcessed {len(processed_files)} files into {len(all_chunks)} chunks")
        print(f"Saved to: {output_file}")
        
        return all_chunks


def main():
    """Main function for command-line usage."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Preprocess documents for RAG')
    parser.add_argument('--input', type=str, default='data/raw_docs',
                       help='Input directory with raw documents')
    parser.add_argument('--output', type=str, default='data/clean',
                       help='Output directory for processed chunks')
    parser.add_argument('--chunk-size', type=int, default=600,
                       help='Chunk size in tokens')
    parser.add_argument('--chunk-overlap', type=int, default=100,
                       help='Chunk overlap in tokens')
    
    args = parser.parse_args()
    
    preprocessor = DocumentPreprocessor(
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap
    )
    
    input_dir = Path(args.input)
    output_dir = Path(args.output)
    
    if not input_dir.exists():
        print(f"Error: Input directory {input_dir} does not exist")
        return
    
    preprocessor.process_directory(input_dir, output_dir)


if __name__ == '__main__':
    main()

