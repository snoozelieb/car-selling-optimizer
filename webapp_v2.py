#!/usr/bin/env python3
"""
Enhanced Web App with Maintenance History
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
MaintenanceRecord = models.MaintenanceRecord
MaintenanceHistory = models.MaintenanceHistory
OptimalSellingCalculator = calculator.OptimalSellingCalculator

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
        
        .step-indicator {
            display: flex;
            justify-content: center;
            margin-bottom: 30px;
            gap: 20px;
        }
        .step {
            display: flex;
            align-items: center;
            gap: 10px;
            padding: 10px 20px;
            background: #f3f4f6;
            border-radius: 20px;
            font-weight: 600;
            color: #6b7280;
            cursor: pointer;
        }
        .step.active {
            background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
            color: white;
        }
        .step.completed {
            background: #10b981;
            color: white;
        }
        
        .page { display: none; }
        .page.active { display: block; }
        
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
        .form-group input:focus, .form-group select:focus {
            outline: none;
            border-color: #7c3aed;
            box-shadow: 0 0 0 3px rgba(124, 58, 237, 0.1);
        }
        
        .maintenance-year {
            background: #f9fafb;
            padding: 15px;
            border-radius: 12px;
            margin-bottom: 15px;
            border: 2px solid #e5e7eb;
        }
        .maintenance-year h4 {
            color: #4f46e5;
            margin-bottom: 10px;
        }
        .maintenance-inputs {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
        }
        
        .btn-primary, .btn-secondary {
            padding: 12px 30px;
            border: none;
            border-radius: 8px;
            font-size: 1.1em;
            font-weight: 600;
            cursor: pointer;
            margin: 10px 5px;
        }
        .btn-primary {
            background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
            color: white;
        }
        .btn-secondary {
            background: #f3f4f6;
            color: #374151;
        }
        .btn-primary:hover, .btn-secondary:hover { opacity: 0.9; }
        
        .navigation {
            display: flex;
            justify-content: space-between;
            margin-top: 30px;
            padding-top: 20px;
            border-top: 2px solid #e5e7eb;
        }
        
        .results-section { margin-top: 30px; }
        .results-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }
        .result-card {
            background: #f9fafb;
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
        
        .summary-section {
            background: #f0f9ff;
            padding: 20px;
            border-radius: 12px;
            margin-bottom: 20px;
            border: 2px solid #0ea5e9;
        }
        .summary-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 15px;
        }
        .summary-item {
            padding: 10px;
            background: white;
            border-radius: 8px;
        }
        
        .chart-container {
            background: white;
            padding: 20px;
            border-radius: 12px;
            border: 1px solid #e5e7eb;
            margin-top: 20px;
        }
        canvas { max-height: 400px; }
    </style>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body>
    <div class="container">
        <header>
            <h1>🚗 Car Selling Optimizer</h1>
            <p>South African Market Analysis with Complete Maintenance History</p>
        </header>
        
        <div class="main-content">
            <!-- Step Indicator -->
            <div class="step-indicator">
                <div class="step active" id="step1">1️⃣ Vehicle Info</div>
                <div class="step" id="step2">2️⃣ Maintenance History</div>
                <div class="step" id="step3">3️⃣ Current Costs</div>
                <div class="step" id="step4">4️⃣ Analysis</div>
            </div>
            
            <!-- Page 1: Vehicle Information -->
            <div class="page active" id="page1">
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
                        <label>Year Manufactured</label>
                        <input type="number" id="year" min="2000" max="2025" placeholder="2021" required>
                    </div>
                    <div class="form-group">
                        <label>Purchase Price (R)</label>
                        <input type="number" id="purchasePrice" placeholder="350000" required>
                    </div>
                    <div class="form-group">
                        <label>Purchase Date</label>
                        <input type="date" id="purchaseDate" required onchange="generateMaintenanceYears()">
                    </div>
                    <div class="form-group">
                        <label>Current Mileage (km)</label>
                        <input type="number" id="currentMileage" placeholder="75000" required>
                    </div>
                    <div class="form-group">
                        <label>Mileage at Purchase (km)</label>
                        <input type="number" id="purchaseMileage" placeholder="0" value="0">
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
                    <div class="form-group">
                        <label>Service History</label>
                        <select id="serviceHistory" required>
                            <option value="full" selected>Full</option>
                            <option value="partial">Partial</option>
                            <option value="none">None</option>
                        </select>
                    </div>
                </div>
                
                <div class="navigation">
                    <span></span>
                    <button class="btn-primary" onclick="nextPage(1)">Next: Maintenance History →</button>
                </div>
            </div>
            
            <!-- Page 2: Maintenance History -->
            <div class="page" id="page2">
                <h2>Annual Maintenance History</h2>
                <p style="margin-bottom: 20px; color: #6b7280;">
                    Enter your actual maintenance costs for each year since purchase. 
                    Split between regular wear & tear (services, tyres, brakes) and big failures (engine, transmission, electrical).
                </p>
                
                <div id="maintenanceYears">
                    <!-- Years will be generated dynamically -->
                </div>
                
                <div class="navigation">
                    <button class="btn-secondary" onclick="previousPage(2)">← Back</button>
                    <button class="btn-primary" onclick="nextPage(2)">Next: Current Costs →</button>
                </div>
            </div>
            
            <!-- Page 3: Current Costs & Investment -->
            <div class="page" id="page3">
                <h2>Current Monthly Costs</h2>
                <div class="form-grid">
                    <div class="form-group">
                        <label>Insurance (R/month)</label>
                        <input type="number" id="insurance" placeholder="1200" required>
                    </div>
                    <div class="form-group">
                        <label>Fuel (R/month)</label>
                        <input type="number" id="fuel" placeholder="2000" required>
                    </div>
                    <div class="form-group">
                        <label>Finance/Loan (R/month)</label>
                        <input type="number" id="finance" placeholder="0" value="0">
                    </div>
                    <div class="form-group">
                        <label>Parking (R/month)</label>
                        <input type="number" id="parking" placeholder="0" value="0">
                    </div>
                </div>
                
                <h2>Investment & Replacement Options</h2>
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
                    <div class="form-group">
                        <label>New Car Price (R) - Optional</label>
                        <input type="number" id="newCarPrice" placeholder="450000">
                    </div>
                    <div class="form-group">
                        <label>New Car Monthly (R) - Optional</label>
                        <input type="number" id="newCarMonthly" placeholder="8500">
                    </div>
                </div>
                
                <div class="navigation">
                    <button class="btn-secondary" onclick="previousPage(3)">← Back</button>
                    <button class="btn-primary" onclick="calculateAnalysis()">Calculate Analysis →</button>
                </div>
            </div>
            
            <!-- Page 4: Results -->
            <div class="page" id="page4">
                <h2>Analysis Results</h2>
                
                <!-- Maintenance Summary -->
                <div class="summary-section">
                    <h3>📊 Maintenance History Summary</h3>
                    <div class="summary-grid">
                        <div class="summary-item">
                            <strong>Total Wear & Tear:</strong>
                            <span id="totalWearTear" class="value"></span>
                        </div>
                        <div class="summary-item">
                            <strong>Total Big Failures:</strong>
                            <span id="totalFailures" class="loss"></span>
                        </div>
                        <div class="summary-item">
                            <strong>Average Annual:</strong>
                            <span id="avgAnnual"></span>
                        </div>
                        <div class="summary-item">
                            <strong>Cost Trend:</strong>
                            <span id="costTrend"></span>
                        </div>
                    </div>
                </div>
                
                <div class="results-grid">
                    <div class="result-card">
                        <h3>🚗 Current Status</h3>
                        <div class="result-item">
                            <span>Current Value:</span>
                            <span id="currentValue" class="value"></span>
                        </div>
                        <div class="result-item">
                            <span>Total Depreciation:</span>
                            <span id="depreciation" class="loss"></span>
                        </div>
                        <div class="result-item">
                            <span>Total Maintenance Spent:</span>
                            <span id="totalMaintenance" class="loss"></span>
                        </div>
                        <div class="result-item">
                            <span>True Cost of Ownership:</span>
                            <span id="trueCost" class="loss"></span>
                        </div>
                    </div>
                    
                    <div class="result-card">
                        <h3>🎯 Optimal Decision</h3>
                        <div class="result-item">
                            <span>Optimal Action:</span>
                            <span id="optimalAction" class="highlight"></span>
                        </div>
                        <div class="result-item">
                            <span>Best Time:</span>
                            <span id="optimalTime" class="highlight"></span>
                        </div>
                        <div class="result-item">
                            <span>Projected Value:</span>
                            <span id="projectedValue" class="value"></span>
                        </div>
                        <div class="result-item">
                            <span>Confidence:</span>
                            <span id="confidence"></span>
                        </div>
                    </div>
                    
                    <div class="result-card">
                        <h3>💰 Investment Analysis</h3>
                        <div class="result-item">
                            <span>Opportunity Cost:</span>
                            <span id="opportunityCost" class="loss"></span>
                        </div>
                        <div class="result-item">
                            <span>If Invested Instead:</span>
                            <span id="investmentValue" class="value"></span>
                        </div>
                        <div class="result-item">
                            <span>Monthly True Cost:</span>
                            <span id="monthlyCost"></span>
                        </div>
                    </div>
                </div>
                
                <div class="recommendation-box">
                    <h3>📋 Recommendation</h3>
                    <p id="recommendation"></p>
                </div>
                
                <div class="chart-container">
                    <h3>Maintenance Cost Trend</h3>
                    <canvas id="maintenanceChart"></canvas>
                </div>
                
                <div class="chart-container">
                    <h3>Projected Value vs Costs</h3>
                    <canvas id="projectionChart"></canvas>
                </div>
                
                <div class="navigation">
                    <button class="btn-secondary" onclick="startOver()">← Start Over</button>
                    <button class="btn-primary" onclick="exportReport()">Export Report</button>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        let maintenanceData = {};
        let currentPage = 1;
        
        function showPage(pageNum) {
            document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
            document.querySelectorAll('.step').forEach(s => s.classList.remove('active'));
            
            document.getElementById('page' + pageNum).classList.add('active');
            document.getElementById('step' + pageNum).classList.add('active');
            
            // Mark previous steps as completed
            for (let i = 1; i < pageNum; i++) {
                document.getElementById('step' + i).classList.add('completed');
            }
            currentPage = pageNum;
        }
        
        function nextPage(current) {
            if (validatePage(current)) {
                showPage(current + 1);
            }
        }
        
        function previousPage(current) {
            showPage(current - 1);
        }
        
        function validatePage(pageNum) {
            // Add validation logic here
            return true;
        }
        
        function generateMaintenanceYears() {
            const purchaseDate = document.getElementById('purchaseDate').value;
            if (!purchaseDate) return;
            
            const startYear = new Date(purchaseDate).getFullYear();
            const currentYear = new Date().getFullYear();
            const container = document.getElementById('maintenanceYears');
            
            container.innerHTML = '';
            
            for (let year = startYear; year <= currentYear; year++) {
                const yearDiv = document.createElement('div');
                yearDiv.className = 'maintenance-year';
                yearDiv.innerHTML = `
                    <h4>Year ${year}</h4>
                    <div class="maintenance-inputs">
                        <div class="form-group">
                            <label>Wear & Tear (services, tyres, etc.)</label>
                            <input type="number" id="wear_${year}" placeholder="R 0" value="0">
                        </div>
                        <div class="form-group">
                            <label>Big Failures (engine, transmission, etc.)</label>
                            <input type="number" id="failures_${year}" placeholder="R 0" value="0">
                        </div>
                    </div>
                `;
                container.appendChild(yearDiv);
                
                // Store year data
                maintenanceData[year] = { wear: 0, failures: 0 };
            }
        }
        
        function collectMaintenanceData() {
            const records = [];
            for (let year in maintenanceData) {
                const wear = parseFloat(document.getElementById('wear_' + year).value) || 0;
                const failures = parseFloat(document.getElementById('failures_' + year).value) || 0;
                records.push({
                    year: parseInt(year),
                    wear_and_tear: wear,
                    big_failures: failures
                });
            }
            return records;
        }
        
        async function calculateAnalysis() {
            showPage(4);
            
            const maintenanceRecords = collectMaintenanceData();
            
            const formData = {
                make: document.getElementById('make').value,
                model: document.getElementById('model').value,
                year: document.getElementById('year').value,
                purchasePrice: document.getElementById('purchasePrice').value,
                purchaseDate: document.getElementById('purchaseDate').value,
                currentMileage: document.getElementById('currentMileage').value,
                purchaseMileage: document.getElementById('purchaseMileage').value || 0,
                condition: document.getElementById('condition').value,
                accidentHistory: document.getElementById('accidentHistory').value,
                serviceHistory: document.getElementById('serviceHistory').value,
                insurance: document.getElementById('insurance').value,
                fuel: document.getElementById('fuel').value,
                finance: document.getElementById('finance').value || 0,
                parking: document.getElementById('parking').value || 0,
                investmentRate: document.getElementById('investmentRate').value,
                maintenanceHistory: maintenanceRecords,
                newCarPrice: document.getElementById('newCarPrice').value || null,
                newCarMonthly: document.getElementById('newCarMonthly').value || null
            };
            
            try {
                const response = await fetch('/api/calculate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(formData)
                });
                
                const result = await response.json();
                displayResults(result);
                
            } catch (error) {
                alert('Error: ' + error.message);
            }
        }
        
        function displayResults(result) {
            // Maintenance Summary
            document.getElementById('totalWearTear').textContent = 'R' + result.totalWearTear.toLocaleString();
            document.getElementById('totalFailures').textContent = 'R' + result.totalFailures.toLocaleString();
            document.getElementById('avgAnnual').textContent = 'R' + result.avgAnnualMaintenance.toLocaleString();
            document.getElementById('costTrend').textContent = result.costTrend;
            
            // Current Status
            document.getElementById('currentValue').textContent = 'R' + result.currentValue.toLocaleString();
            document.getElementById('depreciation').textContent = 'R' + result.depreciation.toLocaleString();
            document.getElementById('totalMaintenance').textContent = 'R' + result.totalMaintenance.toLocaleString();
            document.getElementById('trueCost').textContent = 'R' + result.trueCost.toLocaleString();
            
            // Optimal Decision
            document.getElementById('optimalAction').textContent = result.optimalAction;
            document.getElementById('optimalTime').textContent = result.optimalTime;
            document.getElementById('projectedValue').textContent = 'R' + result.projectedValue.toLocaleString();
            document.getElementById('confidence').textContent = result.confidence + '%';
            
            // Investment Analysis
            document.getElementById('opportunityCost').textContent = 'R' + result.opportunityCost.toLocaleString();
            document.getElementById('investmentValue').textContent = 'R' + result.investmentValue.toLocaleString();
            document.getElementById('monthlyCost').textContent = 'R' + result.monthlyCost.toLocaleString();
            
            // Recommendation
            document.getElementById('recommendation').textContent = result.recommendation;
            
            // Charts
            createMaintenanceChart(result.maintenanceHistory);
            createProjectionChart(result.projectionData);
        }
        
        function createMaintenanceChart(data) {
            const ctx = document.getElementById('maintenanceChart').getContext('2d');
            new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: data.map(d => d.year),
                    datasets: [{
                        label: 'Wear & Tear',
                        data: data.map(d => d.wear),
                        backgroundColor: '#10b981'
                    }, {
                        label: 'Big Failures',
                        data: data.map(d => d.failures),
                        backgroundColor: '#ef4444'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        x: { stacked: true },
                        y: { stacked: true }
                    }
                }
            });
        }
        
        function createProjectionChart(data) {
            const ctx = document.getElementById('projectionChart').getContext('2d');
            new Chart(ctx, {
                type: 'line',
                data: {
                    labels: data.map(d => 'Month ' + d.month),
                    datasets: [{
                        label: 'Vehicle Value',
                        data: data.map(d => d.value),
                        borderColor: '#7c3aed',
                        backgroundColor: 'rgba(124, 58, 237, 0.1)'
                    }, {
                        label: 'Total Costs',
                        data: data.map(d => d.costs),
                        borderColor: '#ef4444',
                        backgroundColor: 'rgba(239, 68, 68, 0.1)'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false
                }
            });
        }
        
        function startOver() {
            showPage(1);
            maintenanceData = {};
        }
        
        function exportReport() {
            // Implement export functionality
            alert('Report export functionality would be implemented here');
        }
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
                    purchase_mileage=float(data.get('purchaseMileage', 0)),
                    condition=data['condition'],
                    accident_history=data['accidentHistory'],
                    service_history=data['serviceHistory']
                )
                
                # Create maintenance history
                maintenance_records = []
                for record in data.get('maintenanceHistory', []):
                    maintenance_records.append(MaintenanceRecord(
                        year=record['year'],
                        wear_and_tear=record['wear_and_tear'],
                        big_failures=record['big_failures']
                    ))
                
                maintenance_history = MaintenanceHistory(records=maintenance_records) if maintenance_records else None
                
                # Create costs
                costs = OwnershipCosts(
                    insurance_monthly=float(data['insurance']),
                    fuel_monthly=float(data['fuel']),
                    finance_monthly=float(data.get('finance', 0)),
                    parking_monthly=float(data.get('parking', 0)),
                    maintenance_history=maintenance_history
                )
                
                # Calculate
                calc = OptimalSellingCalculator()
                analysis = calc.find_optimal_selling_point(
                    vehicle, costs,
                    investment_return_rate=float(data['investmentRate']),
                    new_car_price=float(data['newCarPrice']) if data.get('newCarPrice') else None,
                    new_car_monthly=float(data['newCarMonthly']) if data.get('newCarMonthly') else None
                )
                
                # Calculate maintenance summary
                total_wear = maintenance_history.total_wear_and_tear if maintenance_history else 0
                total_failures = maintenance_history.total_big_failures if maintenance_history else 0
                avg_annual = (total_wear + total_failures) / len(maintenance_records) if maintenance_records else 0
                
                # Determine cost trend
                if maintenance_records and len(maintenance_records) > 2:
                    recent_avg = sum(r.total for r in maintenance_records[-2:]) / 2
                    older_avg = sum(r.total for r in maintenance_records[:2]) / 2
                    if recent_avg > older_avg * 1.3:
                        cost_trend = "↑ Increasing"
                    elif recent_avg < older_avg * 0.7:
                        cost_trend = "↓ Decreasing"
                    else:
                        cost_trend = "→ Stable"
                else:
                    cost_trend = "Not enough data"
                
                # Prepare response
                result = {
                    'totalWearTear': round(total_wear),
                    'totalFailures': round(total_failures),
                    'avgAnnualMaintenance': round(avg_annual),
                    'costTrend': cost_trend,
                    'currentValue': round(analysis.current_value),
                    'depreciation': round(analysis.depreciation_to_date),
                    'totalMaintenance': round(total_wear + total_failures),
                    'trueCost': round(analysis.total_ownership_cost),
                    'optimalAction': 'SELL' if 'SELL' in analysis.recommendation else 'KEEP',
                    'optimalTime': f"{analysis.optimal_sell_month} {analysis.optimal_sell_year}",
                    'projectedValue': round(analysis.projected_value_at_optimal),
                    'confidence': round(analysis.confidence_score),
                    'opportunityCost': round(analysis.investment_analysis.opportunity_cost_total) if analysis.investment_analysis else 0,
                    'investmentValue': round(analysis.investment_analysis.equivalent_investment_value) if analysis.investment_analysis else 0,
                    'monthlyCost': round(analysis.cost_per_month_owned),
                    'recommendation': analysis.recommendation,
                    'maintenanceHistory': [{'year': r.year, 'wear': r.wear_and_tear, 'failures': r.big_failures} for r in maintenance_records],
                    'projectionData': [
                        {'month': i*6, 'value': calc.project_future_value(vehicle, i*6), 
                         'costs': costs.total_monthly * i*6}
                        for i in range(11)
                    ]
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
    with socketserver.TCPServer(("", PORT), RequestHandler) as httpd:
        print(f"\n{'='*50}")
        print("🚗 CAR SELLING OPTIMIZER V2 - ENHANCED WEB INTERFACE")
        print(f"{'='*50}")
        print(f"\n✅ Server running at: http://localhost:{PORT}")
        print("\n📱 Open this URL in your browser to use the app!")
        print("\nFeatures:")
        print("  • Multi-step wizard interface")
        print("  • Complete maintenance history tracking")
        print("  • Separate wear & tear vs big failures")
        print("  • Visual charts and analysis")
        print("\nPress Ctrl+C to stop the server\n")
        httpd.serve_forever()