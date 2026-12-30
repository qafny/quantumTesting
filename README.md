# QET: Quantum Effective Testing

## Adding a Benchmark Program

QET performs differential testing on different target platforms for quantum programs. In this regard, the quantum programs provided as input for QET must be defined as benchmarks. Refer to the `benchmarks/` directory for the current collection of benchmark programs.

The following instructions explain how to add a new benchmark program to QET.

### Step 1: Create a Benchmark Directory

Create a new directory with an appropriate name inside the `benchmarks/` directory. While benchmarks can be stored elsewhere, it is strongly recommended that benchmark programs intended to be part of the standard QET benchmark suite be organized under the `benchmarks/` directory.

### Step 2: Create the Configuration File

Create a file named `.config.json` inside the benchmark directory. The filename must match exactly, including the leading dot (`.`).

### Step 3: Define the Benchmark

Define the benchmark in the `.config.json` file according to the type of benchmark being added.

#### Library-Based Benchmarks

If the benchmark is based on a Qiskit library circuit or a community circuit, use the following configuration template with `"type": "library"`:

```json
{
  "type": "library",
  "description": "benchmark_description",
  "circuits": {
    "circuit_1": {
      "class_name": "circuit_class_name",
      "module": "circuit_package_name",
      "kwargs": {
        "kwarg_1": "kwarg_value_1",
         ...
      },
      "inputs": {
        "type": "input_generator_type",
        "class_name": "input_generator_class_name",
        "module": "input_generator_package_name",
        "kwargs": {
          "kwarg_1": "kwarg_value_1",
           ...
        }
      }
    },
    "circuit_2": ...
  }
}
```

#### Custom Qiskit Benchmarks

If the benchmark is implemented as a custom Qiskit program, use the following configuration template with `"type": "custom"`:

```json
{
  "type": "custom",
  "description": "benchmark_description",
  "circuits": {
    "circuit_1": {
      "circuit_file": "circuit_file_name.py",
      "circuit_name": "circuit_variable_identifier",
      "inputs": {
        "type": "input_generator_type",
        "class_name": "input_generator_class_name",
        "module": "input_generator_package_name",
        "kwargs": {
          "kwarg_1": "kwarg_value_1",
           ...
        }
      }
    },
    "circuit_2": ...
  }
}
```

### Input Generation

In the configurations above, inputs to the programs may be generated using either a built-in input generator or a custom input-generation script.

#### Using a Built-In Input Generator

If you intend to use an input generator provided by QET (see the `generators.input` module), use the following configuration with `"type": "generator"`:

```json
{
  ...
  "inputs": {
    "type": "generator",
    "class_name": "input_generator_class_name",
    "module": "input_generator_package_name",
    "kwargs": {
      "kwarg_1": "kwarg_value_1",
       ...
    }
  },
  ...
}
```

#### Using a JSON File as Input

If you intend to use a JSON file as an input (check below for the file format), use the following configuration with `"type": "json"`:

```json
{
  ...
  "inputs": {
    "type": "json",
    "inputs_file": "input_json_file_name"
  },
  ...
}
```

#### Using a Custom Input Generator

If you intend to implement a custom input-generation strategy, use the following configuration with `"type": "custom"`. The referenced file must be located in the same directory as the `.config.json` file.

```json
{
  ...
  "inputs": {
    "type": "custom",
    "inputs_file": "input_generator_file_name.py",
    "inputs_name": "input_generator_variable_identifier"
  },
  ...
}
```

The JSON file is expected to be in the following format.

```json
[
  {
    "0": true/false,
    "1": true/false,
    ...
    "n": true/false
  },
  ...
]
```

The file should be a list of dictionaries. Each dictionary represents an instance of input. `n` is the number of input qubits to the circuit. Hence, each dictionary is expected to contain `n` key-value pairs representing initial qubit id-qubit value pairs.

### Expected Output Generation

Some comparators require the expected outputs corresponding to the generated inputs in order to evaluate correctness. In such cases, you must also provide an outputs configuration. The outputs configuration is defined in the same manner as the inputs configuration. In most cases, the configuration structure is identical, with the property name inputs replaced by outputs. For example, the following configuration defines expected outputs using a JSON-based output generator:

```json
  ...
  "outputs": {
    "type": "json",
    "outputs_file": "file_name.json"
  },
  ...
```

Currently, the following comparators require expected outputs:
- `qsio` (Simple Output-Expected Output Comparator): Used for comparing the program output against the expected output

