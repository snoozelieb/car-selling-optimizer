from datetime import datetime
from typing import Tuple
try:
    from .models import Vehicle, OwnershipCosts, InvestmentAnalysis, ReplacementAnalysis
except ImportError:
    from models import Vehicle, OwnershipCosts, InvestmentAnalysis, ReplacementAnalysis

class InvestmentCalculator:
    """Calculate opportunity costs and investment alternatives"""
    
    # South African investment return rates (annual)
    SAVINGS_ACCOUNT = 0.075  # 7.5% typical savings
    MONEY_MARKET = 0.095  # 9.5% money market
    BALANCED_FUND = 0.12  # 12% balanced unit trust
    EQUITY_FUND = 0.15  # 15% equity focused
    PROPERTY = 0.10  # 10% property investment
    
    def calculate_opportunity_cost(self, initial_amount: float, monthly_cost: float,
                                  months: int, return_rate: float = None) -> InvestmentAnalysis:
        """Calculate the opportunity cost of car ownership vs investing the money"""
        
        if return_rate is None:
            return_rate = self.BALANCED_FUND  # Default to balanced fund
        
        monthly_return = return_rate / 12
        
        # Calculate what initial amount would grow to
        initial_investment_value = initial_amount * ((1 + monthly_return) ** months)
        
        # Calculate value of monthly investments (future value of annuity)
        if monthly_return > 0:
            monthly_investment_value = monthly_cost * (((1 + monthly_return) ** months - 1) / monthly_return)
        else:
            monthly_investment_value = monthly_cost * months
        
        total_investment_value = initial_investment_value + monthly_investment_value
        
        # Actual money spent on car
        actual_spent = initial_amount + (monthly_cost * months)
        
        # Opportunity cost is the difference
        opportunity_cost = total_investment_value - actual_spent
        
        return InvestmentAnalysis(
            opportunity_cost_total=opportunity_cost,
            investment_return_rate=return_rate,
            equivalent_investment_value=total_investment_value
        )
    
    def calculate_replacement_point(self, vehicle: Vehicle, costs: OwnershipCosts,
                                   new_car_price: float, new_car_monthly: float) -> ReplacementAnalysis:
        """Determine when it's better to replace rather than maintain"""
        
        # Use actual maintenance history if available
        if costs.maintenance_history:
            # Predict future costs based on history
            predicted_wear, predicted_failures = costs.maintenance_history.predict_future_costs(1)
            annual_repairs = predicted_wear + predicted_failures
            
            # If big failures are increasing rapidly, consider replacement
            recent_failures = sum(r.big_failures for r in costs.maintenance_history.records[-2:]) / 2 if len(costs.maintenance_history.records) >= 2 else 0
            if recent_failures > 15000:  # High recent failures
                annual_repairs *= 1.5  # Expect even more failures
        else:
            # Fallback to estimates if no history
            age_factor = min(vehicle.age_years / 3, 3.0)  # Caps at 3x after 9 years
            
            # Project major repair costs based on age
            if vehicle.age_years < 3:
                annual_repairs = 2000  # Minor repairs only
            elif vehicle.age_years < 5:
                annual_repairs = 5000  # Some major services
            elif vehicle.age_years < 7:
                annual_repairs = 10000  # Major repairs start
            else:
                annual_repairs = 15000 + (vehicle.age_years - 7) * 3000  # Escalating repairs
        
        # Add condition-based repair estimates
        if vehicle.condition == "poor":
            annual_repairs *= 1.5
        elif vehicle.condition == "fair":
            annual_repairs *= 1.2
        
        # Current monthly cost including repairs
        current_monthly_total = costs.total_monthly + (annual_repairs / 12)
        
        # Replacement threshold: when repairs exceed 50% of vehicle value annually
        # or monthly costs exceed new car payment by 20%
        replacement_by_repairs = annual_repairs > (vehicle.purchase_price * 0.5)
        replacement_by_cost = current_monthly_total > (new_car_monthly * 1.2)
        
        should_replace = replacement_by_repairs or replacement_by_cost
        
        # Estimate months until replacement needed
        if not should_replace:
            # Project when threshold will be reached
            months_until = self._estimate_months_to_threshold(
                vehicle, annual_repairs, new_car_monthly, costs
            )
        else:
            months_until = 0
        
        # Generate recommendation
        if should_replace:
            if replacement_by_repairs:
                rec = f"REPLACE NOW: Annual repairs (R{annual_repairs:,.0f}) exceed 50% of vehicle value"
            else:
                rec = f"REPLACE NOW: Monthly costs (R{current_monthly_total:,.0f}) exceed new car by 20%"
        elif months_until < 12:
            rec = f"CONSIDER REPLACEMENT: Threshold likely in {months_until} months"
        elif months_until < 24:
            rec = f"MONITOR CLOSELY: {months_until} months until likely replacement"
        else:
            rec = f"KEEP VEHICLE: Replacement not needed for {months_until}+ months"
        
        return ReplacementAnalysis(
            should_replace=should_replace,
            replacement_threshold_reached=should_replace,
            months_until_replacement=months_until,
            projected_repair_costs=annual_repairs,
            new_car_monthly_cost=new_car_monthly,
            cost_difference_monthly=current_monthly_total - new_car_monthly,
            recommendation=rec
        )
    
    def _estimate_months_to_threshold(self, vehicle: Vehicle, current_repairs: float,
                                     new_car_monthly: float, costs: OwnershipCosts) -> int:
        """Estimate when replacement threshold will be reached"""
        
        # Assume repairs increase 20% per year
        repair_growth_rate = 0.20
        
        for month in range(1, 61):  # Check next 5 years
            years_ahead = month / 12
            projected_repairs = current_repairs * ((1 + repair_growth_rate) ** years_ahead)
            projected_monthly = costs.total_monthly + (projected_repairs / 12)
            
            # Check both thresholds
            if (projected_repairs > vehicle.purchase_price * 0.5 or 
                projected_monthly > new_car_monthly * 1.2):
                return month
        
        return 60  # Default to 5 years
    
    def compare_scenarios(self, keep_cost: float, sell_invest_return: float,
                         new_car_cost: float) -> Tuple[str, float]:
        """Compare keeping, selling+investing, or buying new"""
        
        scenarios = {
            "Keep Current": keep_cost,
            "Sell & Invest": -sell_invest_return,  # Negative because it's a return
            "Buy New": new_car_cost
        }
        
        best_scenario = min(scenarios.items(), key=lambda x: x[1])
        return best_scenario
    
    def calculate_true_cost_per_km(self, vehicle: Vehicle, costs: OwnershipCosts,
                                  opportunity_rate: float = None) -> float:
        """Calculate true cost per kilometer including opportunity cost"""
        
        if opportunity_rate is None:
            opportunity_rate = self.BALANCED_FUND
        
        # Annual costs
        annual_costs = costs.total_annual
        
        # Annual opportunity cost on vehicle value
        current_value = vehicle.purchase_price - (vehicle.purchase_price * 0.2 * vehicle.age_years)
        annual_opportunity = current_value * opportunity_rate
        
        # Total true annual cost
        true_annual_cost = annual_costs + annual_opportunity
        
        # Cost per km
        if vehicle.annual_mileage > 0:
            return true_annual_cost / vehicle.annual_mileage
        return 0