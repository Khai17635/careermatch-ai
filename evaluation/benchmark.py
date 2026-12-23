"""Run each method in a fresh process, capturing peak resident working set."""

import argparse
import json
import math
import platform
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path
from statistics import mean
from time import perf_counter

from .dataset import SEED, generate, write

K = 3
THRESHOLD = 50


def metrics(rankings: list[list[tuple[float, bool]]]) -> dict:
    tp = fp = fn = 0
    precisions = []
    recalls = []
    reciprocal = []
    gains = []
    for ranking in rankings:
        for score, hit in ranking:
            predicted = score >= THRESHOLD
            tp += predicted and hit
            fp += predicted and not hit
            fn += not predicted and hit
        positions = [index for index, (_, hit) in enumerate(ranking, 1) if hit]
        top = [pos for pos in positions if pos <= K]
        precisions.append(len(top) / K)
        recalls.append(len(top) / len(positions) if positions else 0)
        reciprocal.append(1 / positions[0] if positions else 0)
        ideal = sum(1 / math.log2(j + 2) for j in range(min(len(positions), K)))
        gains.append(sum(1 / math.log2(pos + 1) for pos in top) / ideal if ideal else 0)
    return {
        key: round(val, 4)
        for key, val in {
            "Precision": tp / max(1, tp + fp),
            "Recall": tp / max(1, tp + fn),
            "F1": 2 * tp / max(1, 2 * tp + fp + fn),
            "Precision@3": mean(precisions),
            "Recall@3": mean(recalls),
            "MRR": mean(reciprocal),
            "NDCG@3": mean(gains),
        }.items()
    }


def peak_mib() -> float:
    if sys.platform == "win32":
        import psutil

        return psutil.Process().memory_info().peak_wset / 2**20
    import resource

    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (
        2**20 if sys.platform == "darwin" else 1024
    )


def worker(method: str) -> dict:
    from careermatch.engine import Job, rank

    resumes, rows = generate()
    jobs = [Job(row["id"], row["text"]) for row in rows]
    families = {row["id"]: row["family"] for row in rows}
    rankings = []
    start = perf_counter()
    for resume in resumes:
        predictions = rank(resume["text"], jobs, method)
        rankings.append([(p.score, families[p.title] == resume["family"]) for p in predictions])
    elapsed = perf_counter() - start
    return {
        "method": method,
        **metrics(rankings),
        "ms/query": round(1000 * elapsed / len(resumes), 3),
        "Peak MiB": round(peak_mib(), 2),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--semantic", action="store_true")
    parser.add_argument("--worker")
    args = parser.parse_args()
    if args.worker:
        print(json.dumps(worker(args.worker)))
        return
    write()
    methods = ["keyword", "tfidf", "hybrid"]
    packages = ["scikit-learn", "numpy"]
    if args.semantic:
        methods.extend(["semantic", "hybrid_semantic"])
        packages.extend(["onnxruntime", "tokenizers"])
    results = []
    for method in methods:
        output = subprocess.check_output(
            [sys.executable, "-m", "evaluation.benchmark", "--worker", method], text=True
        )
        results.append(json.loads(output))
        print(results[-1], flush=True)
    resumes, jobs = generate()
    data = {
        "synthetic": True,
        "seed": SEED,
        "threshold": THRESHOLD,
        "k": K,
        "queries": len(resumes),
        "jobs": len(jobs),
        "platform": f"{platform.system()} {platform.release()} {platform.machine()}",
        "python": platform.python_version(),
        "packages": {p: version(p) for p in packages},
        "results": results,
    }
    path = Path("reports/benchmark.json")
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf8", newline="\n")


if __name__ == "__main__":
    main()
