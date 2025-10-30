// Update percentage value display
document.getElementById('adulterationPercentage').addEventListener('input', function() {
    document.getElementById('percentageValue').textContent = `${this.value}%`;
});

// Handle custom adulteration input
document.getElementById('adulterationName').addEventListener('change', function() {
    const customAdulterationDiv = document.getElementById('customAdulteration');
    if (this.value === 'other') {
        customAdulterationDiv.classList.remove('d-none');
    } else {
        customAdulterationDiv.classList.add('d-none');
    }
});

// Form submission handler
document.getElementById('analysisForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const foodItem = document.getElementById('foodItem').value;
    const foodCategory = document.getElementById('foodCategory').value;
    const expiryDate = document.getElementById('expiryDate').value;
    const adulterationName = document.getElementById('adulterationName').value;
    const customAdulterationName = document.getElementById('customAdulterationName').value;
    const adulterationPercentage = document.getElementById('adulterationPercentage').value;
    const additionalNotes = document.getElementById('additionalNotes').value;
    
    // Show loading state with animation
    const resultsDiv = document.getElementById('results');
    resultsDiv.innerHTML = `
        <div class="alert alert-info fade-in">
            <div class="d-flex align-items-center">
                <div class="spinner-border spinner-border-sm me-2" role="status">
                    <span class="visually-hidden">Loading...</span>
                </div>
                Analyzing food item... Please wait.
            </div>
        </div>
    `;
    
    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                food_item: foodItem,
                food_category: foodCategory,
                expiry_date: expiryDate,
                adulteration_name: adulterationName === 'other' ? customAdulterationName : adulterationName,
                adulteration_percentage: parseFloat(adulterationPercentage) || 0,
                additional_notes: additionalNotes
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Failed to analyze food item');
        }
        
        if (data.error) {
            throw new Error(data.error);
        }
        
        // Display results with animation
        resultsDiv.innerHTML = `
            <div class="analysis-result fade-in">
                ${data.analysis}
                ${additionalNotes ? `
                    <div class="analysis-section notes-section">
                        <h3><i class="fas fa-sticky-note me-2"></i>Additional Notes</h3>
                        <p>${additionalNotes}</p>
                    </div>
                ` : ''}
                <div class="text-center mt-4">
                    <a href="/detailed-analysis/${encodeURIComponent(foodItem)}" class="btn btn-primary">
                        <i class="fas fa-chart-line me-2"></i>View Detailed Analysis
                    </a>
                </div>
            </div>
        `;

        // Update the risk assessment display explicitly
        const riskScoreElement = resultsDiv.querySelector('.risk-score');
        const safetyStatusElement = resultsDiv.querySelector('.safety-status');
        const safetyStatusBadge = resultsDiv.querySelector('.safety-status .status-badge');
        const riskAssessmentContainer = resultsDiv.querySelector('.risk-score-section'); // Select the main container

        if (riskScoreElement) {
            // Display score out of 10
            riskScoreElement.textContent = `${data.risk_score / 10}/10`;
        }

        if (safetyStatusElement) {
            safetyStatusElement.textContent = data.safety_status;
            // Remove any existing status classes
            safetyStatusElement.classList.remove('safe', 'warning', 'danger');
            // Add the new status class
            safetyStatusElement.classList.add(data.status_class);
        }
         if (safetyStatusBadge) {
            safetyStatusBadge.textContent = data.safety_status;
            safetyStatusBadge.classList.remove('safe', 'warning', 'danger');
            safetyStatusBadge.classList.add(data.status_class);
        }

        // Update the color of the risk assessment container
        if (riskAssessmentContainer) {
            riskAssessmentContainer.classList.remove('safe', 'warning', 'danger'); // Remove existing classes
            riskAssessmentContainer.classList.add(data.status_class); // Add the new class
            // Note: The actual background color change needs to be defined in style.css
        }

    } catch (error) {
        resultsDiv.innerHTML = `
            <div class="alert alert-danger fade-in">
                <i class="fas fa-exclamation-circle me-2"></i>
                ${error.message}
            </div>
        `;
    }
});

