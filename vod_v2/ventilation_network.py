"""Steady-state multi-branch ventilation network solver.

Research prototype only: incompressible airflow, quadratic airway resistance,
fixed-pressure boundaries and optional constant-pressure fan boosts.
"""
from __future__ import annotations
from dataclasses import dataclass
import math
from typing import Iterable


@dataclass(frozen=True)
class NetworkNode:
    node_id: str
    fixed_pressure_pa: float | None = None


@dataclass(frozen=True)
class Airway:
    airway_id: str
    start_node: str
    end_node: str
    resistance_pa_s2_per_m6: float
    fan_pressure_rise_pa: float = 0.0
    minimum_airflow_m3_s: float | None = None


def _linear_solve(matrix: list[list[float]], rhs: list[float]) -> list[float]:
    a, b = [row[:] for row in matrix], rhs[:]
    n = len(b)
    for col in range(n):
        pivot = max(range(col, n), key=lambda row: abs(a[row][col]))
        if abs(a[pivot][col]) < 1e-14:
            raise ValueError("Singular pressure Jacobian; check network topology and boundaries.")
        a[col], a[pivot] = a[pivot], a[col]
        b[col], b[pivot] = b[pivot], b[col]
        for row in range(col + 1, n):
            factor = a[row][col] / a[col][col]
            for j in range(col, n):
                a[row][j] -= factor * a[col][j]
            b[row] -= factor * b[col]
    x = [0.0] * n
    for row in range(n - 1, -1, -1):
        x[row] = (b[row] - sum(a[row][j] * x[j] for j in range(row + 1, n))) / a[row][row]
    return x


