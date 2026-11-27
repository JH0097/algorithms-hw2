from .probe_experiment import measure, save
from src.hash_table import HashTable
from src.probing_table import ProbingTable


if __name__ == "__main__":
    loads = [i/10 for i in range(1, 10)]
    results = measure(loads, [HashTable, ProbingTable])
    save(results, "comparison", ["Chain hit", "Chain miss", "Probe hit", "Probe miss"])
