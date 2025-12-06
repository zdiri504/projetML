document.addEventListener('DOMContentLoaded', function() {
    // Éléments DOM
    const homeTeamSelect = document.getElementById('homeTeam');
    const awayTeamSelect = document.getElementById('awayTeam');
    const predictBtn = document.getElementById('predictBtn');
    const resultDiv = document.getElementById('result');
    const loadingDiv = document.getElementById('loading');
    
    // API base URL
    const API_BASE_URL = 'http://localhost:5000/api';
    
    // Charger les équipes
    loadTeams();
    
    async function loadTeams() {
        try {
            const response = await fetch(`${API_BASE_URL}/teams`);
            const data = await response.json();
            
            if (data.success) {
                // Remplir les selecteurs
                data.teams.forEach(team => {
                    const option1 = new Option(team, team);
                    const option2 = new Option(team, team);
                    homeTeamSelect.add(option1);
                    awayTeamSelect.add(option2);
                });
                
                // Exemple de match par défaut
                homeTeamSelect.value = 'FC Barcelona';
                awayTeamSelect.value = 'Real Madrid';
            }
        } catch (error) {
            console.error('Erreur lors du chargement des équipes:', error);
        }
    }
    
    // Événement de prédiction
    predictBtn.addEventListener('click', async function() {
        const homeTeam = homeTeamSelect.value;
        const awayTeam = awayTeamSelect.value;
        
        if (!homeTeam || !awayTeam) {
            alert('Veuillez sélectionner deux équipes');
            return;
        }
        
        if (homeTeam === awayTeam) {
            alert('Veuillez sélectionner deux équipes différentes');
            return;
        }
        
        // Afficher le chargement
        loadingDiv.style.display = 'block';
        resultDiv.style.display = 'none';
        
        try {
            const response = await fetch(`${API_BASE_URL}/predict`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    home_team: homeTeam,
                    away_team: awayTeam
                })
            });
            
            const data = await response.json();
            
            // Cacher le chargement
            loadingDiv.style.display = 'none';
            
            if (data.success) {
                displayResult(data.prediction);
            } else {
                alert('Erreur: ' + data.error);
            }
        } catch (error) {
            loadingDiv.style.display = 'none';
            console.error('Erreur:', error);
            alert('Erreur lors de la prédiction');
        }
    });
    
    function displayResult(prediction) {
        const resultHTML = `
            <div class="result-card">
                <h3>${prediction.home_team} vs ${prediction.away_team}</h3>
                
                <div class="score-display">
                    <div class="team">
                        <span class="team-name">${prediction.home_team}</span>
                        <span class="goals">${prediction.home_goals}</span>
                    </div>
                    
                    <div class="vs">-</div>
                    
                    <div class="team">
                        <span class="goals">${prediction.away_goals}</span>
                        <span class="team-name">${prediction.away_team}</span>
                    </div>
                </div>
                
                <div class="result-details">
                    <p><strong>Résultat:</strong> ${prediction.result}</p>
                    <p><strong>Score prédit:</strong> ${prediction.score}</p>
                    <p><strong>Total de buts:</strong> ${prediction.total_goals}</p>
                    ${prediction.winner ? `<p><strong>Vainqueur:</strong> ${prediction.winner}</p>` : ''}
                </div>
                
                <div class="prediction-confidence">
                    <p>Confiance: 75%</p>
                    <div class="confidence-bar">
                        <div class="confidence-fill" style="width: 75%"></div>
                    </div>
                </div>
            </div>
        `;
        
        resultDiv.innerHTML = resultHTML;
        resultDiv.style.display = 'block';
    }
});