document.getElementById('searchBtn').addEventListener('click', performSearch);
document.getElementById('searchInput').addEventListener('keypress', function(e) {
    if (e.key === 'Enter') performSearch();
});

async function performSearch() {
    const query = document.getElementById('searchInput').value.trim();
    if (!query) return;

    const loading = document.getElementById('loading');
    const results = document.getElementById('results');
    
    loading.classList.remove('hidden');
    results.classList.add('hidden');

    try {
        const response = await fetch(`/api/score?query=${encodeURIComponent(query)}`);
        const data = await response.json();
        
        if (!response.ok) {
            alert(data.detail || "Error fetching score");
            return;
        }

        renderResults(data);
        results.classList.remove('hidden');
    } catch (err) {
        alert("Network error occurred.");
        console.error(err);
    } finally {
        loading.classList.add('hidden');
    }
}

function getColor(score) {
    if (score >= 80) return 'var(--score-good)';
    if (score >= 50) return 'var(--score-med)';
    return 'var(--score-bad)';
}

function renderResults(data) {
    document.getElementById('productName').textContent = data.product_name;
    
    const overallEl = document.getElementById('overallScore');
    overallEl.textContent = data.overall_score;
    overallEl.style.color = getColor(data.overall_score);

    document.getElementById('confidenceScore').textContent = data.confidence_score;

    updateScoreCard('processing', data.processing_level);
    updateScoreCard('sourcing', data.sourcing_quality);
    updateScoreCard('nutrient', data.nutrient_density);
    updateScoreCard('fat', data.fat_profile);

    // Citations
    const citationsContainer = document.getElementById('sourcingCitations');
    citationsContainer.innerHTML = '';
    if (data.sourcing_quality.citations && data.sourcing_quality.citations.length > 0) {
        const title = document.createElement('div');
        title.innerHTML = '<strong>Evidence:</strong>';
        title.style.marginBottom = '0.5rem';
        title.style.color = '#cbd5e1';
        citationsContainer.appendChild(title);

        data.sourcing_quality.citations.forEach(cit => {
            const el = document.createElement('div');
            el.className = 'citation-item';
            el.innerHTML = `[${cit.id}] <a href="${cit.url}" target="_blank">${cit.text}</a>`;
            citationsContainer.appendChild(el);
        });
    }
}

function updateScoreCard(prefix, component) {
    document.getElementById(`${prefix}Score`).textContent = component.score;
    document.getElementById(`${prefix}Reason`).textContent = component.reason;
    
    const fill = document.getElementById(`${prefix}Fill`);
    fill.style.width = `${component.score}%`;
    fill.style.backgroundColor = getColor(component.score);
}
