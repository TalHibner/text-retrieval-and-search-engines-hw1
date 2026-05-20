from bisect import bisect_left, insort
from typing import List, Dict
from unittest import result
            
class InvertedIndex:
    def __init__(self):
        """
        Initialize an empty inverted index.
        """
        self.index = {}
        self.doc_string_to_int = {}
        self.doc_int_to_string = []
        self.document_frequency = {}

    def add_document(self, doc_id, terms):
        """
        Add terms from a document. Keeps posting lists sorted and unique.
        """
        if doc_id not in self.doc_string_to_int:
            doc_int_id = len(self.doc_int_to_string)
            self.doc_string_to_int[doc_id] = doc_int_id
            self.doc_int_to_string.append(doc_id)

        int_doc_id = self.doc_string_to_int[doc_id]

        for term in terms:
            if term not in self.index:
                # first occurrence: create list with doc_id
                self.index[term] = [int_doc_id]
                self.document_frequency[term] = 1
                continue

            postings = self.index[term]
            if not postings:
                postings.append(int_doc_id)
                self.document_frequency[term] += 1
            elif postings[-1] == int_doc_id:
                # already added for this doc (dedup)
                continue
            elif postings[-1] < int_doc_id:
                # doc_ids are increasing -> fast append
                postings.append(int_doc_id)
                self.document_frequency[term] += 1
            else:
                # out-of-order doc_id: insert in sorted position if not present
                i = bisect_left(postings, int_doc_id)
                if i == len(postings) or postings[i] != int_doc_id:
                    insort(postings, int_doc_id)
                    self.document_frequency[term] += 1
                    
    def all_internal_doc_ids(self) -> List[int]:
        """
        Get a list of all internal document IDs in the index.

        :return: A list of all internal document IDs.
        """
        return list(range(len(self.doc_int_to_string)))

    def get_term_postings(self, term: str):
        """
        Retrieve the posting list for a given term.

        :param term: The term to retrieve postings for.
        :return: A list of document IDs where the term appears.
        """
        postings = self.index.get(term, [])
        return postings
        