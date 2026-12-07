"""Common paired CCT calculation and bootstrap interval."""

import numpy as np


def cct_improvement(variant, baseline):
    return 100 * (1 - variant / baseline)


def median_bootstrap_interval(improvements, draws):
    distribution = np.median(np.asarray(improvements)[draws], axis=1)
    return np.percentile(distribution, [2.5, 97.5])