// Function to show test details
function showTestDetails(testId) {
    fetch(`/api/test-details/${testId}`)
        .then(response => response.json())
        .then(data => {
            const modal = new bootstrap.Modal(document.getElementById('testDetailsModal'));
            document.getElementById('testDetailsContent').innerHTML = data.html;
            modal.show();
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Failed to load test details. Please try again.');
        });
}

// Function to update dashboard charts
function updateDashboardCharts(data) {
    // Risk Distribution Chart
    const riskCtx = document.getElementById('riskDistributionChart');
    if (riskCtx) {
        new Chart(riskCtx.getContext('2d'), {
            type: 'doughnut',
            data: {
                labels: data.risk_distribution.labels,
                datasets: [{
                    data: data.risk_distribution.data,
                    backgroundColor: [
                        '#2ecc71',  // Success color
                        '#f1c40f',  // Warning color
                        '#e74c3c'   // Danger color
                    ]
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'right'
                    }
                }
            }
        });
    }

    // Adulteration Types Chart
    const typesCtx = document.getElementById('adulterationTypesChart');
    if (typesCtx) {
        new Chart(typesCtx.getContext('2d'), {
            type: 'bar',
            data: {
                labels: data.adulteration_types.labels,
                datasets: [{
                    label: 'Occurrence',
                    data: data.adulteration_types.data,
                    backgroundColor: '#3498db'
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }

    // Monthly Trends Chart
    const trendsCtx = document.getElementById('monthlyTrendsChart');
    if (trendsCtx) {
        new Chart(trendsCtx.getContext('2d'), {
            type: 'line',
            data: {
                labels: data.monthly_trends.labels,
                datasets: [{
                    label: 'Tests Conducted',
                    data: data.monthly_trends.data,
                    borderColor: '#3498db',
                    backgroundColor: 'rgba(52, 152, 219, 0.1)',
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }
}

// Update dashboard when new test is added
document.addEventListener('DOMContentLoaded', function() {
    // Check if we're on the dashboard page
    if (document.getElementById('riskDistributionChart')) {
        // Fetch latest dashboard data
        fetch('/api/statistics')
            .then(response => response.json())
            .then(data => {
                updateDashboardCharts(data);
            })
            .catch(error => console.error('Error:', error));
    }
});

// Function to fetch and display recent tests history
async function fetchAndDisplayHistory() {
    const historyListDiv = document.querySelector('.history-list');
    if (!historyListDiv) return; // Exit if not on the dashboard page

    try {
        const response = await fetch('/api/history'); // Assuming this endpoint exists
        if (!response.ok) {
            throw new Error('Failed to fetch history');
        }
        const historyData = await response.json();

        historyListDiv.innerHTML = ''; // Clear previous history items

        if (historyData.length > 0) {
            historyData.forEach(test => {
                const historyItemDiv = document.createElement('div');
                historyItemDiv.className = 'history-item';
                historyItemDiv.setAttribute('onclick', `showTestDetails('${test.id}')`);
                historyItemDiv.innerHTML = `
                    <div class="history-item-header">
                        <h4>${test.food_item}</h4>
                        <span class="status-badge ${test.status_class}">${test.status}</span>
                    </div>
                    <div class="history-item-details">
                        <p><i class="fas fa-calendar me-2"></i>${test.date}</p>
                        <p><i class="fas fa-percentage me-2"></i>${test.adulteration_percentage}%</p>
                    </div>
                `;
                historyListDiv.appendChild(historyItemDiv);
            });
        } else {
            historyListDiv.innerHTML = '<div class="alert alert-info">No recent tests found.</div>';
        }

    } catch (error) {
        console.error('Error fetching history:', error);
        historyListDiv.innerHTML = '<div class="alert alert-danger">Failed to load history.</div>';
    }
}

// Initial load for dashboard charts and history
if (document.getElementById('riskDistributionChart')) { // Check if on dashboard page
    fetchAndDisplayHistory(); // Fetch and display history

    fetch('/api/statistics') // Fetch data for charts
        .then(response => response.json())
        .then(data => {
            updateDashboardCharts(data);
        })
        .catch(error => console.error('Error fetching statistics:', error));
}