import os
import pandas as pd
from whoosh.index import create_in, open_dir
from whoosh.fields import Schema, TEXT
from whoosh.qparser import QueryParser, OrGroup
from whoosh.analysis import StemmingAnalyzer
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder
from keybert import KeyBERT


class SearchEngine:
    def __init__(self, excel_path, index_dir):
        self.excel_path = excel_path
        self.index_dir = index_dir

        # Load Excel
        self.df = pd.read_excel(self.excel_path)
        if 'Path' not in self.df.columns or 'Link' not in self.df.columns:
            raise ValueError("The Excel file must have both 'Path' and 'Link' columns.")

        # Create schema and index if it doesn't exist
        schema = Schema(summary=TEXT(stored=True, analyzer=StemmingAnalyzer()), link=TEXT(stored=True))
        if not os.path.exists(self.index_dir) or not os.listdir(self.index_dir):
            os.makedirs(self.index_dir, exist_ok=True)
            ix = create_in(self.index_dir, schema)
            writer = ix.writer()
            for _, row in self.df.iterrows():
                summary = str(row['Path']) if pd.notna(row['Path']) else ""
                link = str(row['Link']) if pd.notna(row['Link']) else ""
                if summary.strip():
                    writer.add_document(summary=summary, link=link)
            writer.commit()

        # Load models
        self.reranker = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
        self.kw_model = KeyBERT()

    def extract_keywords(self, query, top_k=3):
        keywords = self.kw_model.extract_keywords(
            query, keyphrase_ngram_range=(1, 3), stop_words='english', top_n=top_k
        )
        return [kw[0] for kw in keywords]

    def search(self, query, top_k=5):
        try:
            ix = open_dir(self.index_dir)
            with ix.searcher() as searcher:
                # Extract keywords
                keyword_list = self.extract_keywords(query)
                if not keyword_list:
                    print("No keywords extracted.")
                    return []

                # Use keywords for Whoosh query
                keyword_query = " OR ".join(keyword_list)
                parser = QueryParser("summary", schema=ix.schema, group=OrGroup)
                query_parsed = parser.parse(keyword_query)
                whoosh_results = searcher.search(query_parsed, limit=None)

                if not whoosh_results:
                    print("No results found in Whoosh search.")
                    return []

                whoosh_docs = [(r['summary'], r['link'], r.score) for r in whoosh_results]

                # BM25 re-scoring
                tokenized_docs = [doc[0].lower().split() for doc in whoosh_docs]
                tokenized_query = query.lower().split()
                bm25 = BM25Okapi(tokenized_docs)
                bm25_scores = bm25.get_scores(tokenized_query)
                top_indices = sorted(range(len(bm25_scores)), key=lambda i: bm25_scores[i], reverse=True)

                candidate_docs = [whoosh_docs[i] for i in top_indices]
                query_doc_pairs = [[query, doc[0]] for doc in candidate_docs]
                rerank_scores = self.reranker.predict(query_doc_pairs)

                reranked_results = sorted(zip(candidate_docs, rerank_scores), key=lambda x: x[1], reverse=True)

                results = []
                for (summary, link, _), score in reranked_results[:top_k]:
                    matched_rows = self.df[self.df['Path'] == summary]
                    for _, row in matched_rows.iterrows():
                        results.append({
                            'score': round(score, 4),
                            'path': row['Path'],
                            'link': row['Link']
                        })

                return results

        except Exception as e:
            print(f"Search error: {e}")
            return []


# Example usage
# if __name__ == "__main__":
#     engine = SearchEngine("Confluence/links.xlsx", "index_dir")
#     results = engine.search("Could you help me with Anish Yadab Planned Leave?")
#     for res in results:
#         print(res)
