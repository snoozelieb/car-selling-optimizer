# 🚗 Car Selling Optimizer - South Africa

> An intelligent web application that helps South African car owners determine the optimal time to sell, keep, or replace their vehicles based on real maintenance history, market data, and investment opportunity costs.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Active-success)

## 🌟 Features

### Web Application (webapp_v2.py)
- **Multi-step wizard interface** for easy data entry
- **Historical maintenance tracking** - Split between wear & tear and major failures
- **Visual analytics** with interactive charts
- **Investment opportunity cost analysis**
- **Replacement decision engine**
- **No external dependencies** - Uses Python's built-in HTTP server

### Core Capabilities
- ✅ Accurate depreciation calculations for SA market
- ✅ Brand-specific value retention (Toyota, VW, etc.)
- ✅ Seasonal market timing optimization
- ✅ Investment opportunity cost comparison
- ✅ Maintenance trend analysis and predictions
- ✅ "Repair vs Replace" decision support

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- No additional packages required for basic web app
- (Optional) Flask for advanced version

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/car-selling-optimizer.git
cd car-selling-optimizer

# Run the web application (no dependencies needed)
python3 webapp_v2.py

# Open in browser
# Navigate to: http://localhost:8000
```

### Alternative: Flask Version
```bash
# Install Flask (optional)
pip install Flask python-dateutil

# Run Flask app
python3 app.py
```

## 📊 How It Works

### Step 1: Vehicle Information
Enter your vehicle details including:
- Make, model, and year
- Purchase price and date
- Current mileage and condition
- Service and accident history

### Step 2: Maintenance History
Track your actual maintenance costs year by year:
- **Wear & Tear**: Regular services, tyres, brakes
- **Big Failures**: Engine, transmission, major repairs

### Step 3: Current Costs
Input your monthly expenses:
- Insurance
- Fuel
- Finance/loan payments
- Investment return expectations

### Step 4: Get Results
Receive comprehensive analysis including:
- Optimal selling time
- Current vs projected value
- Investment opportunity costs
- Replacement recommendations

## Methodology

### Core Calculation Factors

#### 1. Depreciation Model
- **Year 1**: 20% depreciation (10% immediate + 10% during year)
- **Year 2-3**: 15% annual depreciation
- **Year 4-5**: 10% annual depreciation  
- **Year 6+**: 7-8% annual depreciation
- **Brand Factor**: Toyota/VW multiply by 0.85, others by 1.0-1.2

#### 2. Ownership Costs (Monthly)
- **Insurance**: R970-R1500 depending on vehicle value
- **Maintenance**: R575-R1250 (increases with age)
- **Fuel**: Based on R23/litre and vehicle consumption
- **Finance**: If applicable, interest costs

#### 3. Market Timing Factors
- **Best Selling Months**: October-December (+5% value)
- **Worst Months**: March-April (-3% value)
- **Month-end**: Additional +2% negotiation power

#### 4. Vehicle Condition Multipliers
- **Mileage**: <15,000km/year = +5%, >25,000km/year = -10%
- **Service History**: Full = +8%, Partial = -5%
- **Accident History**: No accidents = 0%, Minor = -15%, Major = -30%

### Optimal Selling Point Algorithm

The app calculates the "Total Cost of Ownership" vs "Resale Value" curve to find:
1. **Break-even point**: Where cumulative costs equal depreciation loss
2. **Value retention sweet spot**: Typically 3-5 years for most vehicles
3. **Market opportunity windows**: Seasonal peaks combined with low mileage

### Key Insights from Research
- Cars lose 50-60% value in first 5 years
- Toyota Hilux, Fortuner, VW Polo hold value best
- Warranty period significantly impacts resale (sell before expiry)
- Low mileage (<20,000km/year) crucial for value retention

## Project Structure
```
car-selling-optimizer/
├── src/
│   ├── calculator.py       # Core calculation engine
│   ├── models.py           # Data models for vehicles
│   ├── market_data.py      # SA market-specific data
│   └── ui.py              # User interface
├── data/
│   └── depreciation_rates.json
├── tests/
│   └── test_calculator.py
├── requirements.txt
└── README.md
```

## 📈 Key Insights

### South African Market Specifics
- **Best months to sell**: October - December (5% premium)
- **Worst months**: March - April (3% discount)
- **Top value retention**: Toyota Hilux, VW Polo
- **Average depreciation**: 20% year 1, 15% years 2-3, 10% years 4-5

### Decision Thresholds
- **Replace when**: Annual repairs > 50% of vehicle value
- **Replace when**: Monthly costs > new car payment by 20%
- **Consider selling**: Before warranty expiry
- **Hold**: If depreciation has stabilized (typically after 5 years)

## 🛠️ Technical Architecture

### Project Structure
```
car-selling-optimizer/
├── webapp_v2.py           # Standalone web app (recommended)
├── app.py                 # Flask version
├── src/
│   ├── models.py          # Data models & maintenance history
│   ├── calculator.py      # Core optimization engine
│   ├── market_data.py     # SA market-specific data
│   └── investment_calculator.py  # Opportunity cost analysis
├── data/
│   └── depreciation_rates.json   # Market depreciation data
├── static/                # Flask static files
├── templates/             # Flask templates
└── tests/                 # Test suite

## 💡 Example Use Cases

### Case 1: 2021 Toyota Corolla
- **Purchase**: R350,000
- **Current Value**: R224,412 (after 4.2 years)
- **Recommendation**: Sell in October for seasonal bonus
- **Opportunity Cost**: R312,093 if invested at 12%

### Case 2: High Maintenance Vehicle
- **Scenario**: 2018 vehicle with increasing big failures
- **Analysis**: R19,639 annual repairs projected
- **Recommendation**: Replace now - repairs exceed threshold

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- South African automotive market data
- Depreciation research from SA dealerships
- Investment return rates from SA financial institutions

## 📞 Support

For issues or questions, please open an issue on GitHub.