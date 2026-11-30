from collections import deque
import sys

def main():
    N, K = map(int, input().split())
    ls = list(map(int, input().split()))

    q = deque()
    result = []

    for i in range(N):
        while q and ls[q[-1]] > ls[i]:
            q.pop()
        q.append(i)

        if q[0] <= i - K:
            q.popleft()

        if i >= K - 1:
            result.append(ls[q[0]])

    for r in result:
        print(r)

if __name__ == '__main__':
    main()
