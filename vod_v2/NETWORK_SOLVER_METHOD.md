# Multi-branch ventilation network solver

## Scope

Steady-state network calculation with junctions as nodes and airways as
branches. Unknown junction pressures are solved so algebraic airflow balance
is satisfied at every non-boundary node.

## Governing equations

For ordinary branches:

`Δp = p_start - p_end + Δp_fan`

`Q = sign(Δp) sqrt(|Δp| / R)`

For branches with a measured fan curve, the solver instead finds the positive
airflow satisfying:

`p_start - p_end + P_fan(Q) = R Q²`

Fan pressure is linearly interpolated between measured curve points after
affinity-law scaling (flow proportional to speed; pressure proportional to
speed squared). Electrical input is estimated from interpolated wire-to-air
efficiency derived from the measured airflow, static pressure and electrical
input points. No extrapolation outside measured airflow data is permitted.

At every unknown-pressure junction, the signed sum of branch flows is zero.
Fixed-pressure nodes represent model boundaries. A finite-difference
Jacobian, Newton updates, pivoted Gaussian elimination and backtracking are
used to solve the nonlinear pressure balance.

## Example

```python
from fan_performance import FanCurve
from ventilation_network import Airway, NetworkNode, solve_network

curve = FanCurve(
    points=((1.0, 1000.0, 2.0), (3.0, 500.0, 3.0)),
    reference_speed_rpm=1500.0,
)
nodes = [NetworkNode("intake", 0.0), NetworkNode("return", 0.0)]
airways = [
    Airway("main-fan", "intake", "return", 500.0, fan_curve=curve,
           fan_speed_ratio=1.0)
]
result = solve_network(nodes, airways)
print(result["airways"]["main-fan"])
print(result["total_fan_electrical_input_kw"])
```

Positive fan-branch flow follows its declared start-to-end orientation.
Fan-curve branches currently do not support reverse operation. Ordinary
branches continue to support signed reverse flow. Minimum airflow is reported
as a comparison only; it is not enforced.

## Verification and limitations

Tests cover analytical single, series, parallel and split/recombine networks,
junction mass balance, constant-pressure fan boost, measured fan-curve
coupling, speed scaling, no-extrapolation handling and invalid inputs. These
are code-verification tests, not field validation.

Assumptions: steady-state incompressible airflow, fixed quadratic airway
resistance, fixed-pressure boundaries, affinity-law speed scaling and
piecewise-linear interpolation of measured fan curves. Fan curve and
electrical efficiency data must be measured or manufacturer supplied at a
common reference speed. The solver does not model density/temperature,
gas/dust, heat, leakage evolution, transient blasting, regulators, statutory
airflow requirements or controls. It is not a mine design or safety system.

Next: benchmark against a trusted ventilation solver and approved survey
cases, then expose network topology in the Streamlit 2D editor. Keep the
editor separate from the independently testable calculation engine.
