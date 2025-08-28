#!/usr/bin/env python3
"""
Standalone Web App - No Flask Required
Uses Python's built-in HTTP server
"""
import http.server
import socketserver
import json
import urllib.parse
from datetime import datetime
import os
import sys

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import with absolute imports
import models
import calculator
import investment_calculator

Vehicle = models.Vehicle
OwnershipCosts = models.OwnershipCosts
OptimalSellingCalculator = calculator.OptimalSellingCalculator
InvestmentCalculator = investment_calculator.InvestmentCalculator

PORT = 8000

HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Car Selling Optimizer - South Africa</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        header {
            background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        header h1 { font-size: 2.5em; margin-bottom: 10px; }
        .main-content { padding: 30px; }
        h2 {
            color: #333;
            margin: 20px 0;
            padding-bottom: 10px;
            border-bottom: 2px solid #e5e7eb;
        }
        .form-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }
        .form-group {
            display: flex;
            flex-direction: column;
        }
        .form-group label {
            font-weight: 600;
            color: #374151;
            margin-bottom: 5px;
            font-size: 0.9em;
        }
        .form-group input, .form-group select {
            padding: 10px;
            border: 2px solid #e5e7eb;
            border-radius: 8px;
            font-size: 1em;
        }
        .btn-primary {
            padding: 12px 30px;
            background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 1.1em;
            font-weight: 600;
            cursor: pointer;
            width: 100%;
            margin-top: 20px;
        }
        .btn-primary:hover {
            opacity: 0.9;
        }
        .results-section {
            margin-top: 30px;
            padding: 20px;
            background: #f9fafb;
            border-radius: 12px;
            display: none;
        }
        .results-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }
        .result-card {
            background: white;
            padding: 20px;
            border-radius: 12px;
            border: 1px solid #e5e7eb;
        }
        .result-card h3 {
            color: #4f46e5;
            margin-bottom: 15px;
        }
        .result-item {
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            border-bottom: 1px solid #e5e7eb;
        }
        .value { color: #10b981; font-weight: bold; }
        .loss { color: #ef4444; font-weight: bold; }
        .highlight { color: #7c3aed; font-weight: bold; }
        .recommendation-box {
            background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
            border: 2px solid #f59e0b;
            border-radius: 12px;
            padding: 20px;
            margin-top: 20px;
        }
        .loading { opacity: 0.6; }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🚗 Car Selling Optimizer</h1>
            <p>South African Market Analysis - When to Sell, Keep, or Replace</p>
        </header>
        
        <div class="main-content">
            <form id="carForm">
                <h2>Vehicle Information</h2>
                <div class="form-grid">
                    <div class="form-group">
                        <label>Make</label>
                        <select id="make" required>
                            <option value="">Select...</option>
                            <option value="Toyota">Toyota</option>
                            <option value="Volkswagen">Volkswagen</option>
                            <option value="Ford">Ford</option>
                            <option value="Mazda">Mazda</option>
                            <option value="Hyundai">Hyundai</option>
                            <option value="Nissan">Nissan</option>
                            <option value="Honda">Honda</option>
                            <option value="Mercedes-Benz">Mercedes-Benz</option>
                            <option value="BMW">BMW</option>
                            <option value="Audi">Audi</option>
                            <option value="Other">Other</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Model</label>
                        <input type="text" id="model" placeholder="e.g., Corolla" required>
                    </div>
                    <div class="form-group">
                        <label>Year Purchased</label>
                        <input type="number" id="year" min="2000" max="2025" placeholder="2021" required>
                    </div>
                    <div class="form-group">
                        <label>Purchase Price (R)</label>
                        <input type="number" id="purchasePrice" placeholder="350000" required>
                    </div>
                    <div class="form-group">
                        <label>Purchase Date</label>
                        <input type="date" id="purchaseDate" required>
                    </div>
                    <div class="form-group">
                        <label>Current Mileage (km)</label>
                        <input type="number" id="currentMileage" placeholder="75000" required>
                    </div>
                    <div class="form-group">
                        <label>Condition</label>
                        <select id="condition" required>
                            <option value="excellent">Excellent</option>
                            <option value="good" selected>Good</option>
                            <option value="fair">Fair</option>
                            <option value="poor">Poor</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Accident History</label>
                        <select id="accidentHistory" required>
                            <option value="none" selected>None</option>
                            <option value="minor">Minor</option>
                            <option value="moderate">Moderate</option>
                            <option value="major">Major</option>
                        </select>
                    </div>
                </div>

                <h2>Monthly Ownership Costs</h2>
                <div class="form-grid">
                    <div class="form-group">
                        <label>Insurance (R/month)</label>
                        <input type="number" id="insurance" value="1200" required>
                    </div>
                    <div class="form-group">
                        <label>Maintenance (R/month)</label>
                        <input type="number" id="maintenance" value="800" required>
                    </div>
                    <div class="form-group">
                        <label>Fuel (R/month)</label>
                        <input type="number" id="fuel" value="2000" required>
                    </div>
                    <div class="form-group">
                        <label>Annual Repairs (R/year)</label>
                        <input type="number" id="repairs" value="5000" required>
                    </div>
                </div>

                <h2>Investment Options</h2>
                <div class="form-grid">
                    <div class="form-group">
                        <label>Investment Return Rate</label>
                        <select id="investmentRate" required>
                            <option value="0.075">Savings Account (7.5%)</option>
                            <option value="0.095">Money Market (9.5%)</option>
                            <option value="0.12" selected>Balanced Fund (12%)</option>
                            <option value="0.15">Equity Fund (15%)</option>
                        </select>
                    </div>
                </div>

                <button type="submit" class="btn-primary">Calculate Optimal Strategy</button>
            </form>

            <div id="results" class="results-section">
                <h2>Analysis Results</h2>
                <div class="results-grid">
                    <div class="result-card">
                        <h3>📊 Current Status</h3>
                        <div class="result-item">
                            <span>Current Value:</span>
                            <span id="currentValue" class="value"></span>
                        </div>
                        <div class="result-item">
                            <span>Depreciation:</span>
                            <span id="depreciation" class="loss"></span>
                        </div>
                    </div>
                    <div class="result-card">
                        <h3>🎯 Optimal Selling</h3>
                        <div class="result-item">
                            <span>Best Time:</span>
                            <span id="optimalTime" class="highlight"></span>
                        </div>
                        <div class="result-item">
                            <span>Projected Value:</span>
                            <span id="projectedValue" class="value"></span>
                        </div>
                    </div>
                    <div class="result-card">
                        <h3>💰 Investment Cost</h3>
                        <div class="result-item">
                            <span>Opportunity Cost:</span>
                            <span id="opportunityCost" class="loss"></span>
                        </div>
                        <div class="result-item">
                            <span>Monthly Cost:</span>
                            <span id="monthlyCost"></span>
                        </div>
                    </div>
                </div>
                <div class="recommendation-box">
                    <h3>📋 Recommendation</h3>
                    <p id="recommendation"></p>
                </div>
            </div>
        </div>
    </div>

    <script>
        document.getElementById('carForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const btn = e.target.querySelector('.btn-primary');
            btn.textContent = 'Calculating...';
            btn.classList.add('loading');
            
            const formData = {
                make: document.getElementById('make').value,
                model: document.getElementById('model').value,
                year: document.getElementById('year').value,
                purchasePrice: document.getElementById('purchasePrice').value,
                purchaseDate: document.getElementById('purchaseDate').value,
                currentMileage: document.getElementById('currentMileage').value,
                condition: document.getElementById('condition').value,
                accidentHistory: document.getElementById('accidentHistory').value,
                insurance: document.getElementById('insurance').value,
                maintenance: document.getElementById('maintenance').value,
                fuel: document.getElementById('fuel').value,
                repairs: document.getElementById('repairs').value,
                investmentRate: document.getElementById('investmentRate').value
            };
            
            try {
                const response = await fetch('/api/calculate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(formData)
                });
                
                const result = await response.json();
                
                document.getElementById('currentValue').textContent = 'R' + result.currentValue.toLocaleString();
                document.getElementById('depreciation').textContent = 'R' + result.depreciation.toLocaleString();
                document.getElementById('optimalTime').textContent = result.optimalTime;
                document.getElementById('projectedValue').textContent = 'R' + result.projectedValue.toLocaleString();
                document.getElementById('opportunityCost').textContent = 'R' + result.opportunityCost.toLocaleString();
                document.getElementById('monthlyCost').textContent = 'R' + result.monthlyCost.toLocaleString();
                document.getElementById('recommendation').textContent = result.recommendation;
                
                document.getElementById('results').style.display = 'block';
                document.getElementById('results').scrollIntoView({ behavior: 'smooth' });
                
            } catch (error) {
                alert('Error: ' + error.message);
            } finally {
                btn.textContent = 'Calculate Optimal Strategy';
                btn.classList.remove('loading');
            }
        });
    </script>
</body>
</html>"""

class RequestHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(HTML_CONTENT.encode())
        else:
            super().do_GET()
    
    def do_POST(self):
        if self.path == '/api/calculate':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            try:
                # Create vehicle
                vehicle = Vehicle(
                    make=data['make'],
                    model=data['model'],
                    year=int(data['year']),
                    purchase_price=float(data['purchasePrice']),
                    purchase_date=datetime.strptime(data['purchaseDate'], '%Y-%m-%d'),
                    current_mileage=float(data['currentMileage']),
                    purchase_mileage=0,
                    condition=data['condition'],
                    accident_history=data['accidentHistory'],
                    service_history='full'
                )
                
                # Create costs
                costs = OwnershipCosts(
                    insurance_monthly=float(data['insurance']),
                    maintenance_monthly=float(data['maintenance']),
                    fuel_monthly=float(data['fuel']),
                    finance_monthly=0,
                    parking_monthly=0,
                    major_repairs_annual=float(data['repairs'])
                )
                
                # Calculate
                calc = OptimalSellingCalculator()
                analysis = calc.find_optimal_selling_point(
                    vehicle, costs,
                    investment_return_rate=float(data['investmentRate'])
                )
                
                # Prepare response
                result = {
                    'currentValue': round(analysis.current_value),
                    'depreciation': round(analysis.depreciation_to_date),
                    'optimalTime': f"{analysis.optimal_sell_month} {analysis.optimal_sell_year}",
                    'projectedValue': round(analysis.projected_value_at_optimal),
                    'monthlyCost': round(analysis.cost_per_month_owned),
                    'recommendation': analysis.recommendation.split('\n')[0],  # First line only
                    'opportunityCost': round(analysis.investment_analysis.opportunity_cost_total) if analysis.investment_analysis else 0
                }
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(result).encode())
                
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode())

if __name__ == "__main__":
    Handler = RequestHandler
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print(f"\n{'='*50}")
        print("🚗 CAR SELLING OPTIMIZER - WEB INTERFACE")
        print(f"{'='*50}")
        print(f"\n✅ Server running at: http://localhost:{PORT}")
        print("\n📱 Open this URL in your browser to use the app!")
        print("\nPress Ctrl+C to stop the server\n")
        httpd.serve_forever()