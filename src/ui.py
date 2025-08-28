#!/usr/bin/env python3
import sys
from datetime import datetime
from .models import Vehicle, OwnershipCosts
from .calculator import OptimalSellingCalculator
from .investment_calculator import InvestmentCalculator

class CarOptimizer:
    def __init__(self):
        self.calculator = OptimalSellingCalculator()
        self.investment_calc = InvestmentCalculator()
    
    def display_banner(self):
        print("\n" + "="*60)
        print("   CAR SELLING OPTIMIZER - SOUTH AFRICA")
        print("   When to Sell vs Keep vs Replace Calculator")
        print("="*60 + "\n")
    
    def get_vehicle_info(self) -> Vehicle:
        print("VEHICLE INFORMATION")
        print("-" * 40)
        
        make = input("Make (e.g., Toyota): ").strip()
        model = input("Model (e.g., Corolla): ").strip()
        year = int(input("Year purchased: "))
        purchase_price = float(input("Purchase price (R): "))
        
        # Parse purchase date
        purchase_date_str = input("Purchase date (YYYY-MM-DD): ")
        purchase_date = datetime.strptime(purchase_date_str, "%Y-%m-%d")
        
        current_mileage = float(input("Current mileage (km): "))
        purchase_mileage = float(input("Mileage when purchased (km) [0 if new]: ") or 0)
        
        print("\nCondition: excellent, good, fair, poor")
        condition = input("Vehicle condition: ").lower()
        
        print("\nAccident history: none, minor, moderate, major")
        accident_history = input("Accident history: ").lower()
        
        print("\nService history: full, partial, none")
        service_history = input("Service history: ").lower()
        
        return Vehicle(
            make=make,
            model=model,
            year=year,
            purchase_price=purchase_price,
            purchase_date=purchase_date,
            current_mileage=current_mileage,
            purchase_mileage=purchase_mileage,
            condition=condition,
            accident_history=accident_history,
            service_history=service_history
        )
    
    def get_ownership_costs(self, vehicle: Vehicle) -> OwnershipCosts:
        print("\nOWNERSHIP COSTS (Monthly)")
        print("-" * 40)
        
        # Provide estimates
        est_insurance = 970 + (vehicle.purchase_price * 0.000002)
        est_maintenance = self.calculator.market_data.estimate_maintenance_cost(vehicle.age_years)
        
        print(f"Estimates based on your vehicle:")
        print(f"  Insurance: R{est_insurance:.0f}/month")
        print(f"  Maintenance: R{est_maintenance:.0f}/month")
        print(f"  Fuel (1000km/month @ R23/L): R{1000/12*23:.0f}/month\n")
        
        insurance = float(input(f"Insurance monthly [R{est_insurance:.0f}]: ") or est_insurance)
        maintenance = float(input(f"Maintenance monthly [R{est_maintenance:.0f}]: ") or est_maintenance)
        fuel = float(input("Fuel monthly [R1900]: ") or 1900)
        finance = float(input("Finance/loan monthly [0]: ") or 0)
        parking = float(input("Parking monthly [0]: ") or 0)
        
        # Estimate major repairs
        if vehicle.age_years < 3:
            est_repairs = 2000
        elif vehicle.age_years < 5:
            est_repairs = 5000
        else:
            est_repairs = 10000 + (vehicle.age_years - 5) * 2000
        
        major_repairs = float(input(f"Expected annual major repairs [R{est_repairs:.0f}]: ") or est_repairs)
        
        return OwnershipCosts(
            insurance_monthly=insurance,
            maintenance_monthly=maintenance,
            fuel_monthly=fuel,
            finance_monthly=finance,
            parking_monthly=parking,
            major_repairs_annual=major_repairs
        )
    
    def get_investment_options(self):
        print("\nINVESTMENT & REPLACEMENT OPTIONS")
        print("-" * 40)
        
        print("Investment return rates (annual):")
        print(f"  1. Savings Account: {self.investment_calc.SAVINGS_ACCOUNT*100:.1f}%")
        print(f"  2. Money Market: {self.investment_calc.MONEY_MARKET*100:.1f}%")
        print(f"  3. Balanced Fund: {self.investment_calc.BALANCED_FUND*100:.1f}%")
        print(f"  4. Equity Fund: {self.investment_calc.EQUITY_FUND*100:.1f}%")
        print(f"  5. Property: {self.investment_calc.PROPERTY*100:.1f}%")
        print("  6. Custom rate")
        
        choice = input("\nSelect investment option (1-6) [3]: ") or "3"
        
        if choice == "1":
            return_rate = self.investment_calc.SAVINGS_ACCOUNT
        elif choice == "2":
            return_rate = self.investment_calc.MONEY_MARKET
        elif choice == "3":
            return_rate = self.investment_calc.BALANCED_FUND
        elif choice == "4":
            return_rate = self.investment_calc.EQUITY_FUND
        elif choice == "5":
            return_rate = self.investment_calc.PROPERTY
        else:
            return_rate = float(input("Enter annual return rate (e.g., 0.12 for 12%): "))
        
        print("\nNew/replacement car consideration:")
        consider_replacement = input("Consider replacement vehicle? (y/n) [y]: ").lower() or "y"
        
        if consider_replacement == "y":
            new_car_price = float(input("New car price (R): "))
            deposit = float(input("Deposit available (R) [0]: ") or 0)
            loan_term = int(input("Loan term (months) [60]: ") or 60)
            interest_rate = float(input("Interest rate (annual %) [11.75]: ") or 11.75) / 100
            
            # Calculate monthly payment
            loan_amount = new_car_price - deposit
            monthly_rate = interest_rate / 12
            if monthly_rate > 0:
                new_car_monthly = loan_amount * (monthly_rate * (1 + monthly_rate)**loan_term) / ((1 + monthly_rate)**loan_term - 1)
            else:
                new_car_monthly = loan_amount / loan_term
            
            print(f"Calculated monthly payment: R{new_car_monthly:.0f}")
        else:
            new_car_price = None
            new_car_monthly = None
        
        return return_rate, new_car_price, new_car_monthly
    
    def display_results(self, vehicle: Vehicle, analysis):
        print("\n" + "="*60)
        print("ANALYSIS RESULTS")
        print("="*60)
        
        print(f"\n📊 CURRENT STATUS")
        print("-" * 40)
        print(f"Vehicle: {vehicle.year} {vehicle.make} {vehicle.model}")
        print(f"Age: {vehicle.age_years:.1f} years")
        print(f"Annual mileage: {vehicle.annual_mileage:,.0f} km")
        print(f"Current value: R{analysis.current_value:,.0f}")
        print(f"Depreciation to date: R{analysis.depreciation_to_date:,.0f}")
        print(f"Total ownership cost: R{analysis.total_ownership_cost:,.0f}")
        
        print(f"\n🎯 OPTIMAL SELLING POINT")
        print("-" * 40)
        print(f"Optimal sell time: {analysis.optimal_sell_month} {analysis.optimal_sell_year}")
        print(f"Projected value then: R{analysis.projected_value_at_optimal:,.0f}")
        print(f"Cost per month owned: R{analysis.cost_per_month_owned:,.0f}")
        print(f"Break-even point: {analysis.break_even_months} months")
        print(f"Confidence score: {analysis.confidence_score:.0f}%")
        
        if analysis.investment_analysis:
            print(f"\n💰 INVESTMENT OPPORTUNITY COST")
            print("-" * 40)
            inv = analysis.investment_analysis
            print(f"Investment return rate: {inv.investment_return_rate*100:.1f}% annual")
            print(f"Total opportunity cost: R{inv.opportunity_cost_total:,.0f}")
            print(f"Equivalent investment value: R{inv.equivalent_investment_value:,.0f}")
            print(f"True cost per km: R{self.investment_calc.calculate_true_cost_per_km(vehicle, costs, inv.investment_return_rate):.2f}")
        
        if analysis.replacement_analysis:
            print(f"\n🚗 REPLACEMENT ANALYSIS")
            print("-" * 40)
            rep = analysis.replacement_analysis
            print(f"Should replace now: {'YES' if rep.should_replace else 'NO'}")
            print(f"Months until replacement: {rep.months_until_replacement}")
            print(f"Projected annual repairs: R{rep.projected_repair_costs:,.0f}")
            print(f"New car monthly cost: R{rep.new_car_monthly_cost:,.0f}")
            print(f"Cost difference: R{rep.cost_difference_monthly:,.0f}/month")
            print(f"\n{rep.recommendation}")
        
        print(f"\n📋 RECOMMENDATION")
        print("-" * 40)
        print(analysis.recommendation)
    
    def run(self):
        self.display_banner()
        
        try:
            # Get inputs
            vehicle = self.get_vehicle_info()
            costs = self.get_ownership_costs(vehicle)
            return_rate, new_car_price, new_car_monthly = self.get_investment_options()
            
            # Calculate optimal selling point
            print("\n🔄 Calculating optimal strategy...")
            analysis = self.calculator.find_optimal_selling_point(
                vehicle, costs, 
                projection_months=60,
                investment_return_rate=return_rate,
                new_car_price=new_car_price,
                new_car_monthly=new_car_monthly
            )
            
            # Display results
            self.display_results(vehicle, analysis)
            
            # Export option
            export = input("\n\nExport detailed report? (y/n): ").lower()
            if export == "y":
                self.export_report(vehicle, costs, analysis)
                print("Report exported to 'car_analysis_report.txt'")
            
        except KeyboardInterrupt:
            print("\n\nAnalysis cancelled.")
            sys.exit(0)
        except Exception as e:
            print(f"\nError: {str(e)}")
            sys.exit(1)
    
    def export_report(self, vehicle, costs, analysis):
        with open("car_analysis_report.txt", "w") as f:
            f.write("CAR SELLING OPTIMIZER REPORT\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
            f.write("="*60 + "\n\n")
            
            f.write(f"Vehicle: {vehicle.year} {vehicle.make} {vehicle.model}\n")
            f.write(f"Purchase Price: R{vehicle.purchase_price:,.0f}\n")
            f.write(f"Current Value: R{analysis.current_value:,.0f}\n")
            f.write(f"Optimal Sell Date: {analysis.optimal_sell_month} {analysis.optimal_sell_year}\n")
            f.write(f"Projected Value: R{analysis.projected_value_at_optimal:,.0f}\n\n")
            
            f.write("Monthly Costs:\n")
            f.write(f"  Insurance: R{costs.insurance_monthly:,.0f}\n")
            f.write(f"  Maintenance: R{costs.maintenance_monthly:,.0f}\n")
            f.write(f"  Fuel: R{costs.fuel_monthly:,.0f}\n")
            f.write(f"  Total: R{costs.total_monthly:,.0f}\n\n")
            
            f.write(f"Recommendation:\n{analysis.recommendation}\n")
            
            if analysis.investment_analysis:
                f.write(f"\nInvestment Analysis:\n")
                f.write(f"  Opportunity Cost: R{analysis.investment_analysis.opportunity_cost_total:,.0f}\n")
            
            if analysis.replacement_analysis:
                f.write(f"\nReplacement Analysis:\n")
                f.write(f"  {analysis.replacement_analysis.recommendation}\n")

if __name__ == "__main__":
    app = CarOptimizer()
    app.run()