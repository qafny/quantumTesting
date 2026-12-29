import logging
from typing import Dict, List, Any, Tuple
from qiskit import QuantumCircuit
import helpers.argparsing as helper_args
from comparators.base import BaseComparator
from comparators.simplestate import SimpleStateExpectedStateComparator
from evaluators.base import BaseEvaluator
from executors.base import BaseExecutor
from parser.transformers.base import BaseTransformer
from readers.benchmarks import BaseQiskitBenchmark
from writers.csv import ComparatorOutputCSVWriter


class CircuitTransformerExecutor(BaseExecutor):

    def __init__(self, evaluator_id: str, comparator_id: str, transformer_ids: List[str], qiskit_opt_level: int):
        super(CircuitTransformerExecutor, self).__init__(comparator_id)

        self._evaluator_id: str = evaluator_id
        self._transformer_ids: List[str] = transformer_ids

        self._evaluator_class: type[BaseEvaluator] = helper_args.parse_evaluators_list([evaluator_id])[0]
        self._comparator_class: type[BaseComparator] = helper_args.parse_comparator(comparator_id)
        self._transformer_classes: List[type[BaseTransformer]] = helper_args.parse_transformers_list(transformer_ids)
        self._qiskit_opt_level: int = qiskit_opt_level

    def _get_reference_outputs(self, circuit: QuantumCircuit, inputs: List[Dict[str, bool]]) -> List[List[Tuple[complex, Dict[str, bool]]]]:
        evaluator_kwargs: Dict[str, Any] = {
            "qc": circuit,
            "optimization_level": self._qiskit_opt_level,
        }

        evaluator = self._evaluator_class(**evaluator_kwargs)

        outs = []
        for ins in inputs:
            outs.append(evaluator.evaluate(ins))

        return outs

    def inject_comparator_kwargs(self, comparator_kwargs: Dict[str, Any], reference_states: List[List[Tuple[complex, Dict[str, bool]]]]):
        if self._comparator_id == SimpleStateExpectedStateComparator.get_identifier():
            comparator_kwargs["expected_states"] = reference_states

        return comparator_kwargs

    def execute(self, benchmark: BaseQiskitBenchmark):
        circuits: Dict[str, QuantumCircuit] = benchmark.get_qiskit_circuits()
        inputs: Dict[str, List[Dict[str, bool]]] = benchmark.get_inputs()

        outs = {}
        for circuit_id in circuits.keys():
            logging.info(f"Testing Circuit: {circuit_id}")

            outs[circuit_id] = {}

            circuit = circuits[circuit_id]
            circuit_inputs = inputs[circuit_id]

            logging.info(f"Computing Reference States using Evaluator: {self._evaluator_id}")
            reference_states: List[List[Tuple[complex, Dict[str, bool]]]] = self._get_reference_outputs(circuit, circuit_inputs)
            logging.info(f"Completed Computing Reference States using Evaluator: {self._evaluator_id}")

            logging.info(f"Started Evaluating Transformers")
            for trans_class in self._transformer_classes:
                logging.info(f"Started Evaluating Transformer: {trans_class.get_identifier()}")

                trans_kwargs: Dict[str, Any] = {
                    "qc": circuit,
                }

                transformer = trans_class(**trans_kwargs)
                transformed_circuit = transformer.transform()

                evaluator_kwargs: Dict[str, Any] = {
                    "qc": transformed_circuit,
                    "optimization_level": self._qiskit_opt_level,
                }
                evaluator = self._evaluator_class(**evaluator_kwargs)

                comparator_kwargs = self.get_comparator_args([evaluator], benchmark, circuits, inputs, circuit_id)
                comparator_kwargs = self.inject_comparator_kwargs(comparator_kwargs, reference_states)
                comparator: BaseComparator = self._comparator_class(**comparator_kwargs)

                results = comparator.compare()

                outs[circuit_id][trans_class.get_identifier()] = {
                    "results": results,
                    "circuit_changed": transformed_circuit != circuit,
                    "original_gates": len(circuit.data),
                    "transformed_gates": len(transformed_circuit.data),
                }

                logging.info(f"Completed Evaluating Transformer: {trans_class.get_identifier()}")

            logging.info(f"Completed Evaluating Transformers")

            logging.info(f"Finished Testing Circuit: {circuit_id}")

        return outs

    def store(self, base_out_dir: str, benchmark_path: str, run_id: str, results: Dict[str, Any]):
        outs = {}
        for circuit_id, c_results in results.items():
            outs[circuit_id] = []
            for trans_id, ct_results in c_results.items():
                for ct_result in ct_results["results"]:
                    outs[circuit_id].append({
                        "trans_id": trans_id,
                        **{k: v for k, v in ct_results.items() if k != "results"},
                        **ct_result
                    })

        writer = ComparatorOutputCSVWriter(base_out_dir, benchmark_path, run_id)
        writer.write(outs)

