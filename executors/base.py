from abc import ABC, abstractmethod
from typing import Dict, List, Any
from qiskit import QuantumCircuit
from comparators.qucheck import QuCheckExpectedPropertiesComparator
from comparators.simplestate import SimpleStateExpectedOutputComparator
from evaluators.base import BaseEvaluator
from readers.benchmarks import BaseQiskitBenchmark
from testers.base import BaseTester


class BaseExecutor(ABC):

    def __init__(self, comparator_id: str):
        self._comparator_id = comparator_id

    def get_comparator_id(self) -> str:
        return self._comparator_id

    def get_comparator_args(self, evaluators: List[BaseEvaluator], benchmark: BaseQiskitBenchmark, circuits: Dict[str, QuantumCircuit], inputs: Dict[str, List[Dict[str, bool]]], circuit_id: str):
        comparator_kwargs: Dict[str, Any] = {
            "evaluators": evaluators,
            "inputs": inputs[circuit_id],
        }

        expected_outputs: Dict[str, List[Dict[Any, Any]]] = benchmark.get_outputs()
        tester_classes: Dict[str, List[type(BaseTester)]] = benchmark.get_tester_classes()

        circuit = circuits[circuit_id]

        circuit_expected_outputs = expected_outputs.get(circuit_id, None)
        circuit_tester_classes = tester_classes.get(circuit_id, None)

        if self._comparator_id == SimpleStateExpectedOutputComparator.get_identifier():
            if circuit_expected_outputs is not None:
                comparator_kwargs["expected"] = circuit_expected_outputs
            else:
                raise Exception(
                    f"Expected outputs are required for comparator {self._comparator_id} but not provided for circuit {circuit_id}")

        if self._comparator_id == QuCheckExpectedPropertiesComparator.get_identifier():
            if circuit_tester_classes is not None:
                testers = []
                for circuit_tester_class in circuit_tester_classes:
                    testers.append(circuit_tester_class(circuit))
                comparator_kwargs["testers"] = testers
            else:
                raise Exception(
                    f"Testers are required for comparator {self._comparator_id} but not provided for circuit {circuit_id}")

        return comparator_kwargs

    @abstractmethod
    def execute(self, *args, **kwargs):
        pass

    @abstractmethod
    def store(self, *args, **kwargs):
        pass