def solve_network(
    nodes: Iterable[NetworkNode],
    airways: Iterable[Airway],
    *,
    flow_tolerance_m3_s: float = 1e-8,
    max_iterations: int = 100,
) -> dict:
    """Solve branch flows and unknown junction pressures by nodal mass balance.

    Branch equation: Q = sign(p_start - p_end + fan_rise) *
    sqrt(abs(p_start - p_end + fan_rise) / R).
    Positive Q follows start_node -> end_node. Minimum airflow is reported,
    not enforced. All engineering inputs require competent review.
    """
    node_list, airway_list = list(nodes), list(airways)
    if not node_list or not airway_list:
        raise ValueError("At least one node and one airway are required.")
    if not math.isfinite(flow_tolerance_m3_s) or flow_tolerance_m3_s <= 0:
        raise ValueError("Flow tolerance must be positive and finite.")
    if not isinstance(max_iterations, int) or max_iterations < 1:
        raise ValueError("max_iterations must be a positive integer.")
    node_map = {n.node_id: n for n in node_list}
    if len(node_map) != len(node_list) or any(not n.node_id.strip() for n in node_list):
        raise ValueError("Node identifiers must be non-empty and unique.")
    for n in node_list:
        if n.fixed_pressure_pa is not None and not math.isfinite(n.fixed_pressure_pa):
            raise ValueError(f"{n.node_id}: fixed pressure must be finite.")
    ids = [a.airway_id for a in airway_list]
    if any(not value.strip() for value in ids) or len(set(ids)) != len(ids):
        raise ValueError("Airway identifiers must be non-empty and unique.")

    adjacency = {node_id: set() for node_id in node_map}
    for a in airway_list:
        if a.start_node not in node_map or a.end_node not in node_map:
            raise ValueError(f"{a.airway_id}: both endpoint nodes must exist.")
        if a.start_node == a.end_node:
            raise ValueError(f"{a.airway_id}: self-loop branches are not supported.")
        if not math.isfinite(a.resistance_pa_s2_per_m6) or a.resistance_pa_s2_per_m6 <= 0:
            raise ValueError(f"{a.airway_id}: resistance must be positive and finite.")
        if not math.isfinite(a.fan_pressure_rise_pa):
            raise ValueError(f"{a.airway_id}: fan pressure rise must be finite.")
        if a.minimum_airflow_m3_s is not None and (
            not math.isfinite(a.minimum_airflow_m3_s) or a.minimum_airflow_m3_s < 0
        ):
            raise ValueError(f"{a.airway_id}: minimum airflow must be non-negative and finite.")
        adjacency[a.start_node].add(a.end_node)
        adjacency[a.end_node].add(a.start_node)

    fixed = {n.node_id: n.fixed_pressure_pa for n in node_list if n.fixed_pressure_pa is not None}
    unknown = [n.node_id for n in node_list if n.fixed_pressure_pa is None]
    if not fixed:
        raise ValueError("At least one fixed-pressure boundary node is required.")
    visited = set()
    for origin in node_map:
        if origin in visited:
            continue
        component, stack = set(), [origin]
        while stack:
            current = stack.pop()
            if current in component:
                continue
            component.add(current)
            stack.extend(adjacency[current] - component)
        visited.update(component)
        if not component.intersection(fixed):
            raise ValueError("Every connected component must contain a fixed-pressure boundary.")

    pressures = dict(fixed)
    initial = sum(fixed.values()) / len(fixed)
    pressures.update({node_id: initial for node_id in unknown})

    def flows(candidate):
        values = []
        for a in airway_list:
            dp = candidate[a.start_node] - candidate[a.end_node] + a.fan_pressure_rise_pa
            values.append(math.copysign(math.sqrt(abs(dp) / a.resistance_pa_s2_per_m6), dp) if dp else 0.0)
        return values

    def residual(x):
        candidate = dict(pressures)
        candidate.update(zip(unknown, x))
        balance = {node_id: 0.0 for node_id in unknown}
        for a, q in zip(airway_list, flows(candidate)):
            if a.start_node in balance:
                balance[a.start_node] += q
            if a.end_node in balance:
                balance[a.end_node] -= q
        return [balance[node_id] for node_id in unknown]

    x = [pressures[node_id] for node_id in unknown]
    iterations = 0
    for iterations in range(1, max_iterations + 1):
        error = residual(x)
        norm = max((abs(v) for v in error), default=0.0)
        if norm <= flow_tolerance_m3_s:
            break
        n = len(x)
        jacobian = [[0.0] * n for _ in range(n)]
        for col in range(n):
            step = max(1e-5, abs(x[col]) * 1e-6)
            shifted = x[:]
            shifted[col] += step
            shifted_error = residual(shifted)
            for row in range(n):
                jacobian[row][col] = (shifted_error[row] - error[row]) / step
        delta = _linear_solve(jacobian, [-v for v in error])
        scale, accepted = 1.0, False
        while scale >= 1e-6:
            trial = [x[i] + scale * delta[i] for i in range(n)]
            if max((abs(v) for v in residual(trial)), default=0.0) < norm:
                x, accepted = trial, True
                break
            scale *= 0.5
        if not accepted:
            raise ValueError("Solver could not reduce junction imbalance; inspect topology and inputs.")
    else:
        raise ValueError(f"Solver did not converge within {max_iterations} iterations.")

    pressures.update(zip(unknown, x))
    solved_flows = flows(pressures)
    branch_results, balance = {}, {node_id: 0.0 for node_id in unknown}
    for a, q in zip(airway_list, solved_flows):
        if a.start_node in balance:
            balance[a.start_node] += q
        if a.end_node in balance:
            balance[a.end_node] -= q
        branch_results[a.airway_id] = {
            "airflow_m3_s": q,
            "absolute_airflow_m3_s": abs(q),
            "direction": f"{a.start_node} -> {a.end_node}" if q >= 0 else f"{a.end_node} -> {a.start_node}",
            "frictional_pressure_loss_pa": a.resistance_pa_s2_per_m6 * q * abs(q),
            "fan_pressure_rise_pa": a.fan_pressure_rise_pa,
            "meets_minimum_airflow": None if a.minimum_airflow_m3_s is None else (
                abs(q) + flow_tolerance_m3_s >= a.minimum_airflow_m3_s
            ),
        }
    return {
        "node_pressures_pa": pressures,
        "airways": branch_results,
        "iterations": iterations,
        "maximum_junction_imbalance_m3_s": max((abs(v) for v in balance.values()), default=0.0),
        "solver_method": "nonlinear nodal-pressure Newton method",
        "warnings": [
            "Steady-state incompressible network approximation only.",
            "Fan pressure rise is constant; measured fan curves are not yet coupled.",
            "Resistance and boundary pressures require engineering evidence.",
            "Minimum airflow is reported, not enforced; this is not a safety or statutory-compliance assessment.",
            "No gas, dust, heat, transient events, leakage evolution or control logic is modelled.",
        ],
    }
