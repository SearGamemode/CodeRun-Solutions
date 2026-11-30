import sys 

class Field:
    def __init__(self, N: int, M: int, value: int|float):
        self.matrix = []
        self.N = N
        self.M = M
        for _ in range(N):
            self.matrix.append([value]*M)
    def __getitem__(self, key: tuple[int, int]):
        i, j = key
        return self.matrix[i][j]
    def __setitem__(self, key: tuple[int, int], value: int|float):
        i, j = key
        self.matrix[i][j] = value

def rules(field: Field, v: tuple[int, int]): 
    (i, j) = v
    return [(i + di, j + dj) for di, dj in MOVES if 0 <= i + di < field.N and 0 <= j + dj < field.M]

def BFS_optimizer(field: Field, root: tuple) -> Field:
    queue = [(root, 0)]
    founded_vertices = set()
    founded_vertices.add(root)
    for (vertice, level)  in queue: # в цикле пройдём максимум: |V|
        field[vertice] = level
        accessable_vertices = rules(field, vertice)
        queue.extend([(accessable_vertice, level+1) for accessable_vertice in accessable_vertices 
                      if accessable_vertice not in founded_vertices])
        founded_vertices |= set(accessable_vertices)
    return field

INF = float('inf')
MOVES = [
    (2, 1), (2, -1),
    (-2, 1), (-2, -1),
    (1, 2), (1, -2),
    (-1, 2), (-1, -2)
]

def main():
    read = sys.stdin.buffer.readline
    
    N, M, S, T, Q = tuple(map(int, read().split()))
    Q_list = []
    for q in range(Q):
        Q_list.append(tuple(map(int, read().split()))) 

    root = (S-1, T-1)
    # правила движения блох по полю, правило позволяющее найти достижиме клетки из the клетки
    field = Field(N, M, INF) # инит +infinity

    optimized_field = BFS_optimizer(field, root)

    result = sum(optimized_field[(q[0] - 1, q[1] - 1)] for q in Q_list)

    if result == INF:
        print(-1)
    else:
        print(result)


if __name__ == '__main__':
    main()