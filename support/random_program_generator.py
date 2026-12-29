import argparse
import json
import os
from pathlib import Path
from qiskit import qpy
from evaluators.basis import GateSetBasis, RZXGatesetBasis, ZRGateSetBasis, CliffordGateSetBasis, CliffordTGateSetBasis
from generators.programs import RandomProgramGenerator
from qetast.printers import QuantumCircuitPrinter


def parser_generator():
    parser = argparse.ArgumentParser(description="QET: Random Program Generator")
    parser.add_argument("--N", type=int, default=10, help="Number of programs to generate")
    parser.add_argument("--output_dir", type=str, default="benchmarks/scaling", help="Path to the Output Folder")
    parser.add_argument("--basis", type=str, choices = [RZXGatesetBasis.get_identifier(), ZRGateSetBasis.get_identifier(), CliffordGateSetBasis.get_identifier(), CliffordGateSetBasis.get_identifier()], default=RZXGatesetBasis.get_identifier(), help="The basis gateset identifier")
    parser.add_argument("--M", default=16, type=int, help="Number of qubits")
    parser.add_argument("--G", type=int, default=100, help="Number of gates")
    return parser.parse_args()


def get_basis_from_identifier(identifier: str):
    if identifier == RZXGatesetBasis.get_identifier():
        return RZXGatesetBasis()
    elif identifier == ZRGateSetBasis.get_identifier():
        return ZRGateSetBasis()
    elif identifier == CliffordGateSetBasis.get_identifier():
        return CliffordGateSetBasis()
    elif identifier == CliffordTGateSetBasis.get_identifier():
        return CliffordTGateSetBasis()

    return None

def generate_random_programs(programs_count: int, basis_gateset: GateSetBasis, qubits_count: int, gates_count: int, output_dir: str):
    generator = RandomProgramGenerator(basis_gateset, qubits_count, gates_count)
    asts = generator.generate(programs_count)

    config = {
        "type": ""
    }

    print(f"Starting generating {programs_count} programs.")
    for idx, ast in enumerate(asts):
        print(f"Starting generating program: {idx + 1}")
        printer = QuantumCircuitPrinter()
        printer.visitRoot(ast)

        qc_ast = printer.qc

        outs_qpy_file_path = f"{output_dir}/{idx + 1}.qpy"
        if not os.path.exists(outs_qpy_file_path):
            os.makedirs(Path(outs_qpy_file_path).parent, exist_ok=True)

        with open(outs_qpy_file_path, "wb") as f:
            qpy.dump(qc_ast, f)

        outs_diag_file_path = f"{output_dir}/{idx + 1}.png"
        qc_ast.draw(output="latex", filename=outs_diag_file_path)
        print(f"Finished generating program: {idx + 1}")

    print(f"Generated {programs_count} programs. Stored in: {output_dir}")


if __name__ == "__main__":
    args = parser_generator()

    basis_gateset = get_basis_from_identifier(args.basis)
    generate_random_programs(args.N, basis_gateset, args.M, args.G, args.output_dir)

