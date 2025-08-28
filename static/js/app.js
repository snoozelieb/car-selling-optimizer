// Format currency
function formatCurrency(amount) {
    return `R${amount.toLocaleString('en-ZA')}`;
}

// Toggle replacement options
function toggleReplacementOptions() {
    const checkbox = document.getElementById('considerReplacement');
    const options = document.querySelectorAll('.replacement-option');
    options.forEach(option => {
        option.style.display = checkbox.checked ? 'block' : 'none';
    });
}

// Auto-estimate costs based on vehicle info
async function autoEstimateCosts() {
    const purchasePrice = document.getElementById('purchasePrice').value;
    const purchaseDate = document.getElementById('purchaseDate').value;
    
    if (!purchasePrice || !purchaseDate) {
        alert('Please enter purchase price and date first');
        return;
    }
    
    try {
        const response = await fetch('/api/estimates', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                purchasePrice: purchasePrice,
                purchaseDate: purchaseDate
            })
        });
        
        const data = await response.json();
        
        document.getElementById('insuranceMonthly').value = data.insurance;
        document.getElementById('maintenanceMonthly').value = data.maintenance;
        document.getElementById('majorRepairsAnnual').value = data.repairs;
        document.getElementById('fuelMonthly').value = data.fuel;
        
    } catch (error) {
        console.error('Error estimating costs:', error);
    }
}

// Chart variable
let depreciationChart = null;

// Form submission
document.getElementById('carForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    // Show loading
    const submitBtn = e.target.querySelector('.btn-primary');
    const originalText = submitBtn.textContent;
    submitBtn.innerHTML = 'Calculating... <span class="loading"></span>';
    submitBtn.disabled = true;
    
    // Gather form data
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
        insuranceMonthly: document.getElementById('insuranceMonthly').value,
        maintenanceMonthly: document.getElementById('maintenanceMonthly').value,
        fuelMonthly: document.getElementById('fuelMonthly').value,
        financeMonthly: document.getElementById('financeMonthly').value || 0,
        parkingMonthly: document.getElementById('parkingMonthly').value || 0,
        majorRepairsAnnual: document.getElementById('majorRepairsAnnual').value,
        investmentRate: document.getElementById('investmentRate').value,
    };
    
    // Add replacement car data if checked
    if (document.getElementById('considerReplacement').checked) {
        formData.newCarPrice = document.getElementById('newCarPrice').value;
        formData.newCarMonthly = document.getElementById('newCarMonthly').value;
    }
    
    try {
        const response = await fetch('/calculate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
        
        const data = await response.json();
        
        if (data.success) {
            displayResults(data.result);
        } else {
            alert('Error: ' + data.error);
        }
    } catch (error) {
        alert('Error calculating: ' + error.message);
    } finally {
        submitBtn.textContent = originalText;
        submitBtn.disabled = false;
    }
});

// Display results
function displayResults(result) {
    // Show results section
    document.getElementById('results').style.display = 'block';
    
    // Scroll to results
    document.getElementById('results').scrollIntoView({ behavior: 'smooth' });
    
    // Current Status
    document.getElementById('vehicleAge').textContent = `${result.vehicleAge} years`;
    document.getElementById('currentValue').textContent = formatCurrency(result.currentValue);
    document.getElementById('depreciation').textContent = formatCurrency(result.depreciationToDate);
    document.getElementById('annualMileage').textContent = `${result.annualMileage.toLocaleString()} km`;
    
    // Optimal Selling Point
    document.getElementById('optimalSellTime').textContent = `${result.optimalSellMonth} ${result.optimalSellYear}`;
    document.getElementById('projectedValue').textContent = formatCurrency(result.projectedValueAtOptimal);
    document.getElementById('monthlyCost').textContent = formatCurrency(result.costPerMonthOwned);
    document.getElementById('confidence').textContent = `${result.confidenceScore}%`;
    
    // Investment Analysis
    if (result.investmentAnalysis) {
        document.getElementById('investmentCard').style.display = 'block';
        document.getElementById('opportunityCost').textContent = formatCurrency(result.investmentAnalysis.opportunityCost);
        document.getElementById('investmentValue').textContent = formatCurrency(result.investmentAnalysis.equivalentInvestmentValue);
        document.getElementById('returnRate').textContent = `${result.investmentAnalysis.investmentReturnRate}% p.a.`;
    } else {
        document.getElementById('investmentCard').style.display = 'none';
    }
    
    // Replacement Analysis
    if (result.replacementAnalysis) {
        document.getElementById('replacementCard').style.display = 'block';
        document.getElementById('shouldReplace').textContent = result.replacementAnalysis.shouldReplace ? 'YES' : 'NO';
        document.getElementById('shouldReplace').className = result.replacementAnalysis.shouldReplace ? 'loss' : 'value';
        document.getElementById('monthsUntil').textContent = `${result.replacementAnalysis.monthsUntilReplacement} months`;
        document.getElementById('repairCosts').textContent = formatCurrency(result.replacementAnalysis.projectedRepairCosts);
        document.getElementById('replacementRec').textContent = result.replacementAnalysis.recommendation;
    } else {
        document.getElementById('replacementCard').style.display = 'none';
    }
    
    // Main Recommendation
    document.getElementById('mainRecommendation').textContent = result.recommendation;
    
    // Update Chart
    updateDepreciationChart(result.depreciationCurve);
}

// Update depreciation chart
function updateDepreciationChart(data) {
    const ctx = document.getElementById('depreciationChart').getContext('2d');
    
    // Destroy existing chart if it exists
    if (depreciationChart) {
        depreciationChart.destroy();
    }
    
    // Create new chart
    depreciationChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.map(d => `Month ${d.month}`),
            datasets: [{
                label: 'Vehicle Value',
                data: data.map(d => d.value),
                borderColor: '#7c3aed',
                backgroundColor: 'rgba(124, 58, 237, 0.1)',
                borderWidth: 3,
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return 'Value: ' + formatCurrency(context.parsed.y);
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: false,
                    ticks: {
                        callback: function(value) {
                            return formatCurrency(value);
                        }
                    }
                }
            }
        }
    });
}

// Set default date to today
document.addEventListener('DOMContentLoaded', () => {
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('purchaseDate').max = today;
});