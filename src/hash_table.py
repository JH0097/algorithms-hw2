from dataclasses import dataclass
from typing import Optional


def horner(key, capacity):
    value = 0
    for char in key:
        value = (31 * value + ord(char)) % capacity
    return value


class TableBase:
    def __init__(self, capacity=16, max_load=0.75):
        if capacity < 1 or (max_load is not None and not 0 < max_load <= 1):
            raise ValueError("invalid capacity or growth threshold")
        self.slots = [None] * capacity
        self.max_load = max_load
        self.size = 0

    @property
    def capacity(self):
        return len(self.slots)

    @property
    def load_factor(self):
        return self.size / self.capacity

    def __len__(self):
        return self.size

    def get(self, key):
        return self.find(key)[0]

    def __contains__(self, key):
        return self.get(key) is not None

    def grow_if_needed(self):
        if self.max_load is None or self.size + 1 <= self.capacity * self.max_load:
            return False
        entries = list(self.items())
        self.slots = [None] * (2 * self.capacity)
        self.size = 0
        for key, value in entries:
            self.put(key, value)
        return True


@dataclass
class Node:
    key: str
    value: str
    next: Optional["Node"] = None


class HashTable(TableBase):
    def bucket(self, index):
        node = self.slots[index]
        while node is not None:
            yield node
            node = node.next

    def items(self):
        for index in range(self.capacity):
            for node in self.bucket(index):
                yield node.key, node.value

    def find(self, key):
        comparisons = 0
        for node in self.bucket(horner(key, self.capacity)):
            comparisons += 1
            if node.key == key:
                return node.value, comparisons
        return None, comparisons

    def put(self, key, value):
        index = horner(key, self.capacity)
        for node in self.bucket(index):
            if node.key == key:
                node.value = value
                return
        if self.grow_if_needed():
            index = horner(key, self.capacity)
        self.slots[index] = Node(key, value, self.slots[index])
        self.size += 1
