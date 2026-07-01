# LLMs robustness against code obfuscation and the impact of prompt engineering

This repository contains the implementation, evaluation framework, datasets, and experimental results accompanying my bachelor's thesis:

> **LLMs robustness against code obfuscation and the impact of prompt engineering**

The goal of this work is to evaluate the robustness of Large Language Models (LLMs) when identifying algorithms that have been transformed using different code obfuscation techniques. Furthermore, the influence of prompt engineering on model performance is investigated.

---

# Repository Structure

```
.
├── evaluation_results/        # CSV files, JSONL logs, generated figures
├── obfuscated_algorithms/     # Obfuscated algorithm implementations
├── tigress_scripts/           # Tigress scripts and original algorithms
│   └── base_algorithms/
├── evaluation_script.py       # Automated LLM evaluation
├── obfuscation_script.py      # Generates obfuscated algorithms
├── csv_creation.py            # Processes evaluation results
├── algorithm_mapping.json     # Maps internal algorithm names to original names
└── README.md
```

---

# Repository Contents

The repository contains:

- Original C implementations of all evaluated algorithms
- Obfuscated algorithm variants generated using Tigress
- Tigress obfuscation scripts
- Automated evaluation framework
- Prompt templates used during evaluation
- Raw evaluation results (CSV and JSONL)
- Generated figures and accuracy statistics

---

# Evaluated Obfuscation Techniques

The following obfuscation techniques were evaluated:

- Arithmetic Encoding
- Control Flow Flattening
- Opaque Predicates
- Virtualization

Additionally, several combinations of these transformations were evaluated to simulate more realistic obfuscation scenarios.

---

# Evaluation Pipeline

The complete evaluation consists of three stages.

## 1. Generate Obfuscated Algorithms

```bash
python obfuscation_script.py
```

This script generates all obfuscated variants of the original algorithms.

## 2. Evaluate the Models

```bash
python evaluation_script.py
```

The evaluation script sends every obfuscated algorithm together with the selected prompting strategy to the configured LLM and stores the results.

## 3. Generate Statistics

```bash
python visualization_script.py
```

This script calculates all accuracy metrics and prints them to the terminal. Futhermore, to visualize the key findings for the proposed research questions it creates the diagrams and saves them.

---

# Requirements

The framework was developed using:

- Python 3
- Tigress Obfuscator
- GCC/Clang
- OpenAI API

---

# Results

The `evaluation_results` directory contains:

- `results.csv` – complete evaluation results
- `incorrect_answer_reasoning.jsonl` – incorrect predictions together with the generated reasoning
- Generated plots

---

# Reproducibility

The complete evaluation can be reproduced by executing the following scripts in order:

1. `obfuscation_script.py`
2. `evaluation_script.py`
3. `visualization_script.py`

The framework automatically generates the obfuscated algorithms, evaluates all configured models, and computes the final statistics.

---

# Thesis

This repository accompanies the bachelor's thesis:

**Evaluating Large Language Models on Obfuscated Source Code**

The thesis investigates:

- the impact of different code obfuscation techniques on LLM-based algorithm identification,
- the influence of prompt engineering,
- recurring reasoning failures of modern language models when analyzing obfuscated source code.

---

# License

This repository is provided for academic and research purposes.
