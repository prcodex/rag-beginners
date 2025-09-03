"""
Basic Usage Example - RAG Chunking for Beginners
This example shows how to process a PDF with multiple articles and create searchable chunks
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.pdf_processor import PDFArticleProcessor
import lancedb

def main():
    """
    Simple example showing the complete workflow:
    1. Process a PDF with multiple articles
    2. Create chunks with metadata
    3. Store in vector database
    4. Perform semantic search
    """
    
    # Step 1: Setup
    print("🚀 RAG Chunking Example - Processing News Articles")
    print("=" * 50)
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  Please set your OpenAI API key:")
        print("   export OPENAI_API_KEY='your-key-here'")
        return
    
    # Input PDF file
    pdf_file = "news_compilation.pdf"
    
    if not os.path.exists(pdf_file):
        print(f"📄 Please add a PDF file named '{pdf_file}' to this directory")
        print("   The PDF should contain multiple news articles")
        return
    
    # Step 2: Process the PDF
    print(f"\n📚 Processing PDF: {pdf_file}")
    processor = PDFArticleProcessor(pdf_file)
    
    try:
        chunks_table, metadata_table = processor.process()
        print("\n✅ Processing complete!")
        
    except Exception as e:
        print(f"❌ Error processing PDF: {e}")
        return
    
    # Step 3: Show what was created
    print("\n📊 Results Summary:")
    print("-" * 30)
    
    # Connect to database to show statistics
    db = lancedb.connect("./lancedb_articles")
    
    # Show chunks
    chunks = db.open_table("article_chunks")
    chunk_count = len(chunks.search().limit(10000).to_list())
    print(f"📦 Total chunks created: {chunk_count}")
    
    # Show articles
    articles = db.open_table("articles_metadata")
    article_list = articles.search().limit(100).to_list()
    print(f"📰 Total articles found: {len(article_list)}")
    
    # Display article summaries
    print("\n📋 Articles Found:")
    for i, article in enumerate(article_list[:5], 1):  # Show first 5
        print(f"\n{i}. {article.get('titulo', 'Untitled')}")
        print(f"   Source: {article.get('fonte', 'Unknown')}")
        print(f"   Date: {article.get('data', 'N/A')}")
        print(f"   Themes: {', '.join(article.get('temas', [])[:3])}")
    
    if len(article_list) > 5:
        print(f"\n... and {len(article_list) - 5} more articles")
    
    # Step 4: Demonstrate Semantic Search
    print("\n🔍 Testing Semantic Search:")
    print("-" * 30)
    
    # Example searches
    search_queries = [
        "inflation and economic growth",
        "technology and artificial intelligence",
        "stock market trends"
    ]
    
    for query in search_queries[:1]:  # Demo with first query
        print(f"\n🔎 Searching for: '{query}'")
        
        # Perform semantic search
        results = chunks.search(query).limit(3).to_list()
        
        if results:
            print(f"Found {len(results)} relevant chunks:\n")
            
            for j, result in enumerate(results, 1):
                # Show chunk info
                article_title = result.get('article_title', 'Unknown Article')
                chunk_preview = result.get('chunk_text', '')[:150] + "..."
                
                print(f"  {j}. From article: {article_title}")
                print(f"     Preview: {chunk_preview}")
                print(f"     Relevance score: {result.get('_distance', 0):.3f}")
                print()
        else:
            print("No results found")
    
    # Step 5: Show how to use the data
    print("\n💡 Next Steps:")
    print("-" * 30)
    print("1. The chunks are now ready for RAG applications")
    print("2. You can build a Q&A system using these chunks")
    print("3. Try different search queries to explore your data")
    print("4. Check the 'lancedb_articles' folder for your database")
    print("\n📚 Learn more in the documentation!")

def example_rag_query(chunks_table, question: str):
    """
    Example of how to use chunks for RAG (Retrieval-Augmented Generation)
    
    Args:
        chunks_table: LanceDB table with chunks
        question: User's question
    """
    print(f"\n🤖 RAG Example: '{question}'")
    print("-" * 40)
    
    # Step 1: Find relevant chunks
    relevant_chunks = chunks_table.search(question).limit(5).to_list()
    
    # Step 2: Combine chunk texts as context
    context = "\n\n".join([
        f"[From: {chunk.get('article_title', 'Unknown')}]\n{chunk.get('chunk_text', '')}"
        for chunk in relevant_chunks
    ])
    
    # Step 3: Create prompt for LLM
    prompt = f"""Based on the following context, answer the question.

Context:
{context}

Question: {question}

Answer:"""
    
    print("📄 Context retrieved from chunks:")
    print(f"   Found {len(relevant_chunks)} relevant chunks")
    print(f"   Total context length: {len(context)} characters")
    
    print("\n📝 This context would be sent to an LLM to generate an answer")
    print("   (LLM call not included in this basic example)")
    
    return prompt

if __name__ == "__main__":
    main()
