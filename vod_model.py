import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# =================================================================
# 1. BERA 2026/27 INDUSTRIAL TARIFF SCHEDULE (TOU 8)
# =================================================================
BPC_PEAK_TARIFF_KWH = 2.24       # BWP/kWh during peak hours
BPC_STANDARD_TARIFF_KWH = 1.60   # BWP/kWh during standard hours
BPC_OFF_PEAK_TARIFF_KWH = 1.15   # BWP/kWh during off-peak hours
BPC_DEMAND_CHARGE_KVA = 210.00   # BWP/kVA statutory monthly maximum demand fee

POWER_FACTOR = 0.88              # Standard industrial induction motor power factor
BASE_FAN_POWER_KW = 450.0        # Auxiliary ventilation network rated capacity (kW)
BASE_SYSTEM_EFFICIENCY = 0.86    # Combined VFD + motor + fan efficiency at 100% load

# Simulating 24-Hour Mining Shift Profile
hours = list(range(24))
shift_profile = [
    0, 0, 0, 0, 0, 0,            # 00:00 - 05:00: Low-occupancy / off-shift curtailment
    1, 1, 1, 1, 1, 1, 1, 1,      # 06:00 - 13:00: Day shift active production
    2,                           # 14:00: Shift-change blast re-entry gas purge
    1, 1, 1, 1, 1, 1, 1,         # 15:00 - 21:00: Night shift active production
    2, 2                         # 22:00 - 23:00: Primary blasting clearance overdrive
]

bpc_peak_hours = {7, 8, 9, 18, 19, 20}
bpc_off_peak_hours = {0, 1, 2, 3, 4, 5, 22, 23}

def get_tou_tariff(hour):
    if hour in bpc_peak_hours:
        return BPC_PEAK_TARIFF_KWH
    elif hour in bpc_off_peak_hours:
        return BPC_OFF_PEAK_TARIFF_KWH
    return BPC_STANDARD_TARIFF_KWH

df = pd.DataFrame({
    'Hour': hours,
    'Activity_Type': shift_profile,
    'Tariff_BWP_kWh': [get_tou_tariff(h) for h in hours]
})

# =================================================================
# 2. FLUID DYNAMICS & PART-LOAD EFFICIENCY ENGINE
# =================================================================
def determine_flow_ratio(activity):
    if activity == 0:
        return 0.45   # 45% statutory minimum airflow floor for gas dilution
    if activity == 1:
        return 1.00   # 100% active production baseline airflow
    if activity == 2:
        return 1.10   # 110% post-blast clearance overdrive
    return 1.00

def get_part_load_efficiency(flow_ratio):
    # Accounts for VFD switching losses, motor slip, and static airway resistance
    if flow_ratio <= 0.50:
        return 0.50
    elif flow_ratio < 1.00:
        return 0.72
    return BASE_SYSTEM_EFFICIENCY

df['Flow_Target'] = df['Activity_Type'].apply(determine_flow_ratio)
df['System_Efficiency'] = df['Flow_Target'].apply(get_part_load_efficiency)

# Adjusted Fan Affinity Law: P2 = P1 * (Q2 / Q1)^3 * (eta1 / eta2)
df['Traditional_Load_kW'] = BASE_FAN_POWER_KW
df['VoD_Fan_Load_kW'] = (
    BASE_FAN_POWER_KW
    * (df['Flow_Target'] ** 3)
    * (BASE_SYSTEM_EFFICIENCY / df['System_Efficiency'])
)

df['Traditional_Apparent_kVA'] = df['Traditional_Load_kW'] / POWER_FACTOR
df['VoD_Raw_Apparent_kVA'] = df['VoD_Fan_Load_kW'] / POWER_FACTOR

# =================================================================
# 3. SURFACE SUBSTATION BESS PEAK-SHAVING & RECHARGE BALANCE
# =================================================================
GRID_DEMAND_CAP_KVA = BASE_FAN_POWER_KW / POWER_FACTOR  # 511.36 kVA contractual ceiling
BESS_ROUND_TRIP_EFF = 0.88

# Discharge surface BESS to shave overdrive spikes above 450 kW (511.36 kVA)
df['BESS_Discharge_kW'] = np.maximum(0.0, df['VoD_Fan_Load_kW'] - BASE_FAN_POWER_KW)

# Recharge BESS evenly across the 6 off-peak curtailment hours (00:00 - 05:00)
total_recharge_kwh = df['BESS_Discharge_kW'].sum() / BESS_ROUND_TRIP_EFF
off_peak_mask = df['Hour'].isin([0, 1, 2, 3, 4, 5])
df['BESS_Charge_kW'] = np.where(off_peak_mask, total_recharge_kwh / off_peak_mask.sum(), 0.0)

# Net grid power draw after surface BESS peak shaving and recharging
df['VoD_Net_Grid_kW'] = df['VoD_Fan_Load_kW'] - df['BESS_Discharge_kW'] + df['BESS_Charge_kW']
df['VoD_Net_Grid_kVA'] = df['VoD_Net_Grid_kW'] / POWER_FACTOR

# =================================================================
# 4. BERA TARIFF & MAXIMUM DEMAND COST ANALYSIS
# =================================================================
df['Trad_Energy_Cost'] = df['Traditional_Load_kW'] * df['Tariff_BWP_kWh']
df['VoD_Energy_Cost'] = df['VoD_Net_Grid_kW'] * df['Tariff_BWP_kWh']

daily_trad_opex = df['Trad_Energy_Cost'].sum()
daily_vod_opex = df['VoD_Energy_Cost'].sum()
daily_savings = daily_trad_opex - daily_vod_opex
monthly_energy_savings = daily_savings * 30.5

