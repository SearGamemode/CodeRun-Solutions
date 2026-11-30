import sys

# import logging
# from time import perf_counter

# logger = logging.getLogger(__name__)

class Observer:
    """
    Interface for DFS event observers.
    on_edge returns True when DFS should stop.
    """
    def on_enter(self, v: int, parent: int | None) -> None:
        pass

    def on_edge(self, u: int, v: int) -> bool:
        return False

    def on_exit(self, v: int) -> None:
        pass


class CycleDetector(Observer):
    def __init__(self):
        self.active = set()
        self.parents = {}
        self.cycle = None

    def on_enter(self, v: int, parent: int | None) -> None:
        self.active.add(v)
        self.parents[v] = parent

    def on_edge(self, u: int, v: int) -> bool:
        if v not in self.active or v == self.parents[u]:
            return False

        path = [u]
        cur = u

        while cur != v:
            cur = self.parents[cur]
            path.append(cur)

        self.cycle = path[::-1]
        return True

    def on_exit(self, v: int) -> None:
        self.active.remove(v)

    
# Graph Class
class Graph:
    def __init__(self, V: set | list, adj_dict: dict):
        self.V = set(V)
        self.adj_dict = adj_dict

    def get_adj_vertices(self, vertex: int):
        return self.adj_dict[vertex]
    
    def dfs(self, start: int, observer: Observer|None = None): 
        '''
        Iterative Depth-First Search.
        Time: O(|V| + |E|)
        Mem: O(|V|)
        '''
        visited: set = {start}
        stack: list = [(start, iter(self.get_adj_vertices(start)))]

        if observer is not None:
            observer.on_enter(start, None)

        while stack:
            u, neighbours = stack[-1]

            try:
                v = next(neighbours)
            except StopIteration:
                stack.pop()
                if observer is not None:
                    observer.on_exit(u)
                continue 

            if observer is not None:
                should_stop = observer.on_edge(u, v)

                if should_stop:
                    # Unwind the active DFS path.
                    while stack:
                        node, _ = stack.pop()
                        observer.on_exit(node)

                    return visited

            if v in visited:
                continue
            visited.add(v)

            if observer is not None:
                observer.on_enter(v, u)

            stack.append((v, iter(self.get_adj_vertices(v))))

        return visited 
    
    def cycle_searcher(self) -> list|None:
        '''Returns the first available loop'''
        visited_global = set()

        for v in self.V:
            if v in visited_global:
                continue 

            detector = CycleDetector()
            visited = self.dfs(v, observer=detector)

            if detector.cycle is not None:
                return detector.cycle
            
            visited_global.update(visited)

        return None

def main():
    #======================= Algo Initialization =======================
    # Read size of graph
    read = sys.stdin.buffer.readline

    N = int(read())

    V = set(range(1, N + 1))
    AdjM = {v: set() for v in V}

    for u in range(1, N + 1):
        row = map(int, read().split())

        for v, e in enumerate(row, 1):
            if e:
                AdjM[u].add(v)

    graph = Graph(V=V, adj_dict=AdjM)

    #=========================== Algo Start ============================
    # search list
    # start = perf_counter()
    cycle_list = graph.cycle_searcher()

    # elapsed = perf_counter() - start

    # logger.info(
    #     "Cycle search: V=%d, E=%d, elapsed=%.6f sec",
    #     len(graph.V),
    #     sum(map(len, graph.adj_dict.values())) // 2,
    #     elapsed
    # )
    #========================== Print Results ==========================
    # Print Search Results
    if cycle_list:
        print("YES")
        print(len(cycle_list))
        print(*cycle_list)
    else:
        print("NO")


if __name__ == '__main__':
    # logging.basicConfig(
    #     level=logging.INFO,
    #     format="%(asctime)s [%(levelname)s] %(message)s",
    #     stream=sys.stderr
    # )
    main()