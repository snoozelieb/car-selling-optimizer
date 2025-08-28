#!/usr/bin/env python3
"""
Example test script to demonstrate the car selling optimizer
"""
from datetime import datetime, timedelta
from src.models import Vehicle, OwnershipCosts
from src.calculator import OptimalSellingCalculator
from src.investment_calculator import InvestmentCalculator

def test_example_toyota_corolla():
    """Test with a typical Toyota Corolla scenario"""
    print("\n" + "="*60)
    print("TEST CASE: 2021 Toyota Corolla")
    print("="*60)
    
    # Create vehicle
    vehicle = Vehicle(
        make="Toyota",
        model="Corolla",
        year=2021,
        purchase_price=350000,
        purchase_date=datetime(2021, 6, 1),
        current_mileage=75000,
        purchase_mileage=10,
        condition="good",
        accident_history="none",
        service_history="full"
    )
    
    # Define ownership costs
    costs = OwnershipCosts(
        insurance_monthly=1200,
        maintenance_monthly=800,
        fuel_monthly=2000,
        finance_monthly=0,
        parking_monthly=500,
        major_repairs_annual=3000
    )
    
    # Initialize calculator
    calc = OptimalSellingCalculator()
    inv_calc = InvestmentCalculator()
    
    # Calculate current value
    current_value = calc.calculate_current_value(vehicle)
    print(f"\nVehicle Age: {vehicle.age_years:.1f} years")
    print(f"Annual Mileage: {vehicle.annual_mileage:,.0f} km")
    print(f"Purchase Price: R{vehicle.purchase_price:,}")
    print(f"Current Value: R{current_value:,.0f}")
    print(f"Depreciation: R{vehicle.purchase_price - current_value:,.0f} ({((vehicle.purchase_price - current_value)/vehicle.purchase_price)*100:.1f}%)")
    
    # Find optimal selling point with investment consideration
    analysis = calc.find_optimal_selling_point(
        vehicle, costs, 
        projection_months=60,
        investment_return_rate=0.12,  # 12% balanced fund
        new_car_price=450000,
        new_car_monthly=8500
    )
    
    print(f"\n📊 OPTIMAL SELLING ANALYSIS")
    print("-" * 40)
    print(f"Optimal Sell: {analysis.optimal_sell_month} {analysis.optimal_sell_year}")
    print(f"Value at Optimal: R{analysis.projected_value_at_optimal:,.0f}")
    print(f"Monthly Ownership Cost: R{analysis.cost_per_month_owned:,.0f}")
    print(f"Confidence: {analysis.confidence_score:.0f}%")
    
    if analysis.investment_analysis:
        print(f"\n💰 OPPORTUNITY COST")
        print("-" * 40)
        print(f"Lost Investment Returns: R{analysis.investment_analysis.opportunity_cost_total:,.0f}")
        print(f"Equivalent Investment Value: R{analysis.investment_analysis.equivalent_investment_value:,.0f}")
    
    if analysis.replacement_analysis:
        print(f"\n🚗 REPLACEMENT DECISION")
        print("-" * 40)
        print(analysis.replacement_analysis.recommendation)
    
    print(f"\n📋 RECOMMENDATION")
    print("-" * 40)
    print(analysis.recommendation)

def test_example_vw_polo():
    """Test with an older VW Polo"""
    print("\n" + "="*60)
    print("TEST CASE: 2018 VW Polo")
    print("="*60)
    
    vehicle = Vehicle(
        make="Volkswagen",
        model="Polo",
        year=2018,
        purchase_price=280000,
        purchase_date=datetime(2018, 3, 15),
        current_mileage=125000,
        purchase_mileage=0,
        condition="fair",
        accident_history="minor",
        service_history="partial"
    )
    
    costs = OwnershipCosts(
        insurance_monthly=950,
        maintenance_monthly=1500,  # Higher due to age
        fuel_monthly=1800,
        finance_monthly=0,
        parking_monthly=0,
        major_repairs_annual=12000  # Expecting more repairs
    )
    
    calc = OptimalSellingCalculator()
    
    current_value = calc.calculate_current_value(vehicle)
    print(f"\nVehicle Age: {vehicle.age_years:.1f} years")
    print(f"Annual Mileage: {vehicle.annual_mileage:,.0f} km")
    print(f"Purchase Price: R{vehicle.purchase_price:,}")
    print(f"Current Value: R{current_value:,.0f}")
    print(f"Depreciation: R{vehicle.purchase_price - current_value:,.0f} ({((vehicle.purchase_price - current_value)/vehicle.purchase_price)*100:.1f}%)")
    
    analysis = calc.find_optimal_selling_point(
        vehicle, costs,
        projection_months=36,
        investment_return_rate=0.15,  # Equity fund
        new_car_price=380000,
        new_car_monthly=7200
    )
    
    print(f"\n📊 ANALYSIS RESULTS")
    print("-" * 40)
    print(f"Optimal Sell: {analysis.optimal_sell_month} {analysis.optimal_sell_year}")
    print(f"Value at Optimal: R{analysis.projected_value_at_optimal:,.0f}")
    
    if analysis.replacement_analysis:
        print(f"\n🚗 REPLACEMENT DECISION")
        print("-" * 40)
        print(analysis.replacement_analysis.recommendation)
        print(f"Projected Annual Repairs: R{analysis.replacement_analysis.projected_repair_costs:,.0f}")
        print(f"Current vs New Monthly Cost Diff: R{analysis.replacement_analysis.cost_difference_monthly:,.0f}")
    
    print(f"\n📋 RECOMMENDATION")
    print("-" * 40)
    print(analysis.recommendation)

def test_seasonal_impact():
    """Test seasonal market impact"""
    print("\n" + "="*60)
    print("TEST: Seasonal Market Impact")
    print("="*60)
    
    vehicle = Vehicle(
        make="Toyota",
        model="Hilux",
        year=2020,
        purchase_price=550000,
        purchase_date=datetime(2020, 1, 1),
        current_mileage=80000,
        purchase_mileage=0,
        condition="excellent",
        accident_history="none",
        service_history="full"
    )
    
    calc = OptimalSellingCalculator()
    
    # Test different months
    months = ["January", "March", "June", "October", "December"]
    print("\nSeasonal Value Variations:")
    print("-" * 40)
    
    base_value = calc.calculate_current_value(vehicle)
    
    for month_name in months:
        # Get seasonal factor
        factor = calc.market_data.get_seasonal_factor(month_name)
        adjusted_value = base_value * (factor / calc.market_data.get_seasonal_factor(datetime.now().strftime('%B')))
        print(f"{month_name:10} Factor: {factor:.2f}  Value: R{adjusted_value:,.0f}")

if __name__ == "__main__":
    print("\n🚗 CAR SELLING OPTIMIZER - TEST SUITE")
    print("Testing South African market calculations\n")
    
    test_example_toyota_corolla()
    test_example_vw_polo()
    test_seasonal_impact()
    
    print("\n✅ All tests completed successfully!")
    print("\nTo run the interactive app, use:")
    print("  python src/ui.py")