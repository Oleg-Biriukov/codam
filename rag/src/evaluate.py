from pydantic import BaseModel

from src.datasets import (AnsweredQuestion, MinimalSource,
                          StudentSearchResults,
                          RagDataset)


class Recall(BaseModel):
    n: int

    @staticmethod
    def IoU_of_sources(src1: MinimalSource, src2: MinimalSource) -> float:
        intersection: float
        union: float
        range1: range
        range2: range

        range1 = range(src1.first_character_index, src1.last_character_index)
        range2 = range(src2.first_character_index, src2.last_character_index)
        intersection = len(set.intersection(set(range1),
                                            set(range2)))
        union = (len(range1) + len(range2)) - intersection

        return intersection / union

    @staticmethod
    def is_matches(source: MinimalSource,
                   true_source: AnsweredQuestion) -> bool:
        for t_src in true_source.sources:
            if source.file_path == t_src.file_path:
                if Recall.IoU_of_sources(source, t_src) > 0.05:
                    return True
        return False

    def evaluate(self, student_source: StudentSearchResults,
                 true_source: RagDataset) -> float:
        correct_sources: list = []
        true_question: AnsweredQuestion | None

        for i, question in enumerate(student_source.search_results):
            true_question = true_source.get_question(question.question_id)
# because of rag_questions field has several accessable type(we are applying
# only AnsweredQuestion look at datatype.py:54)
            if not isinstance(true_question, AnsweredQuestion):
                raise ValueError("Invalid data type.")
            correct_sources.append(set())
            for source in question.retrieved_sources[:self.n]:
                if Recall.is_matches(source, true_question):
                    correct_sources[i].add(source.file_path)

            correct_sources[i] = (len(correct_sources[i]) /
                                  len(true_question.sources))
        return float(sum(correct_sources) / len(correct_sources))
