"""
PDF Article Chunking Processor
A system for extracting, chunking, and vectorizing news articles from PDFs
"""

from .pdf_processor import PDFArticleProcessor
from .chunker import ArticleChunker
from .vectorizer import TextVectorizer

__version__ = "1.0.0"
__all__ = ["PDFArticleProcessor", "ArticleChunker", "TextVectorizer"]
