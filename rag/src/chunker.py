from pydantic import BaseModel
from typing import ClassVar
from glob import glob
from langchain_text_splitters import Language, RecursiveCharacterTextSplitter
from tqdm import tqdm
from typing import Any
import os
import bm25s
import pickle
import shutil

from src.datasets import MinimalSource

CHUNK_INDEX_FD = os.path.abspath("data/processed/index_chunks") + "/bm25"
PICKLE_FD = os.path.abspath("data/processed/index_chunks") + '/pickle_obj'


class Chunker(BaseModel):
    py_files: list
    md_files: list
    max_size_chunk: int

    chunks: ClassVar[list] = []

    def chunk(self) -> None:
        py_splitter: Any = RecursiveCharacterTextSplitter.from_language(
                    language=Language.PYTHON,
                    chunk_size=self.max_size_chunk,
                    chunk_overlap=150,
                    add_start_index=True
                )
        md_splitter: Any = RecursiveCharacterTextSplitter(
                    chunk_size=self.max_size_chunk,
                    chunk_overlap=150,
                    separators=["\n\n", "\n", " ", ""],
                    add_start_index=True,
                )

        for f in tqdm(self.md_files + self.py_files,
                      desc="cutting and saving chunk",
                      unit="file"):
            if '.md' in f:
                Chunker.md_chunker(md_splitter, f, self.max_size_chunk)
            else:
                Chunker.py_chunker(py_splitter, f, self.max_size_chunk)

    @staticmethod
    def py_chunker(splitter: Any, py_file: str, ms: int) -> None:
        content: str
        chunk: MinimalSource

        with open(py_file, "r") as c:
            content = c.read()

        for c in splitter.create_documents([content]):
            chunk = MinimalSource(file_path=py_file,
                                  first_character_index=c.metadata
                                  ["start_index"],
                                  text=c.page_content)
            Chunker.chunks.append(chunk)
            with open(PICKLE_FD + f'/chunk{chunk.id}_{ms}.pkl', "wb") as file:
                pickle.dump(chunk, file)

    @staticmethod
    def md_chunker(splitter: Any, md_file: str, ms: int) -> None:
        content: str
        chunk: MinimalSource

        with open(md_file, "r") as c:
            content = c.read()

        for c in splitter.create_documents([content]):
            chunk = MinimalSource(file_path=md_file,
                                  first_character_index=c.metadata
                                  ["start_index"],
                                  text=c.page_content)
            Chunker.chunks.append(chunk)
            with open(PICKLE_FD + f'/chunk{chunk.id}_{ms}.pkl', "wb") as file:
                pickle.dump(chunk, file)


class Indexer(Chunker):
    @classmethod
    def build(cls, input_file: str, max_size_chunk: int) -> "Indexer":
        abs_path: str = os.path.abspath(input_file)

        if not os.path.exists(abs_path):
            raise FileNotFoundError("Doesnt exist.")

        if (not (10 < max_size_chunk <= 2000) or
                not isinstance(max_size_chunk, int)):
            raise ValueError("max_chunk_size wrong typy, tiny size or \
exceed the limit")

        shutil.rmtree(CHUNK_INDEX_FD, ignore_errors=True)
        os.makedirs(CHUNK_INDEX_FD, exist_ok=True)
        shutil.rmtree(PICKLE_FD, ignore_errors=True)
        os.makedirs(PICKLE_FD, exist_ok=True)

        py_files = sorted(glob(os.path.join(abs_path, "**", "*.py"),
                               recursive=True),
                          key=lambda f: f)
        md_files = sorted(glob(os.path.join(abs_path, "**", "*.md"),
                               recursive=True),
                          key=lambda f: f)
        if md_files + py_files == []:
            print("Nothing was given for processing.")
            exit(0)
        return cls(py_files=py_files,
                   md_files=md_files,
                   max_size_chunk=max_size_chunk)

    def process(self) -> None:
        chunks: list = [chunk.text for chunk in Chunker.chunks]

        def build_bm25_indexes() -> None:
            tokens: Any
            retriever: Any

            metadata: list = [c.model_dump() for c in Chunker.chunks]

            tokens = bm25s.tokenize(chunks)
            retriever = bm25s.BM25(corpus=metadata)

            retriever.index(tokens)
            retriever.save(CHUNK_INDEX_FD)
            print("Indexing completed and saved into", CHUNK_INDEX_FD)

        print("bm25 indexing ...")
        build_bm25_indexes()
