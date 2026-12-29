from abc import ABC, abstractmethod
from qiskit import QuantumCircuit


class BaseTransformer(ABC):

    def __init__(self, qc: QuantumCircuit):
        self._qc: QuantumCircuit = qc

    @staticmethod
    @abstractmethod
    def get_identifier() -> str:
        pass

    def get_circuit(self) -> QuantumCircuit:
        return self._qc

    @abstractmethod
    def transform(self) -> QuantumCircuit:
        pass
