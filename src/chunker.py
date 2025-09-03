"""
Article Chunker Module
Implements SPYDER pipeline chunking strategy for article processing
"""

from typing import List, Dict, Any
from datetime import datetime
from langchain.text_splitter import RecursiveCharacterTextSplitter


class ArticleChunker:
    """
    Handles the chunking of text following SPYDER pipeline configuration:
    - by_title strategy
    - 2048 max characters
    - 300 character overlap
    - Combine small chunks under 400 characters
    - Force new chunks after 1600 characters
    """
    
    def __init__(self):
        """Initialize the chunker with SPYDER configuration"""
        self.text_splitter = RecursiveCharacterTextSplitter(
            separators=["\n\n", "\n", ".", "!", "?", ",", " ", ""],
            chunk_size=2048,  # Max Characters
            chunk_overlap=300,  # Overlap
            length_function=len,
            is_separator_regex=False,
            keep_separator=True,  # Include Original Elements
        )
        self.min_chunk_size = 400  # Combine under N chars
        self.force_split_size = 1600  # New after N chars
    
    def create_chunks_with_metadata(self, text: str, articles_metadata: List[Dict]) -> List[Dict]:
        """
        Create chunks from text with associated article metadata
        
        Args:
            text: Full text to be chunked
            articles_metadata: List of article metadata dictionaries
            
        Returns:
            List of chunk dictionaries with metadata
        """
        # Split the text into initial chunks
        chunks = self.text_splitter.split_text(text)
        
        # Create chunk documents with metadata
        chunk_documents = self._create_chunk_documents(chunks, articles_metadata)
        
        # Apply small chunk merging (combine under 400 chars)
        merged_chunks = self._merge_small_chunks(chunk_documents)
        
        # Apply force splitting (new after 1600 chars)
        final_chunks = self._force_split_large_chunks(merged_chunks)
        
        return final_chunks
    
    def _create_chunk_documents(self, chunks: List[str], articles_metadata: List[Dict]) -> List[Dict]:
        """
        Create chunk documents with article metadata association
        
        Args:
            chunks: List of text chunks
            articles_metadata: List of article metadata
            
        Returns:
            List of chunk documents with metadata
        """
        chunk_documents = []
        
        for i, chunk in enumerate(chunks):
            # Try to match chunk with article based on content overlap
            matched_article = self._match_chunk_to_article(chunk, articles_metadata)
            
            chunk_doc = {
                "chunk_id": f"chunk_{i}",
                "chunk_text": chunk,
                "chunk_index": i,
                "chunk_size": len(chunk),
                "source_pdf": None,  # Will be set by processor
                "extraction_timestamp": datetime.now().isoformat(),
            }
            
            # Add article metadata if matched
            if matched_article:
                chunk_doc.update({
                    "article_source": matched_article.get("fonte"),
                    "article_date": matched_article.get("data"),
                    "article_title": matched_article.get("titulo"),
                    "article_summary": matched_article.get("resumo"),
                    "article_themes": matched_article.get("temas", [])
                })
            else:
                chunk_doc.update({
                    "article_source": None,
                    "article_date": None,
                    "article_title": None,
                    "article_summary": None,
                    "article_themes": []
                })
            
            chunk_documents.append(chunk_doc)
        
        return chunk_documents
    
    def _match_chunk_to_article(self, chunk: str, articles_metadata: List[Dict]) -> Dict:
        """
        Match a chunk to its corresponding article based on content
        
        Args:
            chunk: Text chunk
            articles_metadata: List of article metadata
            
        Returns:
            Matched article metadata or None
        """
        chunk_lower = chunk.lower()
        
        for article in articles_metadata:
            # Check if article title appears in chunk
            if article.get('titulo') and article['titulo'].lower() in chunk_lower:
                return article
            
            # Check for theme matches
            if article.get('temas'):
                theme_matches = sum(1 for tema in article['temas'] 
                                  if tema.lower() in chunk_lower)
                if theme_matches >= 2:  # If at least 2 themes match
                    return article
        
        return None
    
    def _merge_small_chunks(self, chunk_documents: List[Dict]) -> List[Dict]:
        """
        Merge chunks smaller than 400 characters with adjacent chunks
        
        Args:
            chunk_documents: List of chunk documents
            
        Returns:
            List of merged chunk documents
        """
        merged_chunks = []
        i = 0
        
        while i < len(chunk_documents):
            current_chunk = chunk_documents[i]
            
            # If chunk is small and not the last one
            if current_chunk["chunk_size"] < self.min_chunk_size and i < len(chunk_documents) - 1:
                next_chunk = chunk_documents[i + 1]
                
                # Merge with next chunk
                merged_text = current_chunk["chunk_text"] + " " + next_chunk["chunk_text"]
                
                # Create merged chunk
                merged_chunk = current_chunk.copy()
                merged_chunk["chunk_text"] = merged_text
                merged_chunk["chunk_size"] = len(merged_text)
                merged_chunk["chunk_id"] = f"merged_chunk_{len(merged_chunks)}"
                
                # Inherit metadata from both chunks
                if next_chunk.get("article_source") and not current_chunk.get("article_source"):
                    merged_chunk.update({
                        "article_source": next_chunk.get("article_source"),
                        "article_date": next_chunk.get("article_date"),
                        "article_title": next_chunk.get("article_title"),
                        "article_summary": next_chunk.get("article_summary"),
                        "article_themes": next_chunk.get("article_themes", [])
                    })
                
                merged_chunks.append(merged_chunk)
                i += 2  # Skip the next chunk as it's been merged
            else:
                merged_chunks.append(current_chunk)
                i += 1
        
        return merged_chunks
    
    def _force_split_large_chunks(self, chunks: List[Dict]) -> List[Dict]:
        """
        Force split chunks larger than 1600 characters
        
        Args:
            chunks: List of chunk documents
            
        Returns:
            List of final chunk documents
        """
        final_chunks = []
        
        for chunk in chunks:
            if chunk["chunk_size"] > self.force_split_size:
                # Split large chunks at 1600 characters
                text = chunk["chunk_text"]
                sub_chunks = [text[i:i+self.force_split_size] 
                             for i in range(0, len(text), self.force_split_size)]
                
                for j, sub_chunk in enumerate(sub_chunks):
                    new_chunk = chunk.copy()
                    new_chunk["chunk_text"] = sub_chunk
                    new_chunk["chunk_size"] = len(sub_chunk)
                    new_chunk["chunk_id"] = f"{chunk['chunk_id']}_part_{j}"
                    final_chunks.append(new_chunk)
            else:
                final_chunks.append(chunk)
        
        return final_chunks
