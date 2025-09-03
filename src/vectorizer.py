"""
Text Vectorizer Module
Handles the generation of embeddings using OpenAI's text-embedding models
"""

from typing import List, Dict, Any
from openai import OpenAI
import time


class TextVectorizer:
    """
    Generates embeddings for text chunks using OpenAI's API
    Manages batching and rate limiting for efficient processing
    """
    
    def __init__(self, api_key: str, model: str = "text-embedding-ada-002"):
        """
        Initialize the vectorizer with OpenAI API key
        
        Args:
            api_key: OpenAI API key
            model: Embedding model to use (default: text-embedding-ada-002)
        """
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.batch_size = 20  # Process embeddings in batches
        self.rate_limit_delay = 0.5  # Delay between batches in seconds
    
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of texts
        
        Args:
            texts: List of text strings to embed
            
        Returns:
            List of embedding vectors (1536 dimensions for ada-002)
        """
        all_embeddings = []
        
        # Process in batches to avoid rate limits
        for i in range(0, len(texts), self.batch_size):
            batch = texts[i:i + self.batch_size]
            
            try:
                response = self.client.embeddings.create(
                    model=self.model,
                    input=batch
                )
                
                embeddings = [item.embedding for item in response.data]
                all_embeddings.extend(embeddings)
                
                # Rate limit delay between batches
                if i + self.batch_size < len(texts):
                    time.sleep(self.rate_limit_delay)
                    
            except Exception as e:
                print(f"Error generating embeddings for batch {i//self.batch_size}: {e}")
                # Add empty embeddings for failed batch
                all_embeddings.extend([[0] * 1536 for _ in batch])
        
        return all_embeddings
    
    def add_embeddings_to_chunks(self, chunks: List[Dict]) -> List[Dict]:
        """
        Add embedding vectors to chunk documents
        
        Args:
            chunks: List of chunk dictionaries
            
        Returns:
            List of chunks with added 'vector' field
        """
        # Extract texts from chunks
        texts = [chunk.get('chunk_text', '') for chunk in chunks]
        
        # Generate embeddings
        print(f"Generating embeddings for {len(texts)} chunks...")
        embeddings = self.generate_embeddings(texts)
        
        # Add embeddings to chunks
        for chunk, embedding in zip(chunks, embeddings):
            chunk['vector'] = embedding
        
        return chunks
    
    def generate_single_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a single text
        
        Args:
            text: Text string to embed
            
        Returns:
            Embedding vector (1536 dimensions)
        """
        try:
            response = self.client.embeddings.create(
                model=self.model,
                input=text
            )
            
            return response.data[0].embedding
            
        except Exception as e:
            print(f"Error generating embedding: {e}")
            return [0] * 1536  # Return zero vector on error
