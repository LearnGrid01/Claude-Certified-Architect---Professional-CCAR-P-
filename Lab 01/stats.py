import math
def wilson(successes, n, z=1.96):
    """95% Wilson score interval for a pass rate."""
    if n == 0: return (0.0, 1.0)
    p = successes / n; d = 1 + z**2 / n
    centre = (p + z**2 / (2*n)) / d
    half = z * math.sqrt(p*(1-p)/n + z**2/(4*n**2)) / d
    return (centre - half, centre + half)
