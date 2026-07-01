import argparse
import os
import json
import csv
import logging
import random
from openai import OpenAI
import time

client = OpenAI()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("evaluation.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# def fake_llm_call(prompt):
#     cases = [
#         {
#             "algorithm": "BubbleSort",
#             "reasoning": "Repeated adjacent swaps indicate bubble sort."
#         },
#         {
#             "algorithm": "InsertionSort",
#             "reasoning": "Looks like insertion sort due to shifting behavior."
#         },
#         "INVALID JSON",
#         {
#             "algorithm": "QuickSort"
#         }
#     ]

#     choice = random.choice(cases)

#     if isinstance(choice, str):
#         return choice

#     return json.dumps(choice)#


# Here follow explanations as to each prompt was used:
# Prompt 1: basic. This prompt is just a basic prompt that tells the LLM to identify the algorithm.
# Prompt 2: clarification. This prompt clarifies that the LLM is working with obfuscated code. 
#           This is intended to verify if there is a difference in accuracy if the model is actively being told that it is working with obfuscated code.
# Prompt 3: analyzing. This prompt requests the LLM to analyze the given code before answering which algorithm has been obfuscated.
#           This is intended to verify if there is a difference in accuracy if the model is being told to throughly analyze the code.
# Prompt 4: selection. This prompt gives the LLM a list of algorithms to chose from which one it thinks is the right one.
#           This list should have a rather large number of entries (at least more than the algorithms that are being used for testing) 
#           and various kinds, not just for example sorting alrogithms.
requests = {
    "basic": """
            Identify the algorithm implemented in the following code.
            """,
    "clarification": """
                    The following code has been heavily obfuscated using transformations
                    that preserve its semantics but alter its structure.

                    Identify the original algorithm implemented in the code.
                    """,
    "analyzing": """
                Analyze the following obfuscated code step by step.

                Especially focus on the following:
                - control-flow
                - data movement
                - comparisons

                Then identify the algorithm implemented in the code.
                """,
    "selection": """
                The following code has been obfuscated.
                Select the correct algorithm from the list below:

                Fibonacci, A-Star, String to ASCII, Heap Sort, Binary Search, Modular Inverse, Reverse, Bellman-Ford, Selection Sort, Lowest Common Ancestor, Decimal to Hex,
                BFS, Edit Distance, Random, Armstrong, Radix Sort, Multiplication Table, Boyer-Moore, Floyd, Binary Addition, Quick Sort, Interpolation Search, Recursive Sum,
                Minimum Spanning Tree, Palindrome, Binary Exponentiation, Merge Sort, String Comparison, File I/O, Vowel Count, Recursive Factorial, Decimal to Binary, 
                Longest Common Subsequence, Ternary Search, DFS, Roman Numeral Conversion, Frequency, Anagram, Insertion Sort, String Concatenation, Binary Multiplication, Pyramid,
                Minimum and Maximum in Array, Decimal to Octal, Linear Search, Dijkstra, Factorial, Greatest Common Divisor, Recursive Greatest Common Divisor, Least Common Multiple

                You must choose exactly one algorithm from the list.
                """
}


answer_layout = """
Return only a valid JSON object in the following format:

{
  "algorithm": "<name of the algorithm>",
  "reasoning": "<short explanation why the algorithm was chosen>"
}

The reasoning must be concise (1-4 sentences).
Do not include any additional text before or after the JSON.
"""

# Prompt = requests[type] + \n + obfuscated_code + \n + answer_layout

# For the first prototype I will implement the pipline in a way, that upon executing the evaluation script, one can pass the number of repetitions.
# (how often the same algorithm and obfuscation technique shall be testet) as args
# Furthermore it relies heavily on the correct dictionary structure to grab the right algorithms and obfuscations so we do not have to hardcode any paths, but always use it relative from the script
# Also it is needed to discuss the logic of the repetitions/evaluations. Should all algorithms with each technique be evaluated when executing, 
# or shoud one be able to give the algorithm that needs to be executed when starting the script
# also how to handle different llms (codex/codex mini). In this first prototype we will only handle one llm to check for functionality

# We use "gpt-5-codex" and "gpt-5.4-mini"
# Add functoionality to give modell name as argument when executing programm
def llm_call(prompt):
    try:
        response = client.responses.create(
            model="gpt-5.4-mini",
            input=prompt
        )

        return response.output_text

    except Exception as e:
        print(f"API Fehler: {e}")
        return None


def add_incorrect_reasoning(reasoning, prompt_type, obfuscation_technique, wanted_algorithm, answered_algorithm, model_name):
    os.makedirs("evaluation_results", exist_ok=True)
   
    entry = {
        "model_name": model_name,
        "wanted_algorithm": wanted_algorithm,
        "answered_algorithm": answered_algorithm,
        "prompt_type": prompt_type,
        "obfuscation_technique": obfuscation_technique,
        "reasoning": reasoning
    }

    with open("evaluation_results/incorrect_answer_reasoning.jsonl", "a") as f:
        f.write(json.dumps(entry) + "\n")


def add_result_csv(row):
    os.makedirs("evaluation_results", exist_ok=True)
    with open("evaluation_results/results.csv", "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(row)


def handle_llm_response(prompt_type, obfuscation_technique, algorithm_trivial, llm_response, algorithm_mapping, model_name):
    algorithm = algorithm_mapping.get(algorithm_trivial, "Unknown")
   
    try:
        data = json.loads(llm_response)
    except json.JSONDecodeError:
        logger.warning("Invalid JSON response from LLM")
        add_result_csv([model_name, algorithm, obfuscation_technique, prompt_type, "INVALID_JSON", 0])
        return

    algorithm_answer = normalize(data["algorithm"])

    if algorithm_answer != normalize(algorithm):
        logger.info(f"Incorrect prediction | expected={algorithm}, got={algorithm_answer}")
        reasoning_answer = data.get("reasoning", "")
        add_incorrect_reasoning(reasoning_answer, prompt_type, obfuscation_technique, algorithm, algorithm_answer, model_name)
        add_result_csv([model_name, algorithm, obfuscation_technique, prompt_type, algorithm_answer, 0]) # HARDCODED ONE LLM TYPE !!!!!!!!!!!
    else:
        logger.debug(f"Correct prediction: {algorithm}")
        add_result_csv([model_name, algorithm, obfuscation_technique, prompt_type, algorithm_answer, 1]) # HARDCODED ONE LLM TYPE !!!!!!!!!!!


def parse_input_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("repetition", type=int)

    args = parser.parse_args()
  
    if args.repetition < 1:
        raise ValueError("Cannot have < 1 repetitions")

    return args.repetition

def fetch_mapping_json():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(script_dir, "algorithm_mapping.json")

    with open(json_path, "r", encoding="utf-8") as f:
        mapping = json.load(f)

    return mapping

def init_csv():
    if not os.path.exists("evaluation_results/results.csv"):
        add_result_csv(["model", "algorithm", "obfuscation", "prompt", "prediction", "correct"])


def normalize(name):
    return name.lower().replace(" ", "")


def read_obfuscated_algorithm(path):
    logger.debug(f"Reading file: {path}")
    with open(path, "r") as file:
        content = file.read()

    return content
   

def build_prompt(template, code):
    return f"""
{template}

---------------------------- CODE START ----------------------------
{code}
---------------------------- CODE END ------------------------------

{answer_layout}
"""


def evaluation_loop(repetitions, mapping):
    evaluated_algos = 0
    base_path = "obfuscated_algorithms"
    algo_folders = [f for f in os.listdir(base_path) if os.path.isdir(os.path.join(base_path, f))]

    logger.info(f"Found {len(algo_folders)} algorithm folders")

    for algo_folder in algo_folders:
        logger.info(f"Processing algorithm folder: {algo_folder}")

        folder_path = os.path.join(base_path, algo_folder)
        c_files = [f for f in os.listdir(folder_path) if f.endswith(".c")]

        logger.info(f"Found {len(c_files)} C files in {algo_folder}")

        for c_file in c_files:
            file_path = os.path.join(folder_path, c_file)

            name = c_file.removesuffix(".c")
            if "-" in name:
                algorithm, obfuscation_technique = name.split("-", 1)
            else:
                algorithm = name
                obfuscation_technique = "unknown"
            
            logger.info(f"Evaluating file: {file_path}")
            logger.debug(f"Parsed algorithm={algorithm}, obfuscation={obfuscation_technique}")

            code = read_obfuscated_algorithm(file_path)
            for x in range(repetitions):
                logger.debug(f"Run {x+1}/{repetitions} for {c_file}")
                for key, value in requests.items():
                    logger.debug(f"Sending prompt type: {key}")
                    prompt = build_prompt(value, code)
                
                    # HERE SEND TO API CALL
                    response = llm_call(prompt)
                    time.sleep(1)
                    evaluated_algos += 1
                    print(f"Evaluated {evaluated_algos}/456 times")

                    handle_llm_response(key, obfuscation_technique, algorithm, response, mapping, "gpt-5.4-mini")


def main():
    logger.info("Initializing evaluation")

    repetitions = parse_input_args()
    mapping = fetch_mapping_json()
    init_csv()

    logger.info(f"Loaded mapping with {len(mapping)} entries")
    logger.info(f"Repetitions set to {repetitions}")

    logger.info("Starting evaluation")
    evaluation_loop(repetitions, mapping)



if __name__ == "__main__":
    main()
