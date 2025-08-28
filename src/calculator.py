import calendar
from datetime import datetime, timedelta
from typing import List, Tuple, Dict
try:
    from .models import Vehicle, OwnershipCosts, MarketConditions, SellAnalysis
    from .market_data import MarketData
    from .investment_calculator import InvestmentCalculator
except ImportError:
    from models import Vehicle, OwnershipCosts, MarketConditions, SellAnalysis
    from market_data import MarketData
    from investment_calculator import InvestmentCalculator

class OptimalSellingCalculator:
    def __init__(self):
        self.market_data = MarketData()
        self.investment_calc = InvestmentCalculator()
    
    def calculate_current_value(self, vehicle: Vehicle) -> float:
        """Calculate the current market value of the vehicle"""
        value = vehicle.purchase_price
        
        # Apply year-by-year depreciation
        for year in range(int(vehicle.age_years) + 1):
            if year <= vehicle.age_years:
                base_rate = self.market_data.get_depreciation_rate(year)
                brand_factor = self.market_data.get_brand_factor(vehicle.make)
                model_factor = self.market_data.get_model_premium(vehicle.model_name)
                
                # Adjust depreciation rate
                adjusted_rate = base_rate * brand_factor * model_factor
                
                # Apply depreciation for this year
                if year < vehicle.age_years:
                    value *= (1 - adjusted_rate)
                else:
                    # Partial year depreciation
                    partial = vehicle.age_years - int(vehicle.age_years)
                    value *= (1 - adjusted_rate * partial)
        
        # Apply condition factors
        mileage_factor = self.market_data.get_mileage_factor(vehicle.annual_mileage)
        condition_factor = self.market_data.get_condition_factor(vehicle.condition)
        accident_factor = self.market_data.get_accident_factor(vehicle.accident_history)
        
        # Apply all factors
        value *= (2 - mileage_factor)  # Invert factor (lower is better)
        value *= condition_factor
        value *= accident_factor
        
        # Apply seasonal adjustment for current month
        current_month = datetime.now().strftime('%B')
        seasonal_factor = self.market_data.get_seasonal_factor(current_month)
        value *= seasonal_factor
        
        return max(value, vehicle.purchase_price * 0.15)  # Minimum 15% of original value
    
    def project_future_value(self, vehicle: Vehicle, months_ahead: int) -> float:
        """Project the vehicle's value after a certain number of months"""
        future_date = datetime.now() + timedelta(days=months_ahead * 30)
        future_age_years = (future_date - vehicle.purchase_date).days / 365.25
        
        # Create a copy of the vehicle with updated age
        future_mileage = vehicle.current_mileage + (vehicle.annual_mileage * months_ahead / 12)
        
        value = vehicle.purchase_price
        
        # Apply depreciation up to future date
        for year in range(int(future_age_years) + 1):
            if year <= future_age_years:
                base_rate = self.market_data.get_depreciation_rate(year)
                brand_factor = self.market_data.get_brand_factor(vehicle.make)
                model_factor = self.market_data.get_model_premium(vehicle.model_name)
                
                adjusted_rate = base_rate * brand_factor * model_factor
                
                if year < future_age_years:
                    value *= (1 - adjusted_rate)
                else:
                    partial = future_age_years - int(future_age_years)
                    value *= (1 - adjusted_rate * partial)
        
        # Apply projected mileage factor
        future_annual_mileage = (future_mileage - vehicle.purchase_mileage) / future_age_years
        mileage_factor = self.market_data.get_mileage_factor(future_annual_mileage)
        value *= (2 - mileage_factor)
        
        # Apply condition and accident factors (assumed to remain same)
        condition_factor = self.market_data.get_condition_factor(vehicle.condition)
        accident_factor = self.market_data.get_accident_factor(vehicle.accident_history)
        value *= condition_factor * accident_factor
        
        # Apply seasonal factor for future month
        future_month = future_date.strftime('%B')
        seasonal_factor = self.market_data.get_seasonal_factor(future_month)
        value *= seasonal_factor
        
        return max(value, vehicle.purchase_price * 0.15)
    
    def calculate_total_ownership_cost(self, vehicle: Vehicle, costs: OwnershipCosts, 
                                      months: int) -> float:
        """Calculate total cost of ownership over a period"""
        # Base ownership costs
        total = costs.total_monthly * months
        
        # Add depreciation loss
        current_value = self.calculate_current_value(vehicle)
        depreciation = vehicle.purchase_price - current_value
        
        return total + depreciation
    
    def find_optimal_selling_point(self, vehicle: Vehicle, costs: OwnershipCosts,
                                  projection_months: int = 60, 
                                  investment_return_rate: float = None,
                                  new_car_price: float = None,
                                  new_car_monthly: float = None) -> SellAnalysis:
        """Find the optimal time to sell the vehicle"""
        current_value = self.calculate_current_value(vehicle)
        depreciation_to_date = vehicle.purchase_price - current_value
        ownership_months = vehicle.age_years * 12
        total_cost_to_date = costs.total_monthly * ownership_months
        
        # Analyze future scenarios
        best_value_retention = 0
        best_month = 0
        monthly_analysis = []
        
        for month in range(1, projection_months + 1):
            future_value = self.project_future_value(vehicle, month)
            future_costs = costs.total_monthly * month
            total_depreciation = vehicle.purchase_price - future_value
            
            # Calculate value retention ratio (higher is better)
            cost_per_month = (total_depreciation + future_costs) / (ownership_months + month)
            value_retention = future_value / vehicle.purchase_price
            
            # Weighted score considering value retention and monthly cost
            score = value_retention * 100 - (cost_per_month / 100)
            
            monthly_analysis.append({
                'month': month,
                'value': future_value,
                'score': score,
                'cost_per_month': cost_per_month
            })
            
            if score > best_value_retention:
                best_value_retention = score
                best_month = month
        
        # Find the optimal selling point
        optimal = monthly_analysis[best_month - 1]
        optimal_date = datetime.now() + timedelta(days=best_month * 30)
        
        # Calculate break-even point
        break_even_months = self._find_break_even(vehicle, costs)
        
        # Generate recommendation
        recommendation = self._generate_recommendation(
            vehicle, best_month, optimal['value'], break_even_months
        )
        
        # Calculate confidence score
        confidence = self._calculate_confidence(vehicle, monthly_analysis, best_month)
        
        # Calculate investment opportunity cost
        investment_analysis = None
        if investment_return_rate is not None:
            investment_analysis = self.investment_calc.calculate_opportunity_cost(
                vehicle.purchase_price,
                costs.total_monthly,
                int(ownership_months + best_month),
                investment_return_rate
            )
        
        # Calculate replacement analysis
        replacement_analysis = None
        if new_car_price and new_car_monthly:
            replacement_analysis = self.investment_calc.calculate_replacement_point(
                vehicle, costs, new_car_price, new_car_monthly
            )
        
        return SellAnalysis(
            current_value=current_value,
            depreciation_to_date=depreciation_to_date,
            total_ownership_cost=total_cost_to_date + depreciation_to_date,
            optimal_sell_month=optimal_date.strftime('%B'),
            optimal_sell_year=optimal_date.year,
            projected_value_at_optimal=optimal['value'],
            cost_per_month_owned=optimal['cost_per_month'],
            break_even_months=break_even_months,
            recommendation=recommendation,
            confidence_score=confidence,
            investment_analysis=investment_analysis,
            replacement_analysis=replacement_analysis
        )
    
    def _find_break_even(self, vehicle: Vehicle, costs: OwnershipCosts) -> int:
        """Find when total ownership costs equal depreciation savings"""
        for month in range(1, 120):  # Check up to 10 years
            future_value = self.project_future_value(vehicle, month)
            total_costs = costs.total_monthly * month
            depreciation = vehicle.purchase_price - future_value
            
            if total_costs >= depreciation * 0.5:  # Break-even when costs reach 50% of depreciation
                return month
        return 60  # Default to 5 years
    
    def _generate_recommendation(self, vehicle: Vehicle, optimal_months: int, 
                                optimal_value: float, break_even: int) -> str:
        """Generate a recommendation based on the analysis"""
        current_value = self.calculate_current_value(vehicle)
        
        if optimal_months <= 3:
            action = "SELL NOW"
            reason = "Vehicle is at peak market value considering seasonal factors"
        elif optimal_months <= 12:
            action = "SELL SOON"
            reason = f"Optimal selling window is within {optimal_months} months"
        elif optimal_months <= 24:
            action = "HOLD"
            reason = f"Keep for {optimal_months} months to maximize value retention"
        else:
            action = "KEEP LONG-TERM"
            reason = "Vehicle shows good long-term value retention"
        
        # Add specific insights
        insights = []
        
        if vehicle.annual_mileage > 25000:
            insights.append("High mileage is accelerating depreciation")
        
        if vehicle.age_years < 1:
            insights.append("Initial depreciation period - expect rapid value loss")
        elif vehicle.age_years > 5:
            insights.append("Depreciation has stabilized - good time to evaluate selling")
        
        if vehicle.warranty_expiry and vehicle.warranty_expiry < datetime.now():
            insights.append("Warranty has expired - consider selling before major repairs")
        
        current_month = datetime.now().strftime('%B')
        if current_month in ['October', 'November', 'December']:
            insights.append("Currently in peak selling season")
        
        recommendation = f"{action}: {reason}"
        if insights:
            recommendation += "\n\nKey factors:\n" + "\n".join(f"• {i}" for i in insights)
        
        recommendation += f"\n\nProjected value at optimal time: R{optimal_value:,.0f}"
        recommendation += f"\nCurrent value: R{current_value:,.0f}"
        
        return recommendation
    
    def _calculate_confidence(self, vehicle: Vehicle, analysis: List[Dict], 
                            optimal_month: int) -> float:
        """Calculate confidence score for the recommendation"""
        confidence = 50.0  # Base confidence
        
        # Data quality factors
        if vehicle.service_history == "full":
            confidence += 10
        elif vehicle.service_history == "partial":
            confidence += 5
        
        # Market predictability
        if vehicle.make in ["Toyota", "Volkswagen"]:
            confidence += 15  # Well-established depreciation patterns
        
        # Age factor
        if 2 <= vehicle.age_years <= 5:
            confidence += 10  # Sweet spot for prediction accuracy
        
        # Consistency of analysis
        scores = [a['score'] for a in analysis]
        score_variance = max(scores) - min(scores)
        if score_variance < 20:
            confidence += 5  # Stable projection
        
        # Seasonal certainty
        if optimal_month <= 6:
            confidence += 10  # Near-term predictions more reliable
        
        return min(confidence, 95.0)  # Cap at 95%