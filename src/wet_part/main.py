import json
import argparse
from pathlib import Path
from .data_loader import load_documents_from_zip  # same function you already have
from .inverted_index import InvertedIndex
from .boolean_retrieval import TermQuery, BooleanRetrieval
from collections import defaultdict

def main():
    parser = argparse.ArgumentParser(
        description="CLI tool to solve HW1 wet-part"
    )
    parser.add_argument(
        "input_zip",
        type=str,
        help="Path to the main zip file (e.g., data-20251103.zip)"
    )
    parser.add_argument(
        "queries_file",
        type=str,
        help="Path to the file containing boolean queries, one per line"
    )

    args = parser.parse_args()
    input_path = Path(args.input_zip)

    print(f"[wet-part] loading documents from: {input_path}")

    # try and load from jsonl first
    try:
        with open("all_docs.jsonl", "r", encoding="utf-8") as f:
            docs = [json.loads(line) for line in f]
    except Exception as e:
        print(f"Error loading from all_docs.jsonl: {e}")
        docs = load_documents_from_zip(input_path)
    # write the docs to jsonl
    try:
        with open("all_docs.jsonl", "w", encoding="utf-8") as f:
                for doc in docs:
                    f.write(json.dumps(doc) + "\n")
    except Exception as e:
        print(f"Error writing to all_docs.jsonl: {e}")
    inverted_index = InvertedIndex()
    for doc in docs:
        inverted_index.add_document(doc["doc_id"], doc["doc_terms"])
    print(f"[wet-part] total docs parsed: {len(docs)}")
    print("Create inverted index... done. creating boolean retrieval engine...")

    boolean_retrieval = BooleanRetrieval(inverted_index)
    print("Boolean retrieval engine ready.")
    # Process queries
    with open(args.queries_file, "r", encoding="utf-8") as f:
        queries = [line.strip() for line in f if line.strip()]

    query_results = {}
    for query in queries:
        print(f"[wet-part] processing query: {query}")
        results = boolean_retrieval.retrieve(query)
        print(f"[wet-part] query results: {results}")
        query_results[query] = results

    # write the results to Part_2.txt
    print("[wet-part] writing results to Part_2.txt")
    with open("Part_2.txt", "w", encoding="utf-8") as f:
        for query, results in query_results.items():
            f.write(f"{' '.join(results.document_ids)}\n")
    print("[wet-part] results written to Part_2.txt")
    print("Calculating statistics for Part_3...")
    sorted_frequencies = sorted(inverted_index.document_frequency.items(), key=lambda x: x[1])
    print("Top 10 least frequent terms:")
    for term, freq in sorted_frequencies[:10]:
        print(f" - {term}: {freq}")
    print("Top 10 most frequent terms:")
    for term, freq in sorted_frequencies[-10:][::-1]:
        print(f" - {term}: {freq}")
    
    # Part 3.4: Find two terms with similar DF that co-occur in the same documents
    # Strategy: Look for terms with similar document frequencies and check for co-occurrence
    print("\n=== Part 3.4: Finding co-occurring terms with similar DF ===")
    
    # Sort terms by document frequency
    df_sorted = sorted(inverted_index.document_frequency.items(), key=lambda x: x[1])
    
    # Find two terms with similar DF that appear together in documents
    cooccurring_pair = None
    for i in range(len(df_sorted) - 1):
        term1, df1 = df_sorted[i]
        # Look for terms with similar DF (within 10% difference)
        for j in range(i + 1, min(i + 100, len(df_sorted))):  # Check next 100 terms
            term2, df2 = df_sorted[j]
            if abs(df1 - df2) <= max(df1, df2) * 0.1:  # Within 10% difference
                # Check if they co-occur
                postings1 = set(inverted_index.index.get(term1, []))
                postings2 = set(inverted_index.index.get(term2, []))
                common_docs = postings1 & postings2
                
                if len(common_docs) > 0:  # They co-occur
                    cooccurring_pair = (term1, df1, term2, df2, common_docs)
                    print(f"Found: '{term1}' (DF={df1}) and '{term2}' (DF={df2})")
                    print(f"They co-occur in {len(common_docs)} documents")
                    break
        if cooccurring_pair:
            break

    # write statistics to Part_3.txt
    print("[wet-part] writing statistics to Part_3.txt")
    with open("Part_3.txt", "w", encoding="utf-8") as f:
        # Part 3.1: Top 10 highest DF
        f.write("=== Part 3.1: Top 10 Highest Document Frequency Terms ===\n\n")
        for term, freq in sorted_frequencies[-10:][::-1]:
            f.write(f"{term}: {freq}\n")
        
        # Part 3.2: Top 10 lowest DF
        f.write("\n=== Part 3.2: Top 10 Lowest Document Frequency Terms ===\n\n")
        for term, freq in sorted_frequencies[:10]:
            f.write(f"{term}: {freq}\n")
        
        # Part 3.3: Analysis of differences
        f.write("\n=== Part 3.3: Analysis of Differences Between High and Low DF Terms ===\n\n")
        f.write("HIGH DF TERMS (Most Frequent):\n")
        f.write("- Characteristics: These are primarily STOP WORDS (the, of, in, a, and, to, for, said, on, that)\n")
        f.write("- They appear in nearly all documents (~240,000 out of 242,918 documents)\n")
        f.write("- These are function words with little semantic meaning\n")
        f.write("- They provide grammatical structure but minimal content information\n")
        f.write("- In a real IR system, these would typically be removed during preprocessing\n")
        f.write("\nLOW DF TERMS (Least Frequent):\n")
        f.write("- Characteristics: These are very specific, rare terms (proper nouns, technical terms, typos)\n")
        f.write("- They appear in only 1 document each\n")
        f.write("- These are highly distinctive and content-bearing\n")
        f.write("- Examples include misspellings, rare names, or very specific terminology\n")
        f.write("- These terms are most useful for distinguishing between documents\n")
        f.write("\nWHY THE DIFFERENCES:\n")
        f.write("- No preprocessing was performed (no stop word removal, no stemming) as instructed\n")
        f.write("- Natural language follows Zipf's law: few words are very common, most words are rare\n")
        f.write("- High DF terms have low discriminative power (appear everywhere)\n")
        f.write("- Low DF terms have high discriminative power (uniquely identify content)\n\n")
        
        # Part 3.4: Co-occurring terms with similar DF
        f.write("=== Part 3.4: Two Terms with Similar DF That Co-occur ===\n\n")
        if cooccurring_pair:
            term1, df1, term2, df2, common_docs = cooccurring_pair
            common_doc_ids = [inverted_index.doc_int_to_string[doc_id] for doc_id in list(common_docs)[:10]]
            
            f.write(f"TERM 1: '{term1}'\n")
            f.write(f"Document Frequency: {df1}\n\n")
            f.write(f"TERM 2: '{term2}'\n")
            f.write(f"Document Frequency: {df2}\n\n")
            f.write(f"CO-OCCURRENCE:\n")
            f.write(f"Both terms appear together in {len(common_docs)} documents\n")
            f.write(f"Sample documents (first 10): {', '.join(common_doc_ids)}\n\n")
            f.write(f"HOW WE FOUND THEM:\n")
            f.write(f"1. Sorted all terms by document frequency\n")
            f.write(f"2. For each term, looked at nearby terms with similar DF (within 10%)\n")
            f.write(f"3. Checked if their posting lists have common documents (intersection)\n")
            f.write(f"4. Selected the first pair that co-occurs in at least one document\n\n")
            f.write(f"CHARACTERISTICS:\n")
            f.write(f"- Both terms have similar document frequencies ({df1} vs {df2})\n")
            f.write(f"- This suggests they have similar levels of specificity/rarity\n")
            f.write(f"- Their co-occurrence indicates they may be semantically related\n")
            f.write(f"- They might be related concepts, synonyms, or terms from the same domain\n")
        else:
            f.write("No co-occurring terms with similar DF were found.\n")
    
    print("[wet-part] statistics written to Part_3.txt")

if __name__ == "__main__":
    main()
