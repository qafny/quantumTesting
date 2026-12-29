import logging
from abc import ABC
from qiskit import QuantumCircuit
from qiskit.circuit import Parameter
from qiskit.circuit.library import UGate, CXGate
from qiskit.transpiler import PassManager, TransformationPass, Target, InstructionProperties
from qiskit.transpiler.passes import Optimize1qGates, Optimize1qGatesDecomposition, Optimize1qGatesSimpleCommutation, \
    CommutativeInverseCancellation, OptimizeCliffords, OptimizeCliffordT, Split2QUnitaries, \
    TwoQubitPeepholeOptimization, CommutativeOptimization
from parser.transformers.base import BaseTransformer


class OptimizationPassComponentTransformer(BaseTransformer, ABC):

    def __init__(self, qc: QuantumCircuit, idx: str, tp: TransformationPass):
        super().__init__(qc)

        self._idx: str = idx
        self._tp: TransformationPass = tp

    def transform(self) -> QuantumCircuit:
        logging.info(f"Transforming using {self._idx}")

        pass_manager = PassManager([self._tp])
        tqc = pass_manager.run(self.get_circuit().copy())

        logging.info(f"Completed transforming using {self._idx}")

        return tqc


class Optimize1qGatesComponentTransformer(OptimizationPassComponentTransformer):

    def __init__(self, qc: QuantumCircuit):
        super().__init__(qc, "Optimize1qGatesComponentTransformer", Optimize1qGates(basis=["p", "u"]))

    @staticmethod
    def get_identifier() -> str:
        return "Optimize1qGates"


class Optimize1qGatesDecompositionComponentTransformer(OptimizationPassComponentTransformer):

    def __init__(self, qc: QuantumCircuit):
        super().__init__(qc, "Optimize1qGatesDecompositionComponentTransformer", Optimize1qGatesDecomposition(basis=["p", "u"]))

    @staticmethod
    def get_identifier() -> str:
        return "Optimize1qGatesDecomposition"


class Optimize1qGatesSimpleCommutationComponentTransformer(OptimizationPassComponentTransformer):

    def __init__(self, qc: QuantumCircuit):
        super().__init__(qc, "Optimize1qGatesSimpleCommutationComponentTransformer", Optimize1qGatesSimpleCommutation(
                basis=["p", "u"],
                run_to_completion=True,
            ))

    @staticmethod
    def get_identifier() -> str:
        return "Optimize1qGatesSimpleCommutation"


class CommutativeInverseCancellationComponentTransformer(OptimizationPassComponentTransformer):

    def __init__(self, qc: QuantumCircuit):
        super().__init__(qc, "CommutativeInverseCancellationComponentTransformer", CommutativeInverseCancellation())

    @staticmethod
    def get_identifier() -> str:
        return "CommutativeInverseCancellation"


class OptimizeCliffordsComponentTransformer(OptimizationPassComponentTransformer):

    def __init__(self, qc: QuantumCircuit):
        super().__init__(qc, "OptimizeCliffordsComponentTransformer", OptimizeCliffords())

    @staticmethod
    def get_identifier() -> str:
        return "OptimizeCliffords"


class OptimizeCliffordTComponentTransformer(OptimizationPassComponentTransformer):

    def __init__(self, qc: QuantumCircuit):
        super().__init__(qc, "OptimizeCliffordTComponentTransformer", OptimizeCliffordT())

    @staticmethod
    def get_identifier() -> str:
        return "OptimizeCliffordT"


class Split2QUnitariesComponentTransformer(OptimizationPassComponentTransformer):

    def __init__(self, qc: QuantumCircuit):
        super().__init__(qc, "Split2QUnitariesComponentTransformer", Split2QUnitaries(fidelity=1.0 - 1e-16, split_swap=False))

    @staticmethod
    def get_identifier() -> str:
        return "Split2QUnitariesComponent"


class TwoQubitPeepholeComponentTransformer(OptimizationPassComponentTransformer):

    def __init__(self, qc: QuantumCircuit):
        n = qc.num_qubits
        target = Target(num_qubits=n)

        target.add_instruction(
            UGate(
                Parameter("theta"),
                Parameter("phi"),
                Parameter("lam"),
            ),
            {
                (q,): InstructionProperties(error=0.0)
                for q in range(n)
            },
        )

        target.add_instruction(
            CXGate(),
            {
                (control, target_qubit): InstructionProperties(error=0.0)
                for control in range(n)
                for target_qubit in range(n)
                if control != target_qubit
            },
        )

        super().__init__(qc, "TwoQubitPeepholeComponentTransformer", TwoQubitPeepholeOptimization(target=target, approximation_degree=1.0))

    @staticmethod
    def get_identifier() -> str:
        return "TwoQubitPeepholeOptimization"

    def transform(self) -> QuantumCircuit:
        if self.get_circuit().num_qubits < 2:
            logging.info(
                "TwoQubitPeephole: no two-qubit block possible;"
                "returning circuit unchanged"
            )

            return self.get_circuit()

        return super(TwoQubitPeepholeComponentTransformer, self).transform()


class CommutativeOptimizationComponentTransformer(OptimizationPassComponentTransformer):

    def __init__(self, qc: QuantumCircuit):
        super().__init__(qc, "CommutativeOptimizationComponentTransformer", CommutativeOptimization(approximation_degree=1.0))

    @staticmethod
    def get_identifier() -> str:
        return "CommutativeOptimization"
