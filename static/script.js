document.getElementById('prediction-form').addEventListener('submit', async function(e) {
    e.preventDefault();

    const btn = document.getElementById('submit-btn');
    const spinner = document.getElementById('spinner');
    const text = btn.querySelector('span');

    // Show loading state
    btn.disabled = true;
    text.textContent = 'Analyzing...';
    spinner.style.display = 'block';

    // Gather data
    const formData = new FormData(this);
    const data = Object.fromEntries(formData.entries());

    try {
        const response = await fetch('/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (result.success) {
            // Update UI
            document.getElementById('welcome-state').classList.add('hidden');
            document.getElementById('results-state').classList.remove('hidden');

            document.getElementById('res-drug').textContent = result.drug;
            
            const riskBadge = document.getElementById('res-risk');
            riskBadge.textContent = result.risk;
            riskBadge.className = 'risk-badge ' + result.risk_class;

            document.getElementById('res-side').textContent = result.side_effect;
            document.getElementById('res-precaution').textContent = result.precaution;
        } else {
            alert('Error making prediction. See console for details.');
            console.error(result.error);
        }

    } catch (error) {
        alert('Failed to connect to the server.');
        console.error(error);
    } finally {
        // Reset button
        btn.disabled = false;
        text.textContent = 'Predict Safe Drug';
        spinner.style.display = 'none';
    }
});
