from src.CLI import CLI
from src.error_handling import look_up_error
import fire
import os
import sys

def create_default_folders():
    os.makedirs("data/output/search_results/AnsweredQuestion", exist_ok=True)
    os.makedirs("data/output/search_results/UnansweredQuestion", exist_ok=True)
    os.makedirs("data/output/search_results_and_answer/AnsweredQuestion",
                exist_ok=True)
    os.makedirs("data/output/search_results_and_answer/UnansweredQuestion",
                exist_ok=True)


if __name__ == "__main__":
    try:
        create_default_folders()
        fire.Fire(CLI(input_file="data/raw/vllm-0.10.1"))
    except Exception as e:
        print(f"Error: {look_up_error(e)}", file=sys.stderr)
        sys.exit(1)
