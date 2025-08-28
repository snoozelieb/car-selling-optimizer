from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List, Tuple

@dataclass
class Vehicle:
    make: str
    model: str
    year: int
    purchase_price: float
    purchase_date: datetime
    current_mileage: float
    purchase_mileage: float = 0
    condition: str = "good"  # excellent, good, fair, poor
    accident_history: str = "none"  # none, minor, moderate, major
    service_history: str = "full"  # full, partial, none
    warranty_expiry: Optional[datetime] = None
    
    @property
    def age_years(self) -> float:
        return (datetime.now() - self.purchase_date).days / 365.25
    
    @property
    def annual_mileage(self) -> float:
        if self.age_years > 0:
            return (self.current_mileage - self.purchase_mileage) / self.age_years
        return 0
    
    @property
    def model_name(self) -> str:
        return f"{self.make} {self.model}"

@dataclass
class MaintenanceRecord:
    year: int
    wear_and_tear: float  # Regular maintenance, services, tyres, etc.
    big_failures: float   # Engine, transmission, major component failures
    description: str = ""
    
    @property
    def total(self) -> float:
        return self.wear_and_tear + self.big_failures

@dataclass
class MaintenanceHistory:
    records: List[MaintenanceRecord]
    
    def get_year(self, year: int) -> Optional[MaintenanceRecord]:
        for record in self.records:
            if record.year == year:
                return record
        return None
    
    @property
    def total_wear_and_tear(self) -> float:
        return sum(r.wear_and_tear for r in self.records)
    
    @property
    def total_big_failures(self) -> float:
        return sum(r.big_failures for r in self.records)
    
    @property
    def total_spent(self) -> float:
        return self.total_wear_and_tear + self.total_big_failures
    
    @property
    def average_annual_wear_and_tear(self) -> float:
        if self.records:
            return self.total_wear_and_tear / len(self.records)
        return 0
    
    @property
    def average_annual_big_failures(self) -> float:
        if self.records:
            return self.total_big_failures / len(self.records)
        return 0
    
    def predict_future_costs(self, years_ahead: int) -> Tuple[float, float]:
        """Predict future wear & tear and big failures based on history"""
        # Wear and tear tends to increase with age
        # Big failures are more random but increase probability with age
        if not self.records:
            return 0, 0
        
        # Calculate trend
        recent_years = self.records[-3:] if len(self.records) >= 3 else self.records
        recent_wear = sum(r.wear_and_tear for r in recent_years) / len(recent_years)
        recent_failures = sum(r.big_failures for r in recent_years) / len(recent_years)
        
        # Apply aging factor
        age_factor = 1 + (0.1 * years_ahead)  # 10% increase per year
        
        predicted_wear = recent_wear * age_factor
        predicted_failures = recent_failures * (age_factor * 1.5)  # Failures increase faster
        
        return predicted_wear, predicted_failures

@dataclass
class OwnershipCosts:
    insurance_monthly: float
    fuel_monthly: float
    finance_monthly: float = 0
    parking_monthly: float = 0
    maintenance_history: Optional[MaintenanceHistory] = None
    
    @property
    def average_maintenance_monthly(self) -> float:
        if self.maintenance_history:
            return (self.maintenance_history.average_annual_wear_and_tear + 
                   self.maintenance_history.average_annual_big_failures) / 12
        return 0
    
    @property
    def total_monthly(self) -> float:
        return (self.insurance_monthly + self.average_maintenance_monthly + 
                self.fuel_monthly + self.finance_monthly + self.parking_monthly)
    
    @property
    def total_annual(self) -> float:
        return self.total_monthly * 12

@dataclass
class MarketConditions:
    current_month: str
    economic_outlook: str = "stable"  # strong, stable, weak
    interest_rate: float = 11.75  # Current SA prime rate
    fuel_price: float = 23.00  # R per litre
    
@dataclass
class InvestmentAnalysis:
    opportunity_cost_total: float  # Lost investment returns
    investment_return_rate: float  # Annual return rate used
    equivalent_investment_value: float  # What the money would be worth if invested
    
@dataclass
class ReplacementAnalysis:
    should_replace: bool
    replacement_threshold_reached: bool
    months_until_replacement: int
    projected_repair_costs: float
    new_car_monthly_cost: float
    cost_difference_monthly: float
    recommendation: str

@dataclass
class SellAnalysis:
    current_value: float
    depreciation_to_date: float
    total_ownership_cost: float
    optimal_sell_month: str
    optimal_sell_year: int
    projected_value_at_optimal: float
    cost_per_month_owned: float
    break_even_months: int
    recommendation: str
    confidence_score: float  # 0-100%
    investment_analysis: Optional[InvestmentAnalysis] = None
    replacement_analysis: Optional[ReplacementAnalysis] = None