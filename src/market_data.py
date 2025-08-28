import json
import os
from typing import Dict, Any

class MarketData:
    def __init__(self):
        self.data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'depreciation_rates.json')
        self.data = self._load_data()
    
    def _load_data(self) -> Dict[str, Any]:
        with open(self.data_path, 'r') as f:
            return json.load(f)
    
    def get_depreciation_rate(self, year: int) -> float:
        """Get standard depreciation rate for a given year of ownership"""
        rates = self.data['standard_depreciation']
        if year == 0:
            return rates['year_0']
        elif year == 1:
            return rates['year_1']
        elif year == 2:
            return rates['year_2']
        elif year == 3:
            return rates['year_3']
        elif year == 4:
            return rates['year_4']
        elif year == 5:
            return rates['year_5']
        else:
            return rates['year_6_plus']
    
    def get_brand_factor(self, brand: str) -> float:
        """Get brand-specific depreciation factor"""
        factors = self.data['brand_factors']
        return factors.get(brand, factors['Other'])
    
    def get_model_premium(self, model_name: str) -> float:
        """Get model-specific value retention premium"""
        premiums = self.data['model_premiums']
        return premiums.get(model_name, 1.0)
    
    def get_mileage_factor(self, annual_km: float) -> float:
        """Get depreciation factor based on annual mileage"""
        factors = self.data['mileage_factors']
        if annual_km < factors['low']['threshold_km_per_year']:
            return factors['low']['factor']
        elif annual_km < factors['average']['threshold_km_per_year']:
            return factors['average']['factor']
        elif annual_km < factors['high']['threshold_km_per_year']:
            return factors['high']['factor']
        else:
            return factors['very_high']['factor']
    
    def get_seasonal_factor(self, month: str) -> float:
        """Get seasonal market factor for a given month"""
        return self.data['seasonal_factors'].get(month, 1.0)
    
    def get_condition_factor(self, condition: str) -> float:
        """Get value factor based on vehicle condition"""
        return self.data['condition_factors'].get(condition, 1.0)
    
    def get_accident_factor(self, accident_history: str) -> float:
        """Get value factor based on accident history"""
        return self.data['accident_history_factors'].get(accident_history, 1.0)
    
    def get_ownership_costs(self) -> Dict[str, float]:
        """Get typical ownership costs"""
        return self.data['ownership_costs']
    
    def estimate_maintenance_cost(self, age_years: float) -> float:
        """Estimate monthly maintenance cost based on vehicle age"""
        costs = self.data['ownership_costs']
        if age_years < 3:
            return costs['maintenance_monthly_new']
        elif age_years < 5:
            return costs['maintenance_monthly_3_years']
        else:
            return costs['maintenance_monthly_5_years']