# Text Retrieval and Search Engines - Homework 1

## Assignment Overview
This homework assignment covers fundamental concepts in **Information Retrieval (IR)** and **Search Engine Technology**, including document indexing, inverted index construction, boolean retrieval, and statistical analysis of document collections.

---

## Dataset

### AP (Associated Press) News Corpus
- **Time Period**: February 1988 - June 1990
- **Documents**: 242,918 news articles
- **Format**: Individual text files organized by date (e.g., `AP880212`, `AP880213`, etc.)
- **Content**: English language newswire articles covering diverse topics (politics, business, sports, science, etc.)

### Data Statistics
- **Total Documents**: 242,918
- **Document IDs**: Format `APYYMMDD-NNNN` (date + sequence number)
- **Vocabulary Size**: ~500,000+ unique terms (after tokenization)
- **Corpus Size**: Multiple gigabytes of raw text

---

## Key Concepts & Topics

### Part 1: Data Loading & Preprocessing
**Objective**: Parse and prepare the AP corpus for indexing

**Tasks**:
- Load documents from files organized by date
- Extract document IDs, titles, and full text
- Tokenize documents into terms
- Handle special characters and normalization (if applicable)

**Challenges**:
- Processing hundreds of thousands of documents efficiently
- Memory management for large corpora
- Consistent tokenization across all documents
- Handling various text formats and encodings

### Part 2: Inverted Index Construction
**Objective**: Build an inverted index—a key data structure for information retrieval

**Core Concept**:
An **inverted index** maps each unique term to the list of documents containing that term.

```
Example:
Term: "retrieval"
  → Documents: [AP880215-0023, AP880301-0045, AP890102-0050, ...]
  
Term: "database"
  → Documents: [AP880220-0101, AP880418-0133, AP890206-0115, ...]
```

**What We Store**:
- **Term Frequency (TF)**: How many times each term appears in each document
- **Document Frequency (DF)**: How many documents contain each term
- **Posting Lists**: Ordered lists of document IDs for each term
- **Term Statistics**: Min/max frequencies, average frequencies

**Implementation Details**:
- Efficient data structure (hash maps, sorted lists)
- Scalability to millions of terms and billions of postings
- Memory-efficient storage and retrieval

### Part 3: Document Frequency Analysis
**Objective**: Understand term distribution patterns in the corpus

**Key Findings**:

| Metric | Value | Interpretation |
|--------|-------|-----------------|
| **Highest DF Terms** | "the" (242,066), "of" (238,931), "in" (236,963) | Common stop words appearing in nearly all documents |
| **Lowest DF Terms** | Single occurrence each | Rare terms, typos, proper nouns (high discrimination) |
| **Medium DF Terms** | 10-1,000 occurrences | Content-bearing terms with good discriminative power |

**Zipf's Law**:
Natural language exhibits a power-law distribution:
- Few terms are very common (stop words)
- Most terms are rare or medium-frequency
- Relationship: $\text{frequency} \propto \frac{1}{\text{rank}}$

**Implications for IR**:
- **High DF terms** (stop words): Low information value, typically removed via stopword lists
- **Low DF terms**: High discriminative power, useful for distinguishing documents
- **Optimal terms**: Medium DF terms provide best search relevance

### Part 4: Boolean Retrieval
**Objective**: Implement query processing using boolean logic

**Query Types**:
1. **Single Term**: `"retrieval"` → All documents containing "retrieval"
2. **AND Query**: `"text" AND "retrieval"` → Documents containing both terms
3. **OR Query**: `"text" OR "document"` → Documents containing either term
4. **NOT Query**: `"retrieval" AND NOT "system"` → Documents with "retrieval" but not "system"
5. **Complex Queries**: Combinations with parentheses: `(("information" OR "data") AND "retrieval") NOT "system"`

**Algorithm**:
- Parse query into tokens and operators
- Retrieve posting lists from inverted index
- Perform set operations (union for OR, intersection for AND, complement for NOT)
- Return result set of matching document IDs

**Optimization**:
- **Merge Algorithm**: Efficiently merge posting lists for AND queries
- **Early Termination**: Stop processing once result is known (for OR queries)
- **Lazy Evaluation**: Defer expensive operations

---

## Implementation Components

### File Structure
```
src/wet_part/
├── main.py                 # CLI entry point
├── data_loader.py          # Load documents from corpus
├── inverted_index.py       # Inverted index data structure
└── boolean_retrieval.py    # Query processing engine
```

### Key Classes & Functions

#### `DataLoader`
- `load_documents_from_files()`: Read documents from disk
- `tokenize(text)`: Convert text to terms
- Returns: List of `Document` objects

#### `InvertedIndex`
- `add_document(doc_id, terms)`: Add document to index
- `get_posting_list(term)`: Get all documents containing term
- `get_term_frequency(term)`: Get document frequency statistics
- Properties:
  - `vocabulary_size`: Number of unique terms
  - `num_documents`: Total documents indexed
  - `avg_doc_length`: Average document length

#### `BooleanRetrieval`
- `query(query_string)`: Execute boolean query
- `parse_query(query_string)`: Parse query into abstract syntax tree
- `evaluate(ast)`: Evaluate parsed query
- Returns: Sorted list of matching document IDs

