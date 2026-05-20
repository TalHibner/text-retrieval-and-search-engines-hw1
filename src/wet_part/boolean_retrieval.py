from .inverted_index import InvertedIndex
from typing import List

def _intersect(a: list[int], b: list[int]) -> list[int]:
    """AND: intersection of two sorted posting lists."""
    i = j = 0
    out = []
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            out.append(a[i])
            i += 1
            j += 1
        elif a[i] < b[j]:
            i += 1
        else:
            j += 1
    return out


def _union(a: list[int], b: list[int]) -> list[int]:
    """OR: merge two sorted posting lists without duplicates."""
    i = j = 0
    out = []
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            out.append(a[i])
            i += 1
            j += 1
        elif a[i] < b[j]:
            out.append(a[i])
            i += 1
        else:
            out.append(b[j])
            j += 1

    if i < len(a):
        out.extend(a[i:])
    if j < len(b):
        out.extend(b[j:])
    return out


def _difference(all_docs: list[int], neg: list[int]) -> list[int]:
    """NOT: return docs in `all_docs` that are not in `neg`."""
    i = j = 0
    out = []
    while i < len(all_docs) and j < len(neg):
        if all_docs[i] == neg[j]:
            i += 1
            j += 1
        elif all_docs[i] < neg[j]:
            out.append(all_docs[i])
            i += 1
        else:
            j += 1

    if i < len(all_docs):
        out.extend(all_docs[i:])
    return out

class TermQuery:
    def __init__(self, term: str, 
                 postings: List[int], 
                 inverted_index: "InvertedIndex" = None):
        self.term = term
        self.postings = postings
        self.inverted_index = inverted_index
        # ALWAYS compute document_ids from postings
        if inverted_index:
            self.document_ids = [inverted_index.doc_int_to_string[p] for p in postings]
        else:
            self.document_ids = []

    def __and__(self, other):
        return TermQuery(
            f"({self.term} AND {other.term})",
            _intersect(self.postings, other.postings),
            self.inverted_index
        )

    def __or__(self, other):
        return TermQuery(
            f"({self.term} OR {other.term})",
            _union(self.postings, other.postings),
            self.inverted_index
        )

    def __invert__(self):
        return TermQuery(
            f"(NOT {self.term})",
            _difference(self.inverted_index.all_internal_doc_ids(), self.postings),
            self.inverted_index
        )
    
    def __repr__(self):
        return f"TermQuery(term={self.term}, postings={self.postings})"
    
    def __str__(self):
        return f"(term={self.term}, postings={self.postings})"
    
class BooleanRetrieval:
    def __init__(self, index: InvertedIndex):
        """
        Initialize the BooleanRetrieval with a given inverted index.

        :param index: An instance of InvertedIndex containing the indexed documents.
        """
        self.index = index

    def retrieve(self, query):
        """
        Retrieve documents that match the boolean query.

        :param query: A string representing the boolean query (e.g., "term1 AND term2").
        :return: A set of document IDs that match the query.
        """
        # Tokenize and parse the query
        print(f"Retrieving for query: {query}")
        tokens = query.split()
        if len(tokens) == 1:
            # single term query
            print(f"Single term query: {tokens[0]}")
            self.index.get_term_postings(tokens[0])
            term_query = TermQuery(
                tokens[0],
                self.index.get_term_postings(tokens[0]),
                self.index
            )
            return term_query
        
        # otherwise push all tokens to stack and evaluate
        stack = []
        for token in tokens:
            if token.upper() not in ("AND", "OR", "NOT"):
                # token is a term
                stack.append(TermQuery(
                    token.upper(),
                    self.index.get_term_postings(token),
                    self.index
                ))
            else:
                right = stack.pop()
                left = stack.pop()
                if token.upper() == "AND":
                    and_result = left & right
                    stack.append(and_result)
                elif token.upper() == "OR":
                    or_result = left | right
                    stack.append(or_result)
                elif token.upper() == "NOT":
                    inverted_right = ~right
                    and_result = left & inverted_right
                    stack.append(and_result)
        return stack.pop()