### Testers

Some comparators, such as those based on QuCheck, perform property-based testing on quantum circuits. To enable QET to support such testing, the `BaseTester` (`testers.base.BaseTester`) class should be implemented. Refer to the class documentation for implementation details.
It is recommended to test a single aspect using a dedicated tester class. Once implemented, store the files in the same directory as your benchmark (benchmark configuration).

For any circuit in the benchmark, add the testers using the following format.

```json
  ...
  "testers": {
    "file": "tester_file_name.py",
    "class": "MyTesterName"
  },
  ...
```

Currently, the following comparators require testers:
- `qcio` (QuCheck's Expected Properties Comparator): Used for comparing a benchmark circuit's properties against expected values

## Setup and Run QET

It is highly recommended to use PyCharm to set up the project, as it automates many of the steps described below.

**Recommended Python Version:** Python 3.14

QET may or may not work with earlier Python versions.

### 1. Create a Virtual Environment

It is recommended to create a virtual environment for the project. Refer to the official Python documentation for instructions on creating, activating, and deactivating virtual environments:

https://docs.python.org/3/library/venv.html

### 2. Install Dependencies

After creating and activating the virtual environment, install the required dependencies. For the complete list of dependencies, refer to `requirements.txt`.

Run the following command:

```bash
pip install -r requirements.txt
```

### 3. Run QET

The main entry point for QET is `qet.py`.

To run QET, select or define a benchmark and execute:

```bash
python qet.py --bench_path=benchmarks/arithmetic --comp=spa --out=.outputs --evals qet tsim
```

## Parameter Definitions

- `mode`: Mode of evaluation. Defaults to `io`. Required.
  - `io`: Evaluates pure input circuits against input data. No transformations are applied on the input circuits. Typically used to compare the outputs between different circuits. **Ignores any transformers provided through the `trans` parameter.**
  - `transformer`: Evaluates a transformed input circuit against input data. One or more selected transformations are applied to the input circuits. Typically used to compare a reference output against the outputs of the transformed input circuits. **Important: If chosen, `trans` parameter must be set. Only 1 evaluator can be provided through the `evals` parameter in this mode. No tags are accepted through `tags` parameter.**
- `bench_path`: Path to the benchmark directory. This directory must contain a `.config.json` file.
- `tags`: List of tags to use. See the end of this section for documentation.
- `evals`: List of evaluators to use. Following options are available. Include `qet` for `QETSimulator` and `tsim` for QuEra's TSim Sampler. By default, both evaluators are used.
  - `qet-rzx`: `QETSimulator` with RZX Basis
  - `qet-zr`: `QETSimulator` with ZR Basis
  - `qet-clifford`: `QETSimulator` with Clifford Basis
  - `qet-clifford-t`: `QETSimulator` with Clifford-T Basis
  - `tsim`: QuEra's TSim Sampler
  - `qchk`: QuCheck Evaluator
- `trans`: Transformers to be used. Applied to the input circuits before any simulations.
- `comp`: Comparator used for result comparison. The default comparator is `spa` (`Simple Pairwise Comparator`). Following options are available.
  - `spa`: For pairwise comparison of final states 
  - `sio`: For expected vs. final **output** comparison
  - `sis`: For reference vs. final **state** comparison (A state is a quantum state whereas the output is a measured outcome of a quantum state)
  - `qcp`: For pairwise comparison (between different evaluators) of QuCheck's PBT.
  - `qcio`: For QuCheck's PBT w.r.t. an expected value of a property.
- `opt_level`: The optimization level to use for Qiskit Transpilation. Defaults to 0 (no optimization). Supports levels 0, 1, 2.
- `out`: Output directory. The default value is `.output`. Ensure that this directory is excluded from version control.
- `log`: Logging level. The default value is `logging.DEBUG`.

### Tags

These tags can be included in the `tags` parameter above to define some of the global properties.

- `parse_rph`: Eliminates the prefixed Hadamard gates (at the beginning of the circuit) during parsing.
- `parse_rsh`: Eliminates the suffixed Hadamard gates (at the end of the circuit) during parsing.
- `parse_rm`: Eliminates the measurement gates in the circuit during parsing.

## Important Notes

If you use PyCharm, the virtual environment setup and dependency installation steps are largely automated.

Instead of running QET from the command line, you can create a Run Configuration with:

- The working directory set to the repository root.
- The desired command-line arguments specified in the configuration.

This approach is often more convenient during development and debugging.