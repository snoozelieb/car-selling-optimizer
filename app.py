from flask import Flask, render_template, request, jsonify
from datetime import datetime
import json
from src.models import Vehicle, OwnershipCosts
from src.calculator import OptimalSellingCalculator
from src.investment_calculator import InvestmentCalculator

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/calculate', methods=['POST'])
def calculate():
    try:
        data = request.json
        
        # Create vehicle object
        vehicle = Vehicle(
            make=data['make'],
            model=data['model'],
            year=int(data['year']),
            purchase_price=float(data['purchasePrice']),
            purchase_date=datetime.strptime(data['purchaseDate'], '%Y-%m-%d'),
            current_mileage=float(data['currentMileage']),
            purchase_mileage=float(data.get('purchaseMileage', 0)),
            condition=data['condition'],
            accident_history=data['accidentHistory'],
            service_history=data['serviceHistory']
        )
        
        # Create ownership costs
        costs = OwnershipCosts(
            insurance_monthly=float(data['insuranceMonthly']),
            maintenance_monthly=float(data['maintenanceMonthly']),
            fuel_monthly=float(data['fuelMonthly']),
            finance_monthly=float(data.get('financeMonthly', 0)),
            parking_monthly=float(data.get('parkingMonthly', 0)),
            major_repairs_annual=float(data.get('majorRepairsAnnual', 5000))
        )
        
        # Get investment and replacement options
        investment_rate = float(data.get('investmentRate', 0.12))
        new_car_price = float(data.get('newCarPrice', 0)) if data.get('newCarPrice') else None
        new_car_monthly = float(data.get('newCarMonthly', 0)) if data.get('newCarMonthly') else None
        
        # Calculate optimal selling point
        calc = OptimalSellingCalculator()
        analysis = calc.find_optimal_selling_point(
            vehicle, costs,
            projection_months=60,
            investment_return_rate=investment_rate,
            new_car_price=new_car_price,
            new_car_monthly=new_car_monthly
        )
        
        # Prepare response
        result = {
            'currentValue': round(analysis.current_value),
            'depreciationToDate': round(analysis.depreciation_to_date),
            'totalOwnershipCost': round(analysis.total_ownership_cost),
            'optimalSellMonth': analysis.optimal_sell_month,
            'optimalSellYear': analysis.optimal_sell_year,
            'projectedValueAtOptimal': round(analysis.projected_value_at_optimal),
            'costPerMonthOwned': round(analysis.cost_per_month_owned),
            'breakEvenMonths': analysis.break_even_months,
            'recommendation': analysis.recommendation,
            'confidenceScore': round(analysis.confidence_score),
            'vehicleAge': round(vehicle.age_years, 1),
            'annualMileage': round(vehicle.annual_mileage)
        }
        
        # Add investment analysis if available
        if analysis.investment_analysis:
            result['investmentAnalysis'] = {
                'opportunityCost': round(analysis.investment_analysis.opportunity_cost_total),
                'investmentReturnRate': round(analysis.investment_analysis.investment_return_rate * 100, 1),
                'equivalentInvestmentValue': round(analysis.investment_analysis.equivalent_investment_value)
            }
        
        # Add replacement analysis if available
        if analysis.replacement_analysis:
            result['replacementAnalysis'] = {
                'shouldReplace': analysis.replacement_analysis.should_replace,
                'monthsUntilReplacement': analysis.replacement_analysis.months_until_replacement,
                'projectedRepairCosts': round(analysis.replacement_analysis.projected_repair_costs),
                'newCarMonthlyCost': round(analysis.replacement_analysis.new_car_monthly_cost),
                'costDifference': round(analysis.replacement_analysis.cost_difference_monthly),
                'recommendation': analysis.replacement_analysis.recommendation
            }
        
        # Calculate depreciation curve for chart
        depreciation_data = []
        for month in range(0, 61, 6):
            future_value = calc.project_future_value(vehicle, month)
            depreciation_data.append({
                'month': month,
                'value': round(future_value)
            })
        result['depreciationCurve'] = depreciation_data
        
        return jsonify({'success': True, 'result': result})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/estimates', methods=['POST'])
def get_estimates():
    """Get estimated costs based on vehicle info"""
    try:
        data = request.json
        calc = OptimalSellingCalculator()
        
        # Create a basic vehicle for estimates
        purchase_date = datetime.strptime(data['purchaseDate'], '%Y-%m-%d')
        age_years = (datetime.now() - purchase_date).days / 365.25
        
        # Estimate insurance
        purchase_price = float(data['purchasePrice'])
        est_insurance = 970 + (purchase_price * 0.000002)
        
        # Estimate maintenance based on age
        est_maintenance = calc.market_data.estimate_maintenance_cost(age_years)
        
        # Estimate repairs based on age
        if age_years < 3:
            est_repairs = 2000
        elif age_years < 5:
            est_repairs = 5000
        else:
            est_repairs = 10000 + (age_years - 5) * 2000
        
        return jsonify({
            'insurance': round(est_insurance),
            'maintenance': round(est_maintenance),
            'repairs': round(est_repairs),
            'fuel': 1900  # Default estimate
        })
    except:
        return jsonify({
            'insurance': 1200,
            'maintenance': 800,
            'repairs': 5000,
            'fuel': 1900
        })

if __name__ == '__main__':
    app.run(debug=True, port=5000)