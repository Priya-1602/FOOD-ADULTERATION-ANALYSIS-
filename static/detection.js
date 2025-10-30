document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('detectionForm');
    const homeForm = document.getElementById('homeDetectionForm');
    const loadingIndicator = document.getElementById('loadingIndicator');
    const errorMessage = document.getElementById('errorMessage');
    const results = document.getElementById('results');
    const materialsList = document.getElementById('materialsList');
    const stepsList = document.getElementById('stepsList');
    const tipsList = document.getElementById('tipsList');
    const warningsList = document.getElementById('warningsList');
    const interpretationList = document.getElementById('interpretationList');

    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const foodItem = document.getElementById('foodItem').value;
        const adulterant = document.getElementById('adulterant').value;
        const adulterationPercentage = document.getElementById('adulterationPercentage') ? document.getElementById('adulterationPercentage').value : null;

        if (!foodItem || !adulterant) {
            showError('Please enter both food item and adulterant');
            return;
        }

        showLoading();
        hideError();

        try {
            const response = await fetch('/api/detection-guide', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    food_item: foodItem,
                    adulterant: adulterant,
                    adulteration_percentage: adulterationPercentage
                })
            });

            if (!response.ok) {
                throw new Error('Failed to generate detection guide');
            }

            const data = await response.json();
            console.log('Received data:', data);
            displayResults(data);
        } catch (error) {
            showError(error.message);
        } finally {
            hideLoading();
        }
    });

    // Add home detection form handler
    homeForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const query = document.getElementById('homeQuery').value;

        if (!query) {
            showError('Please enter your question');
            return;
        }

        showLoading();
        hideError();

        try {
            const response = await fetch('/api/home-detection-guide', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    query: query
                })
            });

            if (!response.ok) {
                throw new Error('Failed to generate home detection guide');
            }

            const data = await response.json();
            console.log('Received data:', data);
            displayResults(data);
        } catch (error) {
            showError(error.message);
        } finally {
            hideLoading();
        }
    });

    function showLoading() {
        loadingIndicator.style.display = 'block';
        results.style.display = 'none';
        hideError();
    }

    function hideLoading() {
        loadingIndicator.style.display = 'none';
    }

    function showError(message) {
        errorMessage.textContent = message;
        errorMessage.style.display = 'block';
        results.style.display = 'none';
    }

    function hideError() {
        errorMessage.style.display = 'none';
    }

    function displayResults(data) {
        // Clear previous results
        materialsList.innerHTML = '';
        stepsList.innerHTML = '';
        tipsList.innerHTML = '';
        warningsList.innerHTML = '';
        interpretationList.innerHTML = '';

        // Show all sections
        document.getElementById('materialsSection').style.display = 'block';
        document.getElementById('stepsSection').style.display = 'block';
        document.getElementById('tipsSection').style.display = 'block';
        document.getElementById('warningsSection').style.display = 'block';
        document.getElementById('interpretationSection').style.display = 'block';

        // Display risk level if available
        if (data.risk_level) {
            const riskLevelElement = document.createElement('div');
            riskLevelElement.className = 'alert alert-info';
            riskLevelElement.innerHTML = `<i class="fas fa-info-circle me-2"></i><strong>Risk Level:</strong> ${data.risk_level}`;
            results.prepend(riskLevelElement);
        }

        // Display materials
        if (data.materials && data.materials.length > 0) {
            data.materials.forEach(material => {
                const materialItem = document.createElement('div');
                materialItem.className = 'list-group-item';
                materialItem.innerHTML = `<i class="fas fa-check-circle me-2"></i>${material}`;
                materialsList.appendChild(materialItem);
            });
        }

        // Display steps
        if (data.steps && data.steps.length > 0) {
            data.steps.forEach((step, index) => {
                const stepItem = document.createElement('div');
                stepItem.className = 'list-group-item';
                stepItem.innerHTML = `
                    <div class="d-flex">
                        <div class="me-3 fw-bold">${index + 1}.</div>
                        <div>${step}</div>
                    </div>
                `;
                stepsList.appendChild(stepItem);
            });
        }

        // Display tips
        if (data.tips && data.tips.length > 0) {
            data.tips.forEach(tip => {
                const tipItem = document.createElement('div');
                tipItem.className = 'list-group-item';
                tipItem.innerHTML = `<i class="fas fa-lightbulb me-2"></i>${tip}`;
                tipsList.appendChild(tipItem);
            });
        }

        // Display warnings
        if (data.warnings && data.warnings.length > 0) {
            data.warnings.forEach(warning => {
                const warningItem = document.createElement('div');
                warningItem.className = 'list-group-item text-danger';
                warningItem.innerHTML = `<i class="fas fa-exclamation-triangle me-2"></i>${warning}`;
                warningsList.appendChild(warningItem);
            });
        }

        // Display interpretation
        if (data.interpretation && data.interpretation.length > 0) {
            data.interpretation.forEach(interpretation => {
                const interpretationItem = document.createElement('div');
                interpretationItem.className = 'list-group-item';
                interpretationItem.innerHTML = `<i class="fas fa-microscope me-2"></i>${interpretation}`;
                interpretationList.appendChild(interpretationItem);
            });
        }

        // Show the results container
        results.style.display = 'block';
    }
}); 