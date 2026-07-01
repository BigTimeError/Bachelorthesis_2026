#!/usr/bin/env python3

import io
import tokenize
import argparse
import os


def _remove_c_comments(code):
    out = []
    i = 0
    n = len(code)
    in_line_comment = False
    in_block_comment = False
    in_single_quote = False
    in_double_quote = False
    escaped = False

    while i < n:
        ch = code[i]
        nxt = code[i + 1] if i + 1 < n else ""

        if in_line_comment:
            if ch == "\n":
                in_line_comment = False
                out.append(ch)
            i += 1
            continue

        if in_block_comment:
            if ch == "*" and nxt == "/":
                in_block_comment = False
                i += 2
                continue
            if ch == "\n":
                out.append(ch)
            i += 1
            continue

        if in_single_quote:
            out.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == "'":
                in_single_quote = False
            i += 1
            continue

        if in_double_quote:
            out.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_double_quote = False
            i += 1
            continue

        if ch == "/" and nxt == "/":
            in_line_comment = True
            i += 2
            continue

        if ch == "/" and nxt == "*":
            in_block_comment = True
            i += 2
            continue

        if ch == "'":
            in_single_quote = True
            out.append(ch)
            i += 1
            continue

        if ch == '"':
            in_double_quote = True
            out.append(ch)
            i += 1
            continue

        out.append(ch)
        i += 1

    return "".join(out)


def _remove_python_comments(code):
    # Use Python's tokenizer to strip only real comment tokens.
    try:
        out = []
        last_line = 1
        last_col = 0

        for tok in tokenize.generate_tokens(io.StringIO(code).readline):
            tok_type, tok_str, (start_line, start_col), (end_line, end_col), _ = tok

            if tok_type == tokenize.COMMENT:
                continue

            if start_line > last_line:
                out.append("\n" * (start_line - last_line))
                last_col = 0

            if start_col > last_col:
                out.append(" " * (start_col - last_col))

            out.append(tok_str)
            last_line = end_line
            last_col = end_col

        return "".join(out)
    except (tokenize.TokenError, IndentationError):
        return code

def _remove_empty_lines(code):
    lines = code.splitlines()
    cleaned = [line for line in lines if line.strip() != ""]
    return "\n".join(cleaned) + "\n"

def remove_comments(code, file_type="c"):
    if file_type == "c":
        code = _remove_c_comments(code)
    elif file_type == "python":
        code = _remove_python_comments(code)
    return code


def main():
    parser = argparse.ArgumentParser(description="Automatically remove comments from obfuscated code")
    parser.add_argument("-t", "--type", choices=["c", "python"], required=True)
    args = parser.parse_args()

    base_path = "obfuscated_algorithms"
    algo_folders = [f for f in os.listdir(base_path) if os.path.isdir(os.path.join(base_path, f))]

    for algo_folder in algo_folders:
        folder_path = os.path.join(base_path, algo_folder)

        c_files = [f for f in os.listdir(folder_path) if f.endswith(".c")]

        for c_file in c_files:
            file_path = os.path.join(folder_path, c_file)

            with open(file_path, "r", encoding="utf-8") as f:
                code = f.read()

            result = remove_comments(code, args.type)
            result = _remove_empty_lines(result)

            with open(file_path, "w", encoding="utf-8") as f:
                f.write(result)
                print(f"===File: {file_path} cleaned up!")


if __name__ == "__main__":
    main()