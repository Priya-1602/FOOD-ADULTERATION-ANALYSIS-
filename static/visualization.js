// Sample data - In a real application, this would come from the backend
const sampleData = {
    adulterationTypes: {
        labels: ['Melamine', 'Formalin', 'Synthetic Colors', 'Borax', 'Metanil Yellow', 'Starch', 'Water'],
        data: [15, 25, 20, 10, 15, 8, 7]
    },
    riskLevels: {
        labels: ['Low Risk', 'Moderate Risk', 'High Risk'],
        data: [40, 35, 25]
    },
    foodCategories: {
        labels: ['Dairy', 'Meat', 'Grains', 'Vegetables', 'Fruits', 'Spices', 'Beverages'],
        data: [20, 15, 25, 10, 15, 8, 7]
    },
    monthlyTrends: {
        labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
        data: [30, 35, 40, 38, 42, 45]
    }
};

// Chart colors
const chartColors = {
    primary: '#3498db',
    secondary: '#2ecc71',
    warning: '#f1c40f',
    danger: '#e74c3c',
    light: '#ecf0f1',
    dark: '#2c3e50'
};

// Initialize charts when the page loads
document.addEventListener('DOMContentLoaded', function() {
    initializeAdulterationTypesChart();
    initializeRiskLevelsChart();
    initializeFoodCategoriesChart();
    initializeMonthlyTrendsChart();
});

// Adulteration Types Distribution Chart
function initializeAdulterationTypesChart() {
    const ctx = document.getElementById('adulterationTypesChart').getContext('2d');
    new Chart(ctx, {
        type: 'pie',
        data: {
            labels: sampleData.adulterationTypes.labels,
            datasets: [{
                data: sampleData.adulterationTypes.data,
                backgroundColor: [
                    chartColors.primary,
                    chartColors.secondary,
                    chartColors.warning,
                    chartColors.danger,
                    chartColors.light,
                    chartColors.dark,
                    '#95a5a6'
                ]
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'right'
                },
                title: {
                    display: true,
                    text: 'Distribution of Adulteration Types'
                }
            }
        }
    });
}

// Risk Level Distribution Chart
function initializeRiskLevelsChart() {
    const ctx = document.getElementById('riskLevelsChart').getContext('2d');
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: sampleData.riskLevels.labels,
            datasets: [{
                data: sampleData.riskLevels.data,
                backgroundColor: [
                    chartColors.secondary,
                    chartColors.warning,
                    chartColors.danger
                ]
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'right'
                },
                title: {
                    display: true,
                    text: 'Distribution of Risk Levels'
                }
            }
        }
    });
}

// Food Categories Analysis Chart
function initializeFoodCategoriesChart() {
    const ctx = document.getElementById('foodCategoriesChart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: sampleData.foodCategories.labels,
            datasets: [{
                label: 'Number of Tests',
                data: sampleData.foodCategories.data,
                backgroundColor: chartColors.primary,
                borderColor: chartColors.dark,
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                },
                title: {
                    display: true,
                    text: 'Food Categories Analysis'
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
function initializeMonthlyTrendsChart() {
    const ctx = document.getElementById('monthlyTrendsChart').getContext('2d');
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: sampleData.monthlyTrends.labels,
            datasets: [{
                label: 'Tests Conducted',
                data: sampleData.monthlyTrends.data,
                borderColor: chartColors.primary,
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
                },
                title: {
                    display: true,
                    text: 'Monthly Testing Trends'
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