peak_traditional_kva = df['Traditional_Apparent_kVA'].max()
peak_vod_kva = df['VoD_Net_Grid_kVA'].max()

monthly_trad_demand_fee = peak_traditional_kva * BPC_DEMAND_CHARGE_KVA
monthly_vod_demand_fee = peak_vod_kva * BPC_DEMAND_CHARGE_KVA
monthly_demand_savings = monthly_trad_demand_fee - monthly_vod_demand_fee

# =================================================================
# 5. CAPITAL BUDGETING & FEASIBILITY METRICS (5-YEAR HORIZON)
# =================================================================
CAPEX = 850000.00             # Automation hardware, sensors & surface BESS allocation (BWP)
ANNUAL_MAINTENANCE = 45000.00 # Annual sensor calibration, software & hardware upkeep (BWP)
DISCOUNT_RATE = 0.12          # 12% Cost of Capital
PROJECT_LIFESPAN_YEARS = 5

annual_gross_savings = (daily_savings * 365) + (monthly_demand_savings * 12)
annual_net_cash_flow = annual_gross_savings - ANNUAL_MAINTENANCE

print("============ BERA 2026/27 TOU 8 DAILY & MONTHLY METRICS ============")
print(f"Baseline Traditional Opex       : BWP {daily_trad_opex:,.2f} / Day")
print(f"Optimized VoD Opex Engine       : BWP {daily_vod_opex:,.2f} / Day")
print(f"Net Daily Energy Savings        : BWP {daily_savings:,.2f} / Day")
print(f"Estimated Monthly Savings (30.5d): BWP {monthly_energy_savings:,.2f} / Month")

print("\n============ BERA MAXIMUM DEMAND CHARGE SUMMARY ============")
print(f"Traditional Peak Demand Load    : {peak_traditional_kva:.2f} kVA")
print(f"Automated VoD Peak Grid Load    : {peak_vod_kva:.2f} kVA (Capped via Surface BESS)")
print(f"Monthly Trad Demand Tariff Fee  : BWP {monthly_trad_demand_fee:,.2f}")
print(f"Monthly VoD Demand Tariff Fee   : BWP {monthly_vod_demand_fee:,.2f}")
print(f"Net Monthly Demand Variance     : BWP {monthly_demand_savings:,.2f} (Overdrive Spike Neutralized)")

print("\n============ PROJECT FINANCIAL FEASIBILITY ANALYSIS ============")
print(f"Initial Capital Investment (CapEx) : BWP {CAPEX:,.2f}")
print(f"Net Annual Operational Cash Inflow : BWP {annual_net_cash_flow:,.2f}")

npv = -CAPEX
for year in range(1, PROJECT_LIFESPAN_YEARS + 1):
    discounted_value = annual_net_cash_flow / ((1 + DISCOUNT_RATE) ** year)
    npv += discounted_value
    print(f"Year {year} Discounted Cash Flow      : BWP {discounted_value:,.2f}")

months_to_payback = CAPEX / (annual_net_cash_flow / 12)
print(f"\n5-Year Asset NPV (@ {DISCOUNT_RATE*100:.0f}%)          : BWP {npv:,.2f}")
print(f"Estimated Payback Horizon          : {months_to_payback:.1f} Months")
print("==================================================================")

# =================================================================
# 6. EXECUTIVE MULTI-PANEL VISUALIZATION EXPORT
# =================================================================
plt.style.use('default')
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7.5), sharex=True)

ax1.plot(df['Hour'], df['Traditional_Load_kW'], label='Traditional Strategy (Continuous 100%)', color='#d9534f', linestyle='--', linewidth=2)
ax1.step(df['Hour'], df['VoD_Fan_Load_kW'], label='VoD Mechanical Fan Load (Part-Load Adjusted)', color='#0275d8', where='mid', linewidth=2)
ax1.step(df['Hour'], df['VoD_Net_Grid_kW'], label='Net Grid Draw (With Surface BESS Peak Shaving)', color='#2e6da4', linestyle=':', where='mid', linewidth=2.2)
ax1.set_ylabel('Active Power Draw (kW)', fontsize=11, fontweight='semibold')
ax1.set_title('Techno-Economic Modeling: Ventilation on Demand (VoD) Performance Dynamics', fontsize=13, fontweight='bold', pad=15)
ax1.grid(True, linestyle=':', alpha=0.5)
ax1.legend(loc='upper left', fontsize=9.5)

for start, end in [(7, 9), (18, 20)]:
    ax1.axvspan(start, end, color='#f0ad4e', alpha=0.18, label='BERA Peak Window' if start == 7 else "")

ax2.plot(df['Hour'], df['Trad_Energy_Cost'].cumsum(), label='Baseline Cumulative Opex (BWP)', color='#d9534f', linewidth=2)
ax2.plot(df['Hour'], df['VoD_Energy_Cost'].cumsum(), label='VoD Cumulative Opex (BWP)', color='#5cb85c', linewidth=2.5)
ax2.fill_between(df['Hour'], df['VoD_Energy_Cost'].cumsum(), df['Trad_Energy_Cost'].cumsum(), color='#5cb85c', alpha=0.12)
ax2.set_xlabel('24-Hour Mining Operational Shift Cycle (Hours)', fontsize=11, fontweight='semibold')
ax2.set_ylabel('Cumulative Daily Cost (BWP)', fontsize=11, fontweight='semibold')
ax2.set_xticks(range(0, 24, 2))
ax2.grid(True, linestyle=':', alpha=0.5)
ax2.legend(loc='upper left', fontsize=9.5)

plt.tight_layout()
plt.savefig('vod_savings_chart.png', dpi=300)
print("\n[SUCCESS] Chart exported cleanly as 'vod_savings_chart.png'")
