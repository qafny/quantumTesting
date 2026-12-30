from typing import List
from comparators.base import BaseComparator
from comparators.qucheck import QuCheckPropertiesPairwiseComparator, QuCheckExpectedPropertiesComparator
from comparators.simplestate import SimpleStatePairwiseComparator, SimpleStateExpectedOutputComparator, \
    SimpleStateExpectedStateComparator
from evaluators.base import BaseEvaluator
from evaluators.qet import QETEvaluator, QETRZXEvaluator, QETZREvaluator, QETCliffordEvaluator, QETCliffordTEvaluator
from evaluators.qucheck import QuCheckEvaluator
from evaluators.tsim import TSimEvaluator
from parser.transformers.base import BaseTransformer
from parser.transformers.optimization_passes import Optimize1qGatesComponentTransformer, Optimize1qGatesDecompositionComponentTransformer, \
    Optimize1qGatesSimpleCommutationComponentTransformer, CommutativeInverseCancellationComponentTransformer, \
    OptimizeCliffordsComponentTransformer, OptimizeCliffordTComponentTransformer, Split2QUnitariesComponentTransformer, \
    TwoQubitPeepholeComponentTransformer, CommutativeOptimizationComponentTransformer


def parse_comparator(comparator_id: str) -> type[BaseComparator]:
    if comparator_id == SimpleStatePairwiseComparator.get_identifier():
        return SimpleStatePairwiseComparator
    elif comparator_id == SimpleStateExpectedOutputComparator.get_identifier():
        return SimpleStateExpectedOutputComparator
    elif comparator_id == SimpleStateExpectedStateComparator.get_identifier():
        return SimpleStateExpectedStateComparator
    elif comparator_id == QuCheckPropertiesPairwiseComparator.get_identifier():
        return QuCheckPropertiesPairwiseComparator
    elif comparator_id == QuCheckExpectedPropertiesComparator.get_identifier():
        return QuCheckExpectedPropertiesComparator
    else:
        raise Exception(f"Unknown comparator {comparator_id}")


def parse_evaluators_list(evaluators_list: List[str]) -> List[type[BaseEvaluator]]:
    evals = []

    for evaluator_id in evaluators_list:
        if evaluator_id == QETRZXEvaluator.get_identifier():
            evals.append(QETRZXEvaluator)
        elif evaluator_id == QETZREvaluator.get_identifier():
            evals.append(QETZREvaluator)
        elif evaluator_id == QETCliffordEvaluator.get_identifier():
            evals.append(QETCliffordEvaluator)
        elif evaluator_id == QETCliffordTEvaluator.get_identifier():
            evals.append(QETCliffordTEvaluator)
        elif evaluator_id == TSimEvaluator.get_identifier():
            evals.append(TSimEvaluator)
        elif evaluator_id == QuCheckEvaluator.get_identifier():
            evals.append(QuCheckEvaluator)
        else:
            raise Exception(f"Unknown evaluator {evaluator_id}")

    return evals


def parse_transformers_list(transformers_list: List[str]) -> List[type[BaseTransformer]]:
    trans = []

    for trans_id in transformers_list:
        if trans_id == Optimize1qGatesComponentTransformer.get_identifier():
            trans.append(Optimize1qGatesComponentTransformer)
        elif trans_id == Optimize1qGatesDecompositionComponentTransformer.get_identifier():
            trans.append(Optimize1qGatesDecompositionComponentTransformer)
        elif trans_id == Optimize1qGatesSimpleCommutationComponentTransformer.get_identifier():
            trans.append(Optimize1qGatesSimpleCommutationComponentTransformer)
        elif trans_id == CommutativeInverseCancellationComponentTransformer.get_identifier():
            trans.append(CommutativeInverseCancellationComponentTransformer)
        elif trans_id == OptimizeCliffordsComponentTransformer.get_identifier():
            trans.append(OptimizeCliffordsComponentTransformer)
        elif trans_id == OptimizeCliffordTComponentTransformer.get_identifier():
            trans.append(OptimizeCliffordTComponentTransformer)
        elif trans_id == Split2QUnitariesComponentTransformer.get_identifier():
            trans.append(Split2QUnitariesComponentTransformer)
        elif trans_id == TwoQubitPeepholeComponentTransformer.get_identifier():
            trans.append(TwoQubitPeepholeComponentTransformer)
        elif trans_id == CommutativeOptimizationComponentTransformer.get_identifier():
            trans.append(CommutativeOptimizationComponentTransformer)
        else:
            raise Exception(f"Unknown transformer {trans_id}")

    return trans
