"""
Main PDF Article Processor
Handles the complete pipeline from PDF to vectorized chunks in LanceDB
"""

import os
import json
from typing import List, Dict, Any
from datetime import datetime
import pymupdf  # PyMuPDF for PDF reading
import lancedb
from .chunker import ArticleChunker
from .vectorizer import TextVectorizer
from openai import OpenAI


class PDFArticleProcessor:
    """
    Main processor class that orchestrates the entire pipeline:
    PDF -> Article Extraction -> Chunking -> Vectorization -> Storage
    """
    
    def __init__(self, pdf_path: str, openai_api_key: str = None):
        """
        Initialize the processor with PDF path and OpenAI API key
        
        Args:
            pdf_path: Path to the PDF file to process
            openai_api_key: OpenAI API key (defaults to environment variable)
        """
        self.pdf_path = pdf_path
        self.api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        
        if not self.api_key:
            raise ValueError("OpenAI API key is required. Set OPENAI_API_KEY environment variable or pass it as parameter")
        
        self.client = OpenAI(api_key=self.api_key)
        self.chunker = ArticleChunker()
        self.vectorizer = TextVectorizer(self.api_key)
        self.articles_metadata = []
        self.chunks = []
        
    def extract_text_from_pdf(self) -> str:
        """
        Extract all text from PDF using PyMuPDF
        
        Returns:
            Complete text content from the PDF
        """
        doc = pymupdf.open(self.pdf_path)
        full_text = ""
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            full_text += page.get_text()
            
        doc.close()
        return full_text
    
    def extract_articles_metadata(self, text: str) -> List[Dict]:
        """
        Use GPT-4 to extract article metadata from the combined text
        
        Args:
            text: The full text containing multiple articles
            
        Returns:
            List of dictionaries containing metadata for each article
        """
        prompt = """Você receberá um texto contendo vários artigos de notícias em português colados sequencialmente. Para CADA artigo individual no texto, extraia e organize as seguintes informações em formato JSON:

Para cada artigo, identifique e forneça:
1. fonte: Nome do veículo de comunicação (ex: Bloomberg, Estado de São Paulo, Folha de S.Paulo, Valor Econômico, etc.)
2. data: Data de publicação no formato DD/MM/AAAA (se disponível, senão null)
3. titulo: Título completo do artigo
4. resumo: Um resumo conciso de 2-3 frases capturando os pontos principais do artigo
5. temas: Lista de até 10 temas/tópicos principais abordados no artigo

Retorne APENAS um array JSON com todos os artigos encontrados, sem texto adicional.
Exemplo de formato:
[
  {
    "fonte": "Bloomberg",
    "data": "15/03/2024",
    "titulo": "Título do artigo",
    "resumo": "Resumo do artigo...",
    "temas": ["tema1", "tema2", "tema3"]
  }
]

Texto para análise:
"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",  # Can be changed to "gpt-4" for better results
                messages=[
                    {
                        "role": "system", 
                        "content": "Você é um assistente especializado em extrair informações estruturadas de artigos de notícias em português."
                    },
                    {"role": "user", "content": prompt + text}
                ],
                temperature=0.1,
                max_tokens=4000
            )
            
            # Parse the JSON response
            result = response.choices[0].message.content
            
            # Clean up the response if needed
            result = result.strip()
            if result.startswith("```json"):
                result = result[7:]
            if result.endswith("```"):
                result = result[:-3]
            
            articles = json.loads(result)
            return articles
            
        except Exception as e:
            print(f"Error extracting articles metadata: {e}")
            return []
    
    def upload_to_lancedb(self, chunks: List[Dict], articles_metadata: List[Dict]):
        """
        Upload processed chunks and metadata to LanceDB
        
        Args:
            chunks: List of chunk dictionaries with text and vectors
            articles_metadata: List of article metadata dictionaries
            
        Returns:
            Tuple of (chunks_table, metadata_table) from LanceDB
        """
        # Connect to LanceDB (creates a new database in the current directory)
        db = lancedb.connect("./lancedb_articles")
        
        # Create or open the chunks table
        try:
            chunks_table = db.open_table("article_chunks")
            # Append new chunks
            chunks_table.add(chunks)
            print(f"Added {len(chunks)} chunks to existing table")
        except:
            # Create new table if it doesn't exist
            chunks_table = db.create_table("article_chunks", data=chunks)
            print(f"Created new table with {len(chunks)} chunks")
        
        # Create or open the articles metadata table
        try:
            metadata_table = db.open_table("articles_metadata")
            # Add article IDs for tracking
            for i, article in enumerate(articles_metadata):
                article["article_id"] = f"article_{datetime.now().timestamp()}_{i}"
                article["source_pdf"] = self.pdf_path
                article["extraction_timestamp"] = datetime.now().isoformat()
            
            metadata_table.add(articles_metadata)
            print(f"Added {len(articles_metadata)} articles to metadata table")
        except:
            # Create new table if it doesn't exist
            for i, article in enumerate(articles_metadata):
                article["article_id"] = f"article_{datetime.now().timestamp()}_{i}"
                article["source_pdf"] = self.pdf_path
                article["extraction_timestamp"] = datetime.now().isoformat()
            
            metadata_table = db.create_table("articles_metadata", data=articles_metadata)
            print(f"Created new metadata table with {len(articles_metadata)} articles")
        
        return chunks_table, metadata_table
    
    def process(self):
        """
        Main processing pipeline that orchestrates all steps
        
        Returns:
            Tuple of (chunks_table, metadata_table) from LanceDB
        """
        print("Step 1: Extracting text from PDF...")
        text = self.extract_text_from_pdf()
        print(f"Extracted {len(text)} characters from PDF")
        
        print("\nStep 2: Extracting articles metadata using GPT...")
        articles_metadata = self.extract_articles_metadata(text)
        print(f"Found {len(articles_metadata)} articles")
        
        # Print article summaries
        for i, article in enumerate(articles_metadata):
            print(f"\nArticle {i+1}:")
            print(f"  Source: {article.get('fonte', 'N/A')}")
            print(f"  Date: {article.get('data', 'N/A')}")
            print(f"  Title: {article.get('titulo', 'N/A')}")
            print(f"  Themes: {', '.join(article.get('temas', []))}")
        
        print("\nStep 3: Creating chunks with metadata...")
        chunks = self.chunker.create_chunks_with_metadata(text, articles_metadata)
        print(f"Created {len(chunks)} chunks")
        
        print("\nStep 4: Generating embeddings...")
        chunks = self.vectorizer.add_embeddings_to_chunks(chunks)
        print(f"Generated embeddings for {len(chunks)} chunks")
        
        print("\nStep 5: Uploading to LanceDB...")
        chunks_table, metadata_table = self.upload_to_lancedb(chunks, articles_metadata)
        
        print("\n✅ Processing complete!")
        print(f"- Articles metadata stored in 'articles_metadata' table")
        print(f"- Document chunks stored in 'article_chunks' table")
        print(f"- Database location: ./lancedb_articles")
        
        return chunks_table, metadata_table
