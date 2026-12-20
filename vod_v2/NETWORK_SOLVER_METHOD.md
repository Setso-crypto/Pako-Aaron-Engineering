# Multi-branch ventilation network solver

## Scope

This milestone adds a steady-state network calculation. Junctions are nodes;
airways are branches. Unknown junction pressures are solved so algebraic
airflow balance is satisfied at every non-boundary node.

## Governing equations

For a branch oriented from node a to node b:

`Δp = p_a - p_b + Δp_fan`

`Δp = R Q |Q|`

`Q = sign(Δp) sqrt(|Δp| / R)`

Pressure is in Pa, airflow in m³/s, and resistance in Pa·s²/m⁶. The optional
fan pressure rise is a constant pressure source, not a measured fan curve.
At every unknown-pressure junction, the signed sum of branch flows is zero.
Fixed-pressure nodes represent model boundaries.

The implementation uses a finite-difference Jacobian, Newton updates,
partial-pivoting Gaussian elimination and backtracking.

## Example

```python
from ventilation_network import Airway, NetworkNode, solve_network

nodes = [
    NetworkNode("intake", fixed_pressure_pa=100.0),
    NetworkNode("junction"),
    NetworkNode("return", fixed_pressure_pa=0.0),
]
airways = [
    Airway("inlet", "intake", "junction", 100.0),
    Airway("outlet", "junction", "return", 300.0),
]
result = solve_network(nodes, airways)
print(result["node_pressures_pa"])
print(result["airways"])
```

Positive flow follows the declared start-to-end orientation; negative flow
means the calculated direction is reversed. Optional minimum airflow is
reported as a pass/fail indicator only; it is not enforced.

## Verification and limitations

Tests cover single, series, parallel and split/recombine networks, mass
conservation, constant-pressure fan boost, reverse flow and invalid inputs.
These are code-verification tests, not field validation.

Assumptions: steady-state incompressible airflow, fixed quadratic airway
resistance, fixed-pressure boundaries and constant fan pressure rise. The
solver does not yet couple measured fan curves, model density/temperature,
gas/dust, heat, leakage evolution, transient blasting, controls or statutory
airflow requirements. It is not a mine design or safety system.

Next: couple measured fan pressure-flow curves, benchmark against a trusted
ventilation solver and approved survey cases, then expose network topology in
the Streamlit 2D editor. Keep the editor separate from the independently
testable calculation engine.
