import math
import random
from abc import ABC, abstractmethod
from typing import List
from qiskit.circuit.library import XGate, RZGate, CXGate, CRZGate, CCXGate, HGate, SGate
from evaluators.basis import GateSetBasis
from qetast.nodes import QXRoot, QXProgram, QXX, QXRZ, QXCU, QXConstant, QXH, QXQubit


class BaseProgramGenerator(ABC):

    def __init__(self, gateset: GateSetBasis, qubits_count: int, gates_count: int):
        self._gateset = gateset
        self._qubits_count = qubits_count
        self._gates_count = gates_count

    @staticmethod
    @abstractmethod
    def get_identifier() -> str:
        pass

    def get_gateset(self) -> GateSetBasis:
        return self._gateset

    def get_qubits_count(self) -> int:
        return self._qubits_count

    def get_gates_count(self) -> int:
        return self._gates_count

    @abstractmethod
    def generate(self, count: int) -> List[QXRoot]:
        pass


class RandomProgramGenerator(BaseProgramGenerator):

    def __init__(self, gateset: GateSetBasis, qubits_count: int, gates_count: int):
        super(RandomProgramGenerator, self).__init__(gateset, qubits_count, gates_count)

    def get_identifier(self) -> str:
        return "rpg"

    def get_random_qubit_idx(self, excl = []) -> int:
        x_qubit_idx = random.randint(0, self.get_qubits_count() - 1)
        while x_qubit_idx in excl:
            x_qubit_idx = random.randint(0, self.get_qubits_count() - 1)

        return x_qubit_idx

    def _generate_gate(self):
        qubit_idx = self.get_random_qubit_idx()
        qiskit_gate, _ = random.choice(self.get_gateset().get_gate_set())

        # Create the gate instance and instantiate it. If required, go to basis definition and write a way to instantiate things
        while True:
            if isinstance(qiskit_gate, XGate):
                return QXX(str(qubit_idx))
            elif isinstance(qiskit_gate, RZGate):
                phase = random.uniform(0, 2 * math.pi)
                return QXRZ(str(qubit_idx), QXConstant(phase))
            elif isinstance(qiskit_gate, CXGate):
                x_qubit_idx = self.get_random_qubit_idx(excl = [qubit_idx])
                return QXCU(str(qubit_idx), QXProgram([
                    QXX(str(x_qubit_idx)),
                ]))
            elif isinstance(qiskit_gate, CRZGate):
                x_qubit_idx = self.get_random_qubit_idx(excl = [qubit_idx])
                phase = random.uniform(0, 2 * math.pi)
                return QXCU(str(qubit_idx), QXProgram([
                    QXRZ(str(x_qubit_idx), QXConstant(phase)),
                ]))
            elif isinstance(qiskit_gate, CCXGate):
                c_qubit_idx = self.get_random_qubit_idx(excl = [qubit_idx])
                x_qubit_idx = self.get_random_qubit_idx(excl = [qubit_idx, c_qubit_idx])
                return QXCU(str(qubit_idx), QXProgram([
                    QXCU(str(c_qubit_idx), QXProgram([
                        QXX(str(x_qubit_idx)),
                    ])),
                ]))
            elif isinstance(qiskit_gate, HGate):
                return QXH(str(qubit_idx))
            elif isinstance(qiskit_gate, SGate):
                return [QXRZ(str(qubit_idx), QXConstant(math.pi / 2))]
            elif qiskit_gate.name == "ccrz":
                c_qubit_idx = self.get_random_qubit_idx(excl=[qubit_idx])
                x_qubit_idx = self.get_random_qubit_idx(excl=[qubit_idx, c_qubit_idx])
                phase = random.uniform(0, 2 * math.pi)
                return QXCU(str(qubit_idx), QXProgram([
                    QXCU(str(c_qubit_idx), QXProgram([
                        QXRZ(str(x_qubit_idx), QXConstant(phase)),
                    ]))
                ]))

            # For any other cases, simply continue until it is not.

    def _generate_program(self):
        gates = []

        for _ in range(self.get_gates_count()):
            gates.append(self._generate_gate())

        return QXProgram(gates)

    def generate(self, count: int) -> List[QXRoot]:
        roots = []

        for _ in range(count):
            program = self._generate_program()
            qubits = [QXQubit(str(qubit_idx)) for qubit_idx in range(self.get_qubits_count())]
            global_phase = 0.0

            roots.append(QXRoot(program, qubits, global_phase))

        return roots
