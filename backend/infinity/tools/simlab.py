from .registry import tool
import random, statistics

@tool(name="simulate.what_if", description="Run a simple Monte Carlo what-if simulation.")
def simulate(args: dict):
    trials = int(args.get("trials", 1000))
    p = float(args.get("p", 0.5))  # success probability
    xs = [1 if random.random()<p else 0 for _ in range(trials)]
    mean = statistics.mean(xs)
    return {"trials": trials, "p_input": p, "mean": mean}
