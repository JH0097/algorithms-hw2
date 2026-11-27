from .hash_table import TableBase, horner


class ProbingTable(TableBase):
    def path(self, key):
        start = horner(key, self.capacity)
        for offset in range(self.capacity):
            index = (start + offset) % self.capacity
            yield index
            pair = self.slots[index]
            if pair is None or pair[0] == key:
                return

    def items(self):
        for pair in self.slots:
            if pair is not None:
                yield pair

    def find(self, key):
        for count, index in enumerate(self.path(key), 1):
            pair = self.slots[index]
            if pair is not None and pair[0] == key:
                return pair[1], count
        return None, count

    def put(self, key, value):
        for index in self.path(key):
            pair = self.slots[index]
            if pair is None:
                break
            if pair[0] == key:
                self.slots[index] = (key, value)
                return
        if self.grow_if_needed():
            self.put(key, value)
            return
        if self.slots[index] is not None:
            raise OverflowError("table is full")
        self.slots[index] = (key, value)
        self.size += 1