### Example Usage
```python
from src.wet_part.data_loader import load_documents_from_files
from src.wet_part.inverted_index import InvertedIndex
from src.wet_part.boolean_retrieval import BooleanRetrieval

# Load documents
docs = load_documents_from_files('data/')

# Build inverted index
index = InvertedIndex()
for doc in docs:
    index.add_document(doc.doc_id, doc.terms)

# Create retrieval engine
retriever = BooleanRetrieval(index)

# Execute queries
results1 = retriever.query("text AND retrieval")
results2 = retriever.query('(information OR data) AND NOT "retrieval system"')

print(f"Query 1 results: {len(results1)} documents found")
print(f"Query 2 results: {len(results2)} documents found")
```

---

## Assignment Tasks

### Task 1: Data Preprocessing
- [ ] Load all documents from the AP corpus
- [ ] Tokenize and normalize terms
- [ ] Generate basic statistics (vocabulary size, document counts)
- [ ] Save preprocessed data (optional)

### Task 2: Inverted Index Construction
- [ ] Implement inverted index data structure
- [ ] Add all documents to index
- [ ] Compute and store term frequencies and document frequencies
- [ ] Verify index correctness

### Task 3: Document Frequency Analysis
- [ ] Identify top 10 highest DF terms (should be mostly stop words)
- [ ] Identify top 10 lowest DF terms (rare/unique terms)
- [ ] Analyze characteristics of high vs. low DF terms
- [ ] Find terms with similar DF that co-occur frequently
- [ ] Document findings and patterns

### Task 4: Boolean Retrieval Implementation
- [ ] Implement query parser (handle AND, OR, NOT, parentheses)
- [ ] Implement query evaluation against inverted index
- [ ] Test with sample queries from assignment
- [ ] Handle edge cases (empty results, single term queries, etc.)

### Task 5: Analysis & Results (Part 2 & Part 3)
- Submit results for:
  - **Part 2**: Document IDs matching specific boolean queries
  - **Part 3**: Statistical analysis and frequency analysis results

---

## Challenges & Considerations

### Technical Challenges

1. **Scale & Performance**
   - Processing 242,918 documents with 500K+ vocabulary
   - Memory efficiency: Store only necessary information
   - Index compression: Use efficient data structures
   - Query processing speed: Merge algorithms for quick results

2. **Tokenization & Normalization**
   - Handle special characters, punctuation, numbers
   - Case sensitivity decisions (lowercase vs. preserve)
   - Stop word handling (keep or remove)
   - Stemming/lemmatization (if required)

3. **Data Structures**
   - Choose between arrays, hash tables, tries for storage
   - Balance between memory usage and lookup speed
   - Posting list compression techniques

4. **Query Processing**
   - Parse complex boolean expressions correctly
   - Handle operator precedence (AND > OR by convention)
   - Optimize query evaluation order
   - Handle syntax errors gracefully

### Conceptual Challenges

1. **Information Retrieval Concepts**
   - Understanding how inverted indices enable fast search
   - Trade-offs between recall and precision in boolean queries
   - Limitations of boolean retrieval (binary relevance only)
   - Why Zipf's law matters for IR design

2. **Term Frequency Analysis**
   - Low DF terms are more discriminative than high DF terms
   - Stop words vs. content words distinction
   - Rare terms: valuable for specificity but low coverage
   - The role of TF-IDF weighting in real search engines

3. **Boolean Logic**
   - AND operator: More restrictive (smaller result sets)
   - OR operator: More permissive (larger result sets)
   - NOT operator: Potential for empty results if misused
   - Complex query equivalences and optimizations

---

## Tools & Libraries

```python
# Standard library
import json
from pathlib import Path
from collections import defaultdict
import argparse

# Custom modules (provided)
from .data_loader import load_documents_from_zip
from .inverted_index import InvertedIndex
from .boolean_retrieval import TermQuery, BooleanRetrieval
```

---

## Expected Outputs

### Part 1: Data Summary
- Total documents loaded: 242,918
- Unique vocabulary size: ~500,000
- Average document length: ~350 terms
- Indexing time: (system dependent)

### Part 2: Boolean Query Results
Document IDs matching specific boolean queries (in assignment)

Example:
```
Query: "text AND retrieval"
Results: AP880222-0111, AP880222-0196, AP880223-0062, ... [n results]
```

### Part 3: Analysis & Statistics
- Top 10 highest DF terms with frequencies
- Top 10 lowest DF terms with frequencies
- Co-occurrence analysis
- Term distribution analysis
- Discussion of findings

---

## Submission Requirements
- All source code in `src/wet_part/` directory
- Complete implementation of all required classes
- Working CLI tool with argument parsing
- Output files: `Part_2.txt` (query results) and `Part_3.txt` (analysis)
- README documentation (this file)

---

## Running the Code

```bash
# Install dependencies (if any)
pip install -e .

# Run the assignment
python -m src.wet_part.main <path_to_data> <queries_file>

# Example:
python -m src.wet_part.main data/ queries.txt
```

---

## References & Further Reading

1. **Inverted Index**: https://en.wikipedia.org/wiki/Inverted_index
2. **Boolean Retrieval**: https://nlp.stanford.edu/IR-book/html/htmledition/boolean-retrieval-1.html
3. **Zipf's Law**: https://en.wikipedia.org/wiki/Zipf%27s_law
4. **AP Corpus**: https://www.nist.gov/information-technology-laboratory/data
5. **Information Retrieval**: Manning, C. D., Raghavan, P., & Schütze, H. (2008). *Introduction to Information Retrieval*.

---

## Notes
- This is an educational implementation for learning IR fundamentals
- Production search engines use more sophisticated algorithms (TF-IDF, BM25, vector spaces, etc.)
- This assignment covers the foundation upon which modern search engines are built
- No external IR libraries (Lucene, Elasticsearch, etc.) are used—everything is implemented from scratch
