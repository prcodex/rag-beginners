# Processador de Chunking para Artigos em PDF 📚

> Sistema inteligente de processamento de PDF que extrai, fragmenta e vetoriza artigos de notícias para busca semântica

## 🎯 O Que o Código Faz (Resumo Simples)

Imagine que você tem um PDF com várias notícias coladas. O código vai:

- 📄 Ler esse PDF
- 🔍 Identificar cada notícia individual
- ✂️ Quebrar tudo em pedaços menores
- 🔢 Transformar cada pedaço em números (vetores)
- 💾 Guardar tudo num banco de dados especial

## 📝 Passo a Passo Detalhado

### Passo 1: Leitura do PDF 📄
- **Você tem**: Um arquivo "input.pdf" com várias notícias
- **O código faz**: Abre e lê todo o texto do PDF
- **Resultado**: Um textão com todas as notícias juntas

### Passo 2: Identificação das Notícias 🔍
- **O código faz**: Envia o textão para o ChatGPT (GPT-4)
- **GPT identifica**: 
  - Onde cada notícia começa e termina
  - Fonte (Bloomberg, Estadão, etc)
  - Data de publicação
  - Título
  - Resumo em 2-3 frases
  - Até 10 temas principais (economia, política, etc)
- **Resultado**: Uma lista organizada com informações de cada notícia

### Passo 3: Quebra em Pedaços (Chunks) ✂️
- **Por quê?**: Textos muito grandes são difíceis de processar
- **O código faz**: Corta o texto em pedaços de até 2048 caracteres
- **Regras especiais**:
  - Pedaços muito pequenos (<400 chars) são juntados
  - Pedaços vizinhos compartilham 300 caracteres (para manter contexto)
  - Se passar de 1600 caracteres, força um corte
- **Resultado**: Vários pedacinhos de texto organizados

### Passo 4: Transformação em Números (Vetores) 🔢
- **Por quê?**: Computadores entendem melhor números que texto
- **O código faz**: 
  - Pega cada pedaço de texto
  - Envia para OpenAI
  - OpenAI retorna 1536 números para cada pedaço
  - Esses números representam o "significado" do texto
- **Resultado**: Cada pedaço agora tem uma "impressão digital" numérica

### Passo 5: Armazenamento no Banco 💾
- **Onde?**: LanceDB (pasta "./lancedb_articles" no seu computador)
- **O que guarda?**:
  
  **Tabela 1 - "article_chunks"**:
  - Cada pedaço de texto
  - Seus 1536 números (vetor)
  - Metadata (qual notícia pertence, fonte, data, etc)
  
  **Tabela 2 - "articles_metadata"**:  
  - Informações completas de cada notícia
  - Resumo vetorizado também

### Passo 6: Busca Inteligente 🎯

Agora você pode:

**1. BUSCA SEMÂNTICA**:
- **Você pergunta**: "quero notícias sobre inflação"
- **O código**:
  - Transforma sua pergunta em 1536 números
  - Compara com os números de cada pedaço
  - Retorna os pedaços mais similares
   
- **Mágica**: Encontra sobre "alta de preços" mesmo sem a palavra "inflação"!

**2. BUSCA POR FILTROS**:
- **Você pede**: "notícias da Bloomberg de março"
- **O código**: Filtra direto pela fonte e data

## 🎮 Exemplo Prático

**Entrada**: PDF com 3 notícias coladas
```
[Notícia 1 - Bloomberg - Economia]
[Notícia 2 - Estadão - Política]  
[Notícia 3 - Folha - Tecnologia]
```

**Saída**:
- 15 pedaços de texto (5 por notícia, exemplo)
- Cada pedaço com vetor de 1536 números
- Metadata identificando de qual notícia veio
- Tudo pronto para busca inteligente!

## 💡 Por Que Isso é Útil?

- **Busca Inteligente**: Encontra conteúdo por significado, não só palavras exatas
- **Organização**: Separa automaticamente notícias misturadas
- **Análise**: Identifica temas e padrões
- **ChatBots**: Base para assistentes que respondem sobre as notícias
- **Resumos**: Gera resumos automáticos de cada artigo

## 🚀 Como Usar

### Instalação

1. Clone o repositório:
```bash
git clone https://github.com/prcodex/pdf-article-chunking-processor.git
cd pdf-article-chunking-processor
```

2. Instale as dependências:
```bash
pip install -r requirements.txt
```

3. Configure sua chave da OpenAI:
```bash
export OPENAI_API_KEY="sua-chave-aqui"
```

### Uso Básico

```python
from pdf_processor import PDFArticleProcessor

# Processar um arquivo PDF
processor = PDFArticleProcessor("input.pdf")
chunks_table, metadata_table = processor.process()

# Consultar o banco de dados
db = lancedb.connect("./lancedb_articles")
chunks_table = db.open_table("article_chunks")

# Exemplo de busca semântica
query = "notícias sobre inflação"
results = chunks_table.search(query).limit(5).to_list()

# Mostrar resultados
for result in results:
    print(f"Fonte: {result['article_source']}")
    print(f"Título: {result['article_title']}")
    print(f"Trecho: {result['chunk_text'][:200]}...")
    print("---")
```

## 🔧 Configuração de Chunking

A configuração segue o padrão SPYDER pipeline:

```python
configuracao_chunking = {
    'estrategia': 'by_title',           # Chunks baseados em títulos
    'max_caracteres': 2048,              # Tamanho máximo do chunk
    'novo_apos_n_chars': 1600,           # Força novo chunk após 1600 chars
    'combinar_sob_n_chars': 400,         # Combina chunks menores que 400
    'sobreposicao': 300,                 # 300 caracteres de overlap
    'sobreposicao_total': True,          # Aplica overlap em todos
    'secoes_multipagina': True           # Permite chunks entre páginas
}
```

## 📊 Estatísticas Esperadas

Para um PDF típico com notícias:
- **Chunks por artigo**: 5-10 pedaços
- **Tamanho médio do chunk**: 1000-1500 caracteres
- **Overlap entre chunks**: 15-20% do conteúdo
- **Tempo de processamento**: 2-5 segundos por artigo

## 🛠️ Tecnologias Utilizadas

- **Python 3.8+**: Linguagem principal
- **PyMuPDF**: Extração de texto do PDF
- **OpenAI GPT-4**: Identificação de artigos
- **OpenAI Embeddings**: Vetorização de texto
- **LanceDB**: Banco de dados vetorial
- **LangChain**: Splitter de texto

## 📁 Estrutura do Projeto

```
pdf-article-chunking-processor/
├── README.md              # Documentação em inglês
├── README_PT.md           # Documentação em português
├── requirements.txt       # Dependências
├── src/
│   ├── pdf_processor.py  # Classe principal
│   ├── chunker.py        # Lógica de chunking
│   └── vectorizer.py     # Geração de embeddings
└── examples/
    └── exemplo_basico.py # Exemplo de uso
```

---

É como ter um assistente que lê, organiza, e deixa tudo pronto para você pesquisar de forma inteligente! 🚀
