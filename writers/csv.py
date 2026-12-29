from typing import Dict, List, Any
from writers.base import BaseWriter
from pathlib import Path
import csv


class ComparatorOutputCSVWriter(BaseWriter):

    def __init__(self, base_path: str, benchmark_path: str, run_id: str):
        super(ComparatorOutputCSVWriter, self).__init__(base_path, benchmark_path, run_id)

    @staticmethod
    def _union_fieldnames(data: Dict) -> List[str]:
        fieldnames: List[str] = []
        seen = set()
        for row in data:
            for k in row.keys():
                if k not in seen:
                    seen.add(k)
                    fieldnames.append(k)
        return fieldnames

    def write_data_to_file(self, csv_path: Path, data: List[Dict]) -> None:
        fieldnames = self._union_fieldnames(data)
        with open(csv_path, "w", newline="") as csvfile:
            writer = csv.DictWriter(
                csvfile,
                fieldnames=fieldnames,
                extrasaction="ignore",
                restval="",
            )
            writer.writeheader()
            writer.writerows(data)

    def write_circuit(self, circuit_id: str, data: List[Dict]) -> str:
        benchmark_name = Path(self.get_run_path()).name
        circuit_path = Path(f"{self.get_base_path()}/{benchmark_name}/{circuit_id}")
        circuit_path.mkdir(parents=True, exist_ok=True)
        csv_path = circuit_path / "results.csv"
        self.write_data_to_file(csv_path, data)
        return str(csv_path)

    def write(self, comparator_outputs: Dict[str, List[Dict]]):
        for circuit_id, rows in comparator_outputs.items():
            self.write_circuit(circuit_id, rows)