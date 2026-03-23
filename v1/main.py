
import argparse
import sys
import os
import math
from collections import Counter

# =========================
# Utils
# =========================

def read_file(file_path: str) -> str:
    if not os.path.exists(file_path):
        print("Error: file not found")
        sys.exit(1)
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def tokenize(text: str):
    return text.lower().split()


# =========================
# Vectorization (TF)
# =========================

def compute_tf(tokens):
    counter = Counter(tokens)
    total = sum(counter.values())
    return {k: v / total for k, v in counter.items()}


def build_vector(tf_dict, vocab):
    return [tf_dict.get(word, 0.0) for word in vocab]


def vectorize(file_path):
    text = read_file(file_path)
    tokens = tokenize(text)
    tf = compute_tf(tokens)
    vocab = sorted(tf.keys())
    vector = build_vector(tf, vocab)
    return vector, vocab


def save_vector(vector, vocab, output_path):
    with open(output_path, "w", encoding="utf-8") as f:
        for word, value in zip(vocab, vector):
            f.write(f"{word}:{value}\n")


def load_vector(file_path):
    if not os.path.exists(file_path):
        print("Error: file not found")
        sys.exit(1)

    vocab = []
    vector = []

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            word, val = line.strip().split(":")
            vocab.append(word)
            vector.append(float(val))

    return vector, vocab


# =========================
# Similarity
# =========================

def cosine_similarity(v1, v2):
    if len(v1) != len(v2):
        print("Error: dimension mismatch")
        sys.exit(3)

    dot = sum(a * b for a, b in zip(v1, v2))
    norm1 = math.sqrt(sum(a * a for a in v1))
    norm2 = math.sqrt(sum(b * b for b in v2))

    if norm1 == 0 or norm2 == 0:
        return 0.0

    return dot / (norm1 * norm2)


def jaccard_tokens(tokens1, tokens2):
    set1 = set(tokens1)
    set2 = set(tokens2)

    union = len(set1 | set2)
    if union == 0:
        return 0.0

    return len(set1 & set2) / union


def jaccard_vectors(v1, v2):
    # convert to non-zero index set (SDD requirement)
    set1 = {i for i, v in enumerate(v1) if v != 0}
    set2 = {i for i, v in enumerate(v2) if v != 0}

    union = len(set1 | set2)
    if union == 0:
        return 0.0

    return len(set1 & set2) / union


# =========================
# Commands
# =========================

def align_vectors(v1, vocab1, v2, vocab2):
    vocab = sorted(set(vocab1) | set(vocab2))
    tf1 = dict(zip(vocab1, v1))
    tf2 = dict(zip(vocab2, v2))

    vec1 = [tf1.get(w, 0) for w in vocab]
    vec2 = [tf2.get(w, 0) for w in vocab]

    return vec1, vec2


def cmd_vectorize(args):
    vector, vocab = vectorize(args.file)
    save_vector(vector, vocab, args.output)
    print(f"Vector saved to {args.output}")


def cmd_compare(args):
    if args.metric not in ["cosine", "jaccard"]:
        print("Error: invalid metric")
        sys.exit(2)

    if args.metric == "cosine":
        v1, vocab1 = vectorize(args.file1)
        v2, vocab2 = vectorize(args.file2)

        vec1, vec2 = align_vectors(v1, vocab1, v2, vocab2)
        score = cosine_similarity(vec1, vec2)

    else:
        t1 = tokenize(read_file(args.file1))
        t2 = tokenize(read_file(args.file2))
        score = jaccard_tokens(t1, t2)

    print(f"Similarity ({args.metric}): {round(score, 4)}")


def cmd_sim(args):
    if args.metric not in ["cosine", "jaccard"]:
        print("Error: invalid metric")
        sys.exit(2)

    v1, vocab1 = load_vector(args.vec1)
    v2, vocab2 = load_vector(args.vec2)

    vec1, vec2 = align_vectors(v1, vocab1, v2, vocab2)

    if args.metric == "cosine":
        score = cosine_similarity(vec1, vec2)
    else:
        score = jaccard_vectors(vec1, vec2)

    print(f"Similarity ({args.metric}): {round(score, 4)}")


# =========================
# CLI
# =========================

def main():
    parser = argparse.ArgumentParser(prog="program")
    subparsers = parser.add_subparsers(dest="command")

    p_vec = subparsers.add_parser("vectorize")
    p_vec.add_argument("file")
    p_vec.add_argument("--output", required=True)
    p_vec.set_defaults(func=cmd_vectorize)

    p_cmp = subparsers.add_parser("compare")
    p_cmp.add_argument("file1")
    p_cmp.add_argument("file2")
    p_cmp.add_argument("--metric", required=True)
    p_cmp.set_defaults(func=cmd_compare)

    p_sim = subparsers.add_parser("sim")
    p_sim.add_argument("vec1")
    p_sim.add_argument("vec2")
    p_sim.add_argument("--metric", required=True)
    p_sim.set_defaults(func=cmd_sim)

    args = parser.parse_args()

    if not hasattr(args, "func"):
        parser.print_help()
        sys.exit(4)

    args.func(args)


if __name__ == "__main__":
    main()
