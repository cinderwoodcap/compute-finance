"""Illustrative compute capacity financing comparison. All values in USD."""
from dataclasses import dataclass, replace, asdict
from typing import Optional
import argparse
import csv
import json
from pathlib import Path

@dataclass(frozen=True)
class Inputs:
    gpu_count: int = 256
    hours_per_month: int = 730
    term_months: int = 36
    utilization: float = 0.70
    revenue_per_gpu_hour: float = 2.50
    gpu_capex: float = 30000.0  # installed cost per GPU, hypothetical
    down_payment: float = 0.30
    annual_debt_rate: float = 0.10
    owned_fixed_cost_per_gpu_month: float = 160.0
    owned_variable_cost_per_gpu_hour: float = 0.20
    residual_fraction: float = 0.15
    lease_per_gpu_month: float = 980.0
    lease_variable_cost_per_gpu_hour: float = 0.20
    capacity_rate_per_gpu_hour: float = 1.70
    capacity_min_commitment: float = 0.50
    annual_discount_rate: float = 0.15

def validate(a: Inputs) -> None:
    for field in ('utilization','down_payment','residual_fraction','capacity_min_commitment'):
        if not 0 <= getattr(a, field) <= 1:
            raise ValueError(f'{field} must be between 0 and 1')
    for field, value in asdict(a).items():
        if value < 0:
            raise ValueError(f'{field} cannot be negative')
    if min(a.gpu_count, a.hours_per_month, a.term_months) <= 0:
        raise ValueError('Capacity and term must be positive')

def payment(principal: float, monthly_rate: float, months: int) -> float:
    if not monthly_rate:
        return principal / months
    return principal * monthly_rate / (1 - (1 + monthly_rate) ** -months)

def run(a: Inputs, structure: str) -> dict:
    validate(a)
    capacity = a.gpu_count * a.hours_per_month
    sold = capacity * a.utilization
    revenue = sold * a.revenue_per_gpu_hour
    capex = a.gpu_count * a.gpu_capex if structure == 'owned' else 0.0
    debt = capex * (1-a.down_payment)
    monthly_rate = a.annual_debt_rate / 12
    monthly_debt_service = payment(debt, monthly_rate, a.term_months)
    initial_equity = capex - debt
    discount = (1 + a.annual_discount_rate) ** (1/12) - 1
    residual = capex * a.residual_fraction
    months = []
    balance = debt
    for month in range(1, a.term_months + 1):
        if structure == 'owned':
            cost = a.gpu_count * a.owned_fixed_cost_per_gpu_month + sold * a.owned_variable_cost_per_gpu_hour
        elif structure == 'lease':
            cost = a.gpu_count * a.lease_per_gpu_month + sold * a.lease_variable_cost_per_gpu_hour
        elif structure == 'capacity':
            cost = max(sold, capacity * a.capacity_min_commitment) * a.capacity_rate_per_gpu_hour
        else:
            raise ValueError('Unknown structure')
        cfads = revenue - cost  # illustrative pre-tax cash available for debt service
        interest = balance * monthly_rate
        principal_paid = min(balance, max(0.0, monthly_debt_service-interest))
        debt_service = interest + principal_paid
        balance = max(0, balance-principal_paid)
        asset_sale = residual if month == a.term_months else 0.0
        cash = cfads - debt_service + asset_sale
        months.append(dict(month=month, revenue=revenue, operating_cost=cost,
                           cfads=cfads, interest=interest, principal=principal_paid,
                           debt_service=debt_service, closing_debt=balance,
                           asset_sale=asset_sale, cash_flow=cash,
                           dscr=cfads/debt_service if debt_service else None))
    flows = [m['cash_flow'] for m in months]
    dscrs = [m['dscr'] for m in months if m['dscr'] is not None]
    return dict(structure=structure, utilization=a.utilization, initial_equity=initial_equity,
                monthly_revenue=revenue, monthly_operating_cost=months[0]['operating_cost'],
                monthly_debt_service=months[0]['debt_service'],
                monthly_cash_flow=months[0]['cfads']-months[0]['debt_service'],
                min_dscr=min(dscrs) if dscrs else None,
                undiscounted_equity_cash=-initial_equity+sum(flows),
                equity_npv=-initial_equity+sum(f/(1+discount)**i for i,f in enumerate(flows,1)),
                ending_debt=balance, months=months)

STRUCTURES = ('owned', 'lease', 'capacity')

def cash_break_even(a: Inputs, structure: str) -> Optional[float]:
    """Utilization at which recurring monthly cash flow reaches zero."""
    def cash(u):
        return run(replace(a, utilization=u), structure)['monthly_cash_flow']
    if cash(0) >= 0:
        return 0.0
    if cash(1) < 0:
        return None
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if cash(mid) >= 0:
            hi = mid
        else:
            lo = mid
    return hi

def compact(result):
    return {k:v for k,v in result.items() if k != 'months'}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--assumptions', type=Path)
    parser.add_argument('--out', type=Path, default=Path('examples'))
    args = parser.parse_args()
    a = Inputs(**json.loads(args.assumptions.read_text())) if args.assumptions else Inputs()
    validate(a)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out/'assumptions.json').write_text(json.dumps(asdict(a), indent=2)+'\n')
    cases = []
    for utilization in (0.35, 0.50, a.utilization, 0.85, 1.00):
        for structure in STRUCTURES:
            r = compact(run(replace(a, utilization=utilization), structure))
            r['cash_break_even_utilization'] = cash_break_even(a, structure)
            cases.append(r)
    with (args.out/'scenarios.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(cases[0]))
        writer.writeheader()
        writer.writerows(cases)
    sensitivity = []
    for utilization in (0.35, 0.50, 0.70, 0.85, 1.00):
        for price in (1.75, 2.00, 2.50, 3.00):
            for structure in STRUCTURES:
                r = compact(run(replace(a, utilization=utilization, revenue_per_gpu_hour=price), structure))
                sensitivity.append(dict(revenue_per_gpu_hour=price, **r))
    with (args.out/'price_utilization.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(sensitivity[0]))
        writer.writeheader()
        writer.writerows(sensitivity)
    for structure in STRUCTURES:
        r = run(a, structure)
        with (args.out/f'{structure}_monthly.csv').open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(r['months'][0]))
            writer.writeheader()
            writer.writerows(r['months'])
        be = cash_break_even(a, structure)
        print(f"{structure:8} NPV ${r['equity_npv']:,.0f} | cash/mo ${r['monthly_cash_flow']:,.0f} | break-even {be:.1%}" if be is not None else f"{structure}: no cash break-even")
if __name__ == '__main__':
    main()
