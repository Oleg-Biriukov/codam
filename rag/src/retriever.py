from typing import Any
from glob import glob
from pydantic import BaseModel
from tqdm import tqdm
import bm25s

from src.datasets import (MinimalSource,
                          RagDataset, StudentSearchResults,
                          MinimalSearchResults)


class HybrydSearch(BaseModel):
    bm25: Any

    def get_bm25_rank(self, question: str, k: int) -> list[MinimalSource]:
        sources: list[MinimalSource] = list()

        results, scores = self.bm25.retrieve(
            bm25s.tokenize(question),
            k=k
        )
        if scores[0][0] == 0:
            raise ValueError("No revelant information was found")
        for chunk in results[0]:
            sources.append(MinimalSource(**chunk))
        return sources


class Retriever(HybrydSearch):
    @classmethod
    def create(cls, bm25_save_fld: str) -> "Retriever":
        bm25: Any

        try:
            bm25 = bm25s.BM25().load(bm25_save_fld, load_corpus=True)
        except Exception:
            raise FileExistsError("Do index first.")
        return cls(bm25=bm25)

    def score_question(self, question: str, k: int) -> list[MinimalSource]:
        sources: list[MinimalSource]
        len_chnks: int

        len_chnks = len(glob("data/**/*.pkl", recursive=True))
        if (not isinstance(question, str) or
            0 >= len(question) <= 1 or
            not isinstance(k, int) or
                k <= 1 or k > len_chnks):
            raise ValueError("Invalid query or k.")
        sources = self.get_bm25_rank(question=question, k=k, )
        return sources

    def score_datasets(self, dataset: RagDataset,
                       k: int) -> StudentSearchResults:
        q_res: MinimalSearchResults
        l_res: StudentSearchResults

        l_res = StudentSearchResults(k=k)
        for q in tqdm(dataset.rag_questions, unit="qst",
                      desc="ranking questions"):
            q_res = MinimalSearchResults(
                question_id=q.question_id,
                question=q.question,
                retrieved_sources=self.score_question(q.question, k)
            )
            l_res.search_results.append(q_res)
        return l_res
