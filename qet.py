import argparse
import datetime
import logging
from typing import List, Dict, Any
from executors.base import BaseExecutor
from executors.io import CircuitIOExecutor
from executors.transformers import CircuitTransformerExecutor
from globals import TagProcessor
from readers.benchmarks import LibraryQiskitBenchmark, CustomQiskitBenchmark


def parser_generator():
    parser = argparse.ArgumentParser(description="QET: Testing of Quantum Programs across Target Platforms")
    parser.add_argument('--bench_path', type=str, default="benchmarks/arithmetic", help="Path to the Benchmark Folder")
    parser.add_argument("--mode", type=str, default="io", help="The mode to run QET on. Refer to the readme.")
    parser.add_argument('--tags', nargs='+', default=[], help="Tags for QET to represent different embedded functions. Refer to the readme.")
    parser.add_argument("--comp", type=str, default="spa", help="The comparator to use. Defaults to Simple Pairwise State Comparator")
    parser.add_argument("--evals", nargs='+', default=["qet", "tsim"], help="List of evaluators to run")
    parser.add_argument("--trans", nargs='+', default=["Optimize1qGates", "Optimize1qGatesDecomposition", "Optimize1qGatesSimpleCommutation", "CommutativeInverseCancellation", "OptimizeCliffords", "OptimizeCliffordT", "Split2QUnitariesComponent", "TwoQubitPeepholeOptimization", "CommutativeOptimization"], help="List of transformers to run")
    parser.add_argument("--opt_level", type=int, default=0, help="The optimization level to use for the qiskit transpiler. Defaults to 0")
    parser.add_argument("--log", type=int, default=logging.DEBUG, help="Logging Level")
    parser.add_argument('--out', type=str, default=".outputs", help="Path to Store the Results")
    return parser.parse_args()


def run_qet(run_id, tags, mode, base_out_dir, benchmark_path, comparator_id, evaluator_ids, transformer_ids, qiskit_opt_level):
    logging.info(f"Setting Globals")
    TagProcessor().set_tags(tags=tags)
    logging.info(f"Finished Setting Globals")

    logging.info(f"Reading Benchmark: {benchmark_path}")
    if LibraryQiskitBenchmark.is_library_benchmark(benchmark_path):
        benchmark = LibraryQiskitBenchmark(benchmark_path)
    elif CustomQiskitBenchmark.is_custom_benchmark(benchmark_path):
        benchmark = CustomQiskitBenchmark(benchmark_path)
    else:
        raise ValueError(f"Unsupported benchmark: {benchmark_path}")

    if mode == "io":
        logging.info(f"Mode: {mode}. Ignoring Transformers")

        executor = CircuitIOExecutor(evaluator_ids, comparator_id, qiskit_opt_level)
        results = executor.execute(benchmark, base_out_dir, run_id)
    elif mode == "transformer":
        logging.info(f"Mode: {mode}")

        logging.info("Validating Tags")
        if TagProcessor().remove_prefixed_hadamards() or TagProcessor().remove_prefixed_hadamards() or TagProcessor().remove_measure():
            raise ValueError(f"Unsupported Tags")

        logging.info(f"Validating Evaluators")
        if len(evaluator_ids) != 1:
            raise ValueError(f"Expected 1 Evaluator. Found: {len(evaluator_ids)}")

        logging.info("Validating Transformers")
        if len(transformer_ids) == 0:
            raise ValueError(f"Expected at least 1 Transformer. Found: 0")

        executor = CircuitTransformerExecutor(evaluator_ids[0], comparator_id, transformer_ids, qiskit_opt_level)
        results = executor.execute(benchmark)
    else:
        raise ValueError(f"Unsupported mode: {mode}")

    return executor, results


def store_results(run_id: str, base_out_dir: str, benchmark_path: str, executor: BaseExecutor, results: Dict[str, Any]):
    logging.info("Storing Results")

    executor.store(base_out_dir, benchmark_path, run_id, results)

    logging.info("Finished Storing Results")


if __name__ == "__main__":
    run_id = str(int(datetime.datetime.now().timestamp()))

    args = parser_generator()

    logging.basicConfig(level=args.log)

    logging.info("Starting QET Testing")
    executor, results = run_qet(run_id, args.tags, args.mode, args.out, args.bench_path, args.comp, args.evals, args.trans, args.opt_level)

    logging.info(results)

    store_results(run_id, args.out, args.bench_path, executor, results)

    logging.info("Finished QET Testing")
