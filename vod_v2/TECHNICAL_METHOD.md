# Technical Method and Site-Validation Plan

## Objective

Screen the energy and financial implications of user-defined schedules for underground auxiliary fans. The model is a conceptual comparison between continuous rated operation and a scheduled scenario. It does not calculate required mine airflow or establish safe operating conditions.

## Calculation sequence

1. Define each fan's rated electrical input, efficiency curve, low-flow request, minimum required flow and schedule.
2. For each hour, identify whether the fan is in its scheduled low-flow window.
3. Apply the hourly demand floor and minimum airflow floor. A manually entered forced-full-flow hour overrides the reduced-flow request.
4. Estimate electrical input using the cubic affinity-law relationship with interpolated efficiency correction.
5. Sum individual fan loads to obtain aggregate hourly load.
6. Apply the configured time-of-use tariff to each hourly load to estimate daily energy cost.
7. Compare baseline and scheduled daily energy, energy cost and aggregate peak kVA.
8. Calculate annualised cash flow, simple payback and discounted NPV using user-entered financial assumptions.

## Core equations

\[
P_{e,2}=P_{e,1}\left(Q_2/Q_1\right)^3(\eta_1/\eta_2)
\]

\[
E_{day}=\sum_{h=0}^{23}P_h\Delta t,\quad \Delta t=1\;hour
\]

\[
C_{day}=\sum_{h=0}^{23}P_h T_h\Delta t
\]

\[
S_{annual}=S_{daily}D_{operating}+S_{demand,monthly}(12)-M_{annual}
\]

\[
NPV=-CAPEX+\sum_{y=1}^{N}\frac{CF_y}{(1+r)^y}
\]

The demand-charge calculation uses the difference between baseline and scheduled aggregate peak kVA, multiplied by the entered monthly demand-charge rate. It returns zero if the schedule does not reduce peak demand.

## Validation plan

The automated tests check that:

- 100% flow returns rated electrical input;
- a 100% flow request produces no energy saving;
- the minimum airflow floor cannot be breached by the schedule;
- the hourly demand floor is respected;
- forced-full-flow hours override reduced-flow requests;
- invalid schedules are rejected;
- unchanged peak demand produces no demand-charge saving;
- NPV behaves correctly in a zero-operating-savings case.

These are software logic tests, not physical validation. A physical validation exercise requires measured fan power, airflow and pressure at multiple operating points, comparison with manufacturer data, and review by the mine ventilation engineer.

## Recommended supervised site workflow

**Gate 1 — data and scope:** agree on the fans/headings, obtain approved ventilation requirements and collect fan, VFD, duct, shift, equipment, blast, gas and electricity data.

**Gate 2 — baseline model:** reproduce measured baseline airflow and electrical input within tolerances agreed with the mine. Investigate discrepancies rather than calibrating blindly.

**Gate 3 — candidate scenarios:** only evaluate schedules that meet the approved minimum airflow and operational demand requirements. Test abnormal events and override assumptions with the ventilation officer.

**Gate 4 — independent review:** have a competent mine ventilation engineer and electrical/controls personnel review assumptions, calculations, failure modes and management-of-change requirements.

**Gate 5 — pilot decision:** the mine alone decides whether a controlled pilot is justified. The student model must not be connected to operational controls or used to command fans.
