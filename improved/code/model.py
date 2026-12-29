"""Digital-worker growth model of section 2.2 and Appendix D (Erdil and Besiroglu, arXiv:2309.11690).

Y = A L^a K^(1-a); dL/dt = s f Y / c; dK/dt = s (1-f) Y; depreciation set to zero (the paper's simplification).
"""
import math


def solve_A(Y, L, K, a):
    """Total factor productivity from 2019 values (Appendix D, calibration equation)."""
    return Y / (L ** a * K ** (1 - a))


def balanced_growth(A, s, c, a, f):
    """Growth of Y on the balanced path L/K = f / ((1-f) c), from equation 20 with depreciation zero."""
    k_over_l = (1 - f) * c / f
    return A * s * (a * k_over_l ** (1 - a) * f / c + (1 - a) * k_over_l ** (-a) * (1 - f))


def B_factor(a):
    """a^a (1-a)^(1-a): the bracket of equation 22 at f = a."""
    return a ** a * (1 - a) ** (1 - a)


def best_f(A, s, c, a, n=200000):
    """Share of investment in AI that maximises balanced growth, by a grid search on (0, 1)."""
    best = max(range(1, n), key=lambda i: balanced_growth(A, s, c, a, i / n))
    return best / n


def coefficient(A, a, g_min, B=None):
    """C in c <= s^(1/a) * C: the cost bound per worker at s = 1."""
    B = B_factor(a) if B is None else B
    return (A * B / g_min) ** (1 / a)


def s_threshold(A, a, g_min, c, B=None):
    """Smallest saving rate that gives growth g_min at AI worker cost c."""
    B = B_factor(a) if B is None else B
    return g_min * c ** a / (A * B)


def simulate_growth(A, s, c, a, f, L0, K0, years=150.0, dt=0.01):
    """Integrate the two equations (in logs, RK4) and return the growth rate of Y over the last year."""
    def rhs(x):
        lnL, lnK = x
        L, K = math.exp(lnL), math.exp(lnK)
        Y = A * L ** a * K ** (1 - a)
        return (s * f * Y / (c * L), s * (1 - f) * Y / K)

    x = (math.log(L0), math.log(K0))
    lnY = []
    steps = int(round(years / dt))
    for i in range(steps):
        k1 = rhs(x)
        k2 = rhs((x[0] + dt / 2 * k1[0], x[1] + dt / 2 * k1[1]))
        k3 = rhs((x[0] + dt / 2 * k2[0], x[1] + dt / 2 * k2[1]))
        k4 = rhs((x[0] + dt * k3[0], x[1] + dt * k3[1]))
        x = (x[0] + dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
             x[1] + dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]))
        lnY.append(math.log(A) + a * x[0] + (1 - a) * x[1])
    per_year = int(round(1 / dt))
    return lnY[-1] - lnY[-1 - per_year]
