document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('analysisForm');
    const adulterationSelect = document.getElementById('adulterationName');
    const customAdulterationDiv = document.getElementById('customAdulteration');
    const customAdulterationInput = document.getElementById('customAdulterationName');
    const percentageSlider = document.getElementById('adulterationPercentage');
    const percentageValueSpan = document.getElementById('percentageValue');

    // Function to update the displayed percentage value
    function updatePercentageValue() {
        percentageValueSpan.textContent = `${percentageSlider.value}%`;
    }

    // Initial display of percentage value
    updatePercentageValue();

    // Update percentage value display when slider changes
    percentageSlider.addEventListener('input', updatePercentageValue);

    // Handle adulteration type selection
    adulterationSelect.addEventListener('change', function() {
        if (this.value === 'other') {
            customAdulterationDiv.classList.remove('d-none');
            customAdulterationInput.required = true;
        } else {
            customAdulterationDiv.classList.add('d-none');
            customAdulterationInput.required = false;
        }
    });

    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const foodItem = document.getElementById('foodItem').value;
        const foodCategory = document.getElementById('foodCategory').value;
        const expiryDate = document.getElementById('expiryDate').value;
        const adulterationName = adulterationSelect.value; // Use the variable
        const adulterationPercentage = percentageSlider.value; // Use the variable
        const additionalNotes = document.getElementById('additionalNotes').value;

        let finalAdulterationName = adulterationName;
        let finalAdulterationPercentage = adulterationPercentage;

        if (adulterationName === 'other') {
            finalAdulterationName = customAdulterationInput.value; // Use the variable
            // You might want to set percentage to 0 or null for 'other' unless specified
             finalAdulterationPercentage = 0; // Or handle percentage for custom type if needed
        }

        if (!foodItem || !foodCategory || !expiryDate || !finalAdulterationName || (adulterationName !== 'other' && finalAdulterationPercentage === '')) { // Check percentage only if not 'other'
             showError('Please fill in all required fields');
             return;
         }

         if (adulterationName === 'other' && !finalAdulterationName) {
             showError('Please enter the custom adulteration type');
             return;
         }

        showLoading();
        hideError();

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
                    adulteration_name: finalAdulterationName,
                    adulteration_percentage: parseFloat(finalAdulterationPercentage) || 0,
                    additional_notes: additionalNotes
                })
            });

            if (!response.ok) {
                throw new Error('Failed to analyze food item');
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
        const resultsDiv = document.getElementById('results');
        resultsDiv.innerHTML = `
            <div class="alert alert-info fade-in text-center">
                <div class="spinner-border text-primary" role="status">
                    <span class="visually-hidden">Loading...</span>
                </div>
                <p class="mt-2">Analyzing food item...</p>
            </div>
        `;
    }

    function hideLoading() {
        const loadingIndicator = document.querySelector('.spinner-border');
        if (loadingIndicator) {
             loadingIndicator.parentElement.remove();
        }
    }

    function showError(message) {
        const resultsDiv = document.getElementById('results');
        resultsDiv.innerHTML = `
            <div class="alert alert-danger fade-in">
                <i class="fas fa-exclamation-circle me-2"></i>
                ${message}
            </div>
        `;
    }

    function hideError() {
         const errorAlert = document.querySelector('.alert-danger');
         if (errorAlert) {
             errorAlert.remove();
         }
    }

    function displayResults(data) {
        const resultsDiv = document.getElementById('results');
        resultsDiv.innerHTML = data.analysis;
    }
}); 