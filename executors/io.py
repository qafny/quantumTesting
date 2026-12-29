import logging
from typing import Dict, List, Any
from qiskit import QuantumCircuit
from comparators.base import BaseComparator
from evaluators.base import BaseEvaluator
from executors.base import BaseExecutor
from readers.benchmarks import BaseQiskitBenchmark
import helpers.argparsing as helper_args
from writers.csv import ComparatorOutputCSVWriter
from writers.evaluators import EvaluatorParsedCircuitWriter


class CircuitIOExecutor(BaseExecutor):

    def __init__(self, evaluator_ids: List[str], comparator_id: str, qiskit_opt_level: int):
        super(CircuitIOExecutor, self).__init__(comparator_id)

        self._evaluator_ids: List[str] = evaluator_ids

        self._evaluator_classes: List[type[BaseEvaluator]] = helper_args.parse_evaluators_list(evaluator_ids)
        self._comparator_class: type[BaseComparator] = helper_args.parse_comparator(comparator_id)
        self._qiskit_opt_level: int = qiskit_opt_level

    def execute(self, benchmark: BaseQiskitBenchmark, base_out_dir: str, run_id: str):
        circuits: Dict[str, QuantumCircuit] = benchmark.get_qiskit_circuits()
        inputs: Dict[str, List[Dict[str, bool]]] = benchmark.get_inputs()

        logging.info(f"Read Circuits Count: {len(circuits)}")
        logging.info(f"Read Inputs Count: {len(inputs)}")

        logging.info("Start Testing")

        pc_writer = EvaluatorParsedCircuitWriter(base_out_dir, benchmark.get_benchmark_folder(), run_id)

        outs = {}
        for circuit_id in circuits.keys():
            logging.info(f"Testing Circuit: {circuit_id}")

            circuit = circuits[circuit_id]

            evaluators: List[BaseEvaluator] = []
            for evaluator_class in self._evaluator_classes:
                evaluator_kwargs: Dict[str, Any] = {
                    "qc": circuit,
                    "optimization_level": self._qiskit_opt_level,
                }

                evaluator = evaluator_class(**evaluator_kwargs)
                evaluators.append(evaluator)

            comparator_kwargs = self.get_comparator_args(evaluators, benchmark, circuits, inputs, circuit_id)
            comparator: BaseComparator = self._comparator_class(**comparator_kwargs)

            logging.info("Storing Parsed Circuits")
            for evaluator in evaluators:
                pc_writer.write(circuit_id, evaluator)
            logging.info("Finished Storing Parsed Circuits")

            outs[circuit_id] = comparator.compare()

            logging.info(f"Finished Testing Circuit: {circuit_id}")

        return outs

    def store(self, base_out_dir: str, benchmark_path: str, run_id: str, results: Dict[str, Any]):
        writer = ComparatorOutputCSVWriter(base_out_dir, benchmark_path, run_id)
        writer.write(results)
