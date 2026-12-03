# Baseline governing assumptions and checks

**Purpose:** numerical development baseline only. No real coastal predictions should be made from it.

## Coordinates and equation

- `x` is alongshore in metres; `y(x,t)` is shoreline offset, **positive seaward**, in metres.
- `D > 0` is a constant active-profile height (m).
- `Q` is idealized alongshore volumetric sediment flux (m³/s), positive toward increasing `x`.
- Conservation: `dy/dt = -(1/D) dQ/dx`.
- Assumed closure: `Q = K sin(2[theta - atan(dy/dx)])`, where `K >= 0` is a transport-scale parameter (m³/s) and `theta` is in radians.

The closure is uncalibrated. It omits wave transformation, breaking, tidal currents, inlet processes, grain-size effects, overwash, dunes, cross-shore exchange, and external sediment sources and sinks.

## Finite-volume update

For uniformly spaced cell-centred ordinates `y[i]`:

```text
Q[0] = Q[N] = 0                              closed boundaries
Q[i] = K*sin(2*(theta-atan((y[i]-y[i-1])/dx)))   interior faces
new_y[i] = y[i] - dt*(Q[i+1]-Q[i])/(D*dx)
```

Discrete active-profile volume `D*dx*sum(y[i])` is conserved because interior face fluxes telescope. Small calculated discrepancies reflect numerical rounding, not observational validation.

At small slopes and `theta=0`, `Q ≈ -2K dy/dx` and the shoreline equation approximates diffusion with coefficient `2K/D` (m²/s). The explicit timestep screening criterion is `dt <= dx²*D/(4K)` for `K>0`. This is not proof of nonlinear convergence for arbitrary forcing.

## Before any Bangladesh application

Document model suitability, transport closure, waves and currents, boundaries, sediment budgets, resolution, source permissions, horizontal/vertical reference systems, uncertainty, calibration intervals and **independent** validation periods. Synthetic tests alone cannot support physical forecasts.
