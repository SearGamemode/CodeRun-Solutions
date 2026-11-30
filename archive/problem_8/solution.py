import sys

# Matrices Adjacency Class
class Graph():
    def __init__(self, V, E):
        self.E = E
        self.V = V
        self.adj_list = {v: set() for v in self.V}
        for u, v in E:
            self.adj_list[u].add(v)
            self.adj_list[v].add(u)

    def get_adj_vertices(self, vertex):
        return self.adj_list[vertex]

# Depth-First Search
def dfs(graph, u, visited, component):
    stack = [u]
    while stack: # Apply stack metthod because of python recursion limits
        u = stack.pop()
        if u in visited:
            continue
        visited.add(u)
        component.append(u)
        for v in graph.get_adj_vertices(u):
            if v not in visited:
                stack.append(v)

def main():
    N, M = tuple(map(int, input().split())) # Read the number of Verticles and Edges
    E, V = [], set(range(1, N+1))

    for _ in range(M): # Read Edges
        E.append(tuple(map(int, input().split())))

    graph = Graph(V, E)
    visited = set()    # List of visited verticles 
    Components = []    # List of adjacency component
    for u in graph.V:
        component = []
        dfs(graph, u, visited, component)
        if component:
            Components.append(component)
    print(len(Components))
    for component in Components:
        print(len(component))
        component.sort()
        for u in component:
            print(u, end=" ")


if __name__ == '__main__':
    main()