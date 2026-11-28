from pydantic import BaseModel

from src.datasets import MinimalAnswer, MinimalSource


class Recall(BaseModel):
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
                   true_source: MinimalAnswer) -> bool:
        for t_src in true_source.retrieved_sources:
            if source.file_path == t_src.file_path:
                if Recall.IoU_of_sources(source, t_src) >= 0.05:
                    return True
        return False
