from support.program_generator.generators.random_circuit_generator import generate_random_programs
from support.compiler_testing.config.basis_sets import BASIS_SET_1
from compiler_testing.runners.transpiler_test_runner import run_transpiler_tests


def main():
    programs = generate_random_programs(
        num_qubits=4,
        num_gates=6,
        generation_gates=["mcx"],
        n_samples=1,
        seed=42,
    )
    print(programs[0].circuit)

    results = run_transpiler_tests(
        programs=programs,
        basis_sets=[BASIS_SET_1],
        print_each=True,
    )

    # print_summary(results)

if __name__ == "__main__":
    main()