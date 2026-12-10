"""Shared CPU inference protocol for the two reference benchmarks."""

from contextlib import contextmanager
import platform
from statistics import median
from time import perf_counter

import torch

DTYPE = torch.float64
WARMUPS = 3
REPEATS = 15


@contextmanager
def single_threaded_cpu():
    threads = torch.get_num_threads()
    torch.set_num_threads(1)
    try:
        yield
    finally:
        torch.set_num_threads(threads)


@torch.no_grad()
def measure_inference(run, batch_size: int):
    for _ in range(WARMUPS):
        run()
    elapsed = []
    for _ in range(REPEATS):
        start = perf_counter()
        result = run()
        elapsed.append(perf_counter() - start)
    return result, median(elapsed) * 1000.0 / batch_size


def benchmark_metadata(batch_size: int) -> dict:
    return {
        "dtype": str(DTYPE).removeprefix("torch."),
        "platform": platform.platform(),
        "torch_intraop_threads": torch.get_num_threads(),
        "inference_batch_size": batch_size,
        "inference_warmups": WARMUPS,
        "inference_repeats": REPEATS,
        "inference_aggregation": "median",
        "inference_grad_mode": "no_grad (local update gradients when required)",
    }
