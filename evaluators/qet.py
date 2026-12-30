import logging
from abc import ABC
from typing import Dict
from qiskit import QuantumCircuit
from evaluators.base import BaseEvaluator
from evaluators.basis import RZXGatesetBasis, ZRGateSetBasis, GateSetBasis, CliffordGateSetBasis, CliffordTGateSetBasis
from helpers.qubits import get_system_state_from_qubits
from qetast.simulators import QETSimulator
import evaluators.utils as eval_utils


class QETEvaluator(BaseEvaluator, ABC):

    def __init__(self, qc: QuantumCircuit, basis: GateSetBasis, optimization_level: int, **kwargs):
        logging.info(f"Initializing QETEvaluator with Basis {basis.get_identifier()}")
        super(QETEvaluator, self).__init__(qc, basis, optimization_level)
        logging.info("Finished Initializing QETEvaluator")

    def evaluate(self, ins: Dict[str, bool]):
        logging.info("Evaluating using QETEvaluator")
        initial_state = get_system_state_from_qubits(ins)

        simulator = QETSimulator(initial_state)
        simulator.visitRoot(self.get_circuit_ast())

        state = []
        for (amp, sd) in simulator.state:
            amp = eval_utils.zcomplex(amp)

            # We eliminate 0 amplitude basis-kets.
            if amp == 0:
                continue

            state.append((amp, sd))

        logging.info("Finished Evaluating using QETEvaluator")

        return state


class QETRZXEvaluator(QETEvaluator):

    def __init__(self, qc: QuantumCircuit, optimization_level: int, **kwargs):
        super(QETRZXEvaluator, self).__init__(qc, RZXGatesetBasis(), optimization_level)

    @staticmethod
    def get_identifier():
        return "qet-rzx"


class QETZREvaluator(QETEvaluator):

    def __init__(self, qc: QuantumCircuit, optimization_level: int, **kwargs):
        super(QETZREvaluator, self).__init__(qc, ZRGateSetBasis(), optimization_level)

    @staticmethod
    def get_identifier():
        return "qet-zr"


class QETCliffordEvaluator(QETEvaluator):

    def __init__(self, qc: QuantumCircuit, optimization_level: int, **kwargs):
        super(QETCliffordEvaluator, self).__init__(qc, CliffordGateSetBasis(), optimization_level)

    @staticmethod
    def get_identifier():
        return "qet-clifford"


class QETCliffordTEvaluator(QETEvaluator):

    def __init__(self, qc: QuantumCircuit, optimization_level: int, **kwargs):
        super(QETCliffordTEvaluator, self).__init__(qc, CliffordTGateSetBasis(), optimization_level)

    @staticmethod
    def get_identifier():
        return "qet-clifford-t"
