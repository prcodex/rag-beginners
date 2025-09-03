# RAG Chunking with Metadata for Beginners 📚
> Learn how to split documents into smart chunks for Retrieval-Augmented Generation (RAG) systems

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4-green)](https://openai.com/)
[![LanceDB](https://img.shields.io/badge/LanceDB-Vector_Database-orange)](https://lancedb.github.io/lancedb/)

## 🎯 What is RAG Chunking?

**RAG (Retrieval-Augmented Generation)** is a technique that helps AI models answer questions by first finding relevant information from a database. To make this work, we need to break large documents into smaller, manageable pieces called **chunks**.

This repository teaches you how to:
- 📄 Extract text from PDFs with multiple articles
- 🔍 Identify individual articles using AI
- ✂️ Split text into optimal chunks for searching
- 🔢 Convert text to vectors (numbers) for semantic search
- 💾 Store everything in a vector database with metadata

## 🚀 Why Chunking Matters in RAG

When you have a large PDF with multiple articles:
- **Without chunking**: AI tries to process everything at once (slow and expensive)
- **With smart chunking**: AI only processes relevant pieces (fast and accurate)

## 📚 What You'll Learn

### 1. **Document Processing Pipeline**
```
PDF → Text Extraction → Article Identification → Chunking → Vectorization → Storage
```

### 2. **Chunking Strategy**
- **Chunk Size**: 2048 characters (optimal for most LLMs)
- **Overlap**: 300 characters (maintains context between chunks)
- **Small Chunk Handling**: Merge chunks under 400 characters
- **Large Chunk Splitting**: Force new chunks after 1600 characters

### 3. **Metadata Enrichment**
Each chunk gets tagged with:
- Source article information
- Publication date
- Themes and topics
- Original position in document

## 🎮 Simple Example

```python
from pdf_processor import PDFArticleProcessor

# Process a PDF with multiple news articles
processor = PDFArticleProcessor("news_compilation.pdf")
chunks_table, metadata_table = processor.process()

# Now you can search semantically!
query = "articles about inflation"
results = chunks_table.search(query).limit(5).to_list()

for result in results:
    print(f"Found in: {result['article_title']}")
    print(f"Relevance: {result['_distance']}")
```

## 📝 How It Works (Step by Step)

### Step 1: Extract Text from PDF
```python
# Opens PDF and extracts all text
text = extract_text_from_pdf("document.pdf")
```

### Step 2: Identify Individual Articles
```python
# AI identifies where each article starts and ends
articles = extract_articles_metadata(text)
# Returns: title, source, date, summary, themes for each article
```

### Step 3: Create Smart Chunks
```python
# Splits text into optimal chunks with overlap
chunks = create_chunks_with_metadata(text, articles)
# Each chunk knows which article it belongs to
```

### Step 4: Generate Embeddings
```python
# Convert text to vectors (numbers) for similarity search
embeddings = generate_embeddings(chunk_texts)
# Each chunk gets 1536 numbers representing its meaning
```

### Step 5: Store in Vector Database
```python
# Save to LanceDB for fast retrieval
upload_to_lancedb(chunks, embeddings, metadata)
```

## 🔍 Types of Search You Can Do

### Semantic Search
Find content by meaning, not exact keywords:
```python
# Finds related content even without exact word matches
search("inflation") 
# Also finds: "rising prices", "cost increases", "economic pressure"
```

### Filtered Search
Combine semantic search with metadata filters:
```python
# Only search in Bloomberg articles from March
search("inflation", filters={"source": "Bloomberg", "month": "March"})
```

## 💡 Key Concepts for Beginners

### What are Vectors?
- Text → Numbers that represent meaning
- Similar meanings = Similar numbers
- Computers can compare numbers faster than text

### What is Metadata?
- Extra information about each chunk
- Like labels on a file folder
- Helps filter and organize search results

### Why Use Overlap?
- Chunks share 300 characters with neighbors
- Prevents losing context at boundaries
- Like overlapping photos in a panorama

## 🛠️ Installation

1. Clone this repository:
```bash
git clone https://github.com/yourusername/rag-chunking-for-beginners.git
cd rag-chunking-for-beginners
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set OpenAI API key:
```bash
export OPENAI_API_KEY="your-api-key"
```

4. Run example:
```bash
python examples/basic_usage.py
```

## 📊 What to Expect

For a typical PDF with news articles:
- **Input**: 1 PDF with 5-10 articles
- **Output**: 50-100 searchable chunks
- **Processing Time**: 30-60 seconds
- **Storage**: ~5MB in vector database
- **Search Speed**: <100ms per query

## 📁 Repository Structure

```
rag-chunking-for-beginners/
├── README.md              # This file
├── README_PT.md           # Portuguese explanation
├── requirements.txt       # Python dependencies
├── src/                   # Source code
│   ├── pdf_processor.py  # Main processing pipeline
│   ├── chunker.py        # Chunking logic
│   └── vectorizer.py     # Embedding generation
├── examples/              # Example code
│   ├── basic_usage.py    # Simple example
│   ├── semantic_search.py # Search examples
│   └── sample_pdf/       # Sample PDFs to test
└── docs/                  # Additional documentation
    ├── chunking_strategies.md
    └── metadata_best_practices.md
```

## 🎓 Learning Resources

- [What is RAG?](docs/what_is_rag.md) - Introduction to Retrieval-Augmented Generation
- [Chunking Strategies](docs/chunking_strategies.md) - Different ways to split documents
- [Vector Databases 101](docs/vector_databases.md) - Understanding vector storage
- [Metadata Best Practices](docs/metadata_best_practices.md) - How to enrich your chunks

## 🚦 Common Use Cases

- **News Aggregation**: Process multiple news sources
- **Research Papers**: Extract and search academic content
- **Legal Documents**: Find specific clauses or terms
- **Documentation**: Create searchable knowledge bases
- **Customer Support**: Build Q&A systems from FAQs

## 🤝 Contributing

This is a learning repository! Contributions that help beginners are especially welcome:
- Simplify explanations
- Add more examples
- Translate to other languages
- Fix bugs or improve code clarity

## 📄 License

MIT License - Use freely for learning and projects!

## ❓ FAQ

**Q: What's the optimal chunk size?**
A: 2048 characters works well for most cases, balancing context and processing cost.

**Q: Why not just use the whole document?**
A: Large documents exceed LLM token limits and are expensive to process.

**Q: How is this different from simple text search?**
A: Semantic search understands meaning, not just keywords.

**Q: Can I use this for languages other than English?**
A: Yes! Just adjust the prompts and language settings.

---

⭐ **Star this repo if it helped you understand RAG chunking!**

📚 **Part of the "AI Concepts for Beginners" series**