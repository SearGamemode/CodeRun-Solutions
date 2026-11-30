import sys
import numpy

def main():
    n = int(input())

    A = numpy.array([
        list(map(float, input().split()))
        for _ in range(n)
    ])

    B = numpy.array([
        list(map(float, input().split()))
        for _ in range(n)
    ])

    I = numpy.eye(n)
    Z = numpy.zeros((n, n))

    C = numpy.block([
        [Z,  I],
        [-B, -A]
    ])

    eigenvalues = numpy.linalg.eigvals(C)

    real_roots = eigenvalues[
        numpy.abs(eigenvalues.imag) < 1e-7 * (1 + numpy.abs(eigenvalues.real))
    ].real

    answer = numpy.min(real_roots)

    print(round(float(answer), 4))

if __name__ == '__main__':
    main()
