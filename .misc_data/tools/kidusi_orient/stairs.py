"""The ground along the harbour stairs (coordinates of the finished, mirrored island: X = 192 - x).

In vanilla the steps and railings already dip into the cliff on their uphill side. shape() cuts the ground down along them,
it never raises it. Lines: X, Z, height of the ground, taken from the kit pieces (bottom of the steps and of the railing).
"""
import numpy as np

S = 192
RAIL = 0.45                                 # rise from the middle of the steps to the railing, 0.5 beside it and a little higher
SLOPE = 1.5                                 # of the cut beside the stairs
# half width, points; the railing in the middle line has no rise
LINES = [
    (1.05, [(60.38, 78.30, 0.61), (60.61, 78.50, 0.86), (60.93, 78.65, 1.08), (61.22, 78.73, 1.33), (61.53, 78.79, 1.58), (61.89, 78.81, 1.80),
            (62.22, 78.78, 2.05), (62.53, 78.71, 2.30), (62.86, 78.59, 2.52), (63.20, 78.40, 2.78)]),
    (0.55, [(63.07, 77.98, 2.78), (63.68, 77.72, 2.80), (64.21, 77.32, 2.80), (64.73, 76.87, 2.80), (65.31, 76.49, 2.85), (65.85, 76.15, 2.86),
            (66.42, 75.94, 2.86), (67.04, 75.98, 2.86), (67.62, 76.31, 2.86)]),
    (1.05, [(66.95, 76.60, 2.84), (67.34, 76.73, 2.84), (67.59, 77.01, 2.90), (67.82, 77.25, 3.14), (68.06, 77.52, 3.38), (68.29, 77.80, 3.63),
            (68.46, 78.06, 3.88), (68.67, 78.36, 4.12), (68.83, 78.66, 4.37), (68.95, 78.99, 4.61), (69.05, 79.29, 4.85)]),
]


def shape(N, x, z):
    """new heights, share of new ground (unmirrored grids)"""
    X, M = S - x, N.copy()
    for w, pts in LINES:
        best, top = np.full(N.shape, 99.0), np.zeros(N.shape)
        for (a, b, h), (c, d, k) in zip(pts, pts[1:]):
            t = np.clip(((X - a) * (c - a) + (z - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2), 0, 1)
            r = np.hypot(X - a - t * (c - a), z - b - t * (d - b))
            top = np.where(r < best, h + t * (k - h), top)
            best = np.minimum(r, best)
        M = np.minimum(M, np.where(best < 3, top + (RAIL * np.minimum(best, 0.5) if w > 0.6 else 0) + SLOPE * np.maximum(best - w, 0), 99))
    return M, np.clip((N - M) / 0.08, 0, 1)
