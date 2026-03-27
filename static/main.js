document.addEventListener('DOMContentLoaded', () => {
    // ── Auth ──
    if (!localStorage.getItem('virtuaudit_auth')) {
        window.location.href = 'login.html';
        return;
    }
    document.getElementById('userInfo').innerText = localStorage.getItem('virtuaudit_user') || '';
    document.getElementById('logoutBtn').onclick = () => {
        localStorage.removeItem('virtuaudit_auth');
        window.location.href = 'login.html';
    };

    // ── Demo banner ──
    if (localStorage.getItem('va_is_demo') === 'true') {
        const banner = document.getElementById('demoDashBanner');
        banner.style.display = 'flex';
    }

    window.clearAndRegister = function () {
        if (!confirm('This will clear the demo account and log you out. Continue?')) return;
        const users = JSON.parse(localStorage.getItem('va_users') || '{}');
        delete users['demo@virtuaudit.com'];
        localStorage.setItem('va_users', JSON.stringify(users));
        localStorage.removeItem('va_is_demo');
        localStorage.removeItem('virtuaudit_auth');
        localStorage.removeItem('virtuaudit_user');
        window.location.href = 'register.html';
    };

    // ── Config panel ──
    let userCash = null;
    let selectedSymbols = ['AAPL', 'MSFT', 'GOOGL'];

    document.getElementById('configBtn').onclick = () => {
        const panel = document.getElementById('configPanel');
        panel.style.display = panel.style.display === 'none' ? 'block' : 'none';
    };

    document.getElementById('applyConfigBtn').onclick = () => {
        const cashVal = parseFloat(document.getElementById('configCash').value);
        if (cashVal && cashVal >= 100) userCash = cashVal;

        selectedSymbols = ['AAPL', 'MSFT', 'GOOGL'].filter(s =>
            document.getElementById('chk' + s).checked
        );
        if (selectedSymbols.length === 0) {
            showToast('Select at least one company', 'error');
            return;
        }

        document.getElementById('configPanel').style.display = 'none';

        // Update trade symbol dropdown to only show selected companies
        const tradeSymbol = document.getElementById('tradeSymbol');
        tradeSymbol.innerHTML = selectedSymbols.map(s =>
            `<option value="${s}">${s}</option>`
        ).join('');

        showToast('Configuration applied', 'success');
        resetEnv();
    };
    let currentObs = null;
    let selectedAction = 1; // BUY default
    let portfolioHistory = [];
    let autoRefreshTimer = null;

    // ── Chart ──
    const ctx = document.getElementById('portfolioChart').getContext('2d');
    const chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Portfolio Value ($)',
                data: [],
                borderColor: '#00897b',
                backgroundColor: 'rgba(0,137,123,0.08)',
                borderWidth: 2,
                pointRadius: 3,
                pointBackgroundColor: '#00897b',
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: ctx => `$${ctx.parsed.y.toLocaleString(undefined, { minimumFractionDigits: 2 })}`
                    }
                }
            },
            scales: {
                x: { grid: { color: 'rgba(255,255,255,0.04)' }, ticks: { color: '#64748b', font: { size: 11 } } },
                y: {
                    grid: { color: 'rgba(255,255,255,0.04)' },
                    ticks: {
                        color: '#64748b',
                        font: { size: 11 },
                        callback: v => '$' + v.toLocaleString()
                    }
                }
            }
        }
    });

    // ── Toast ──
    function showToast(msg, type = 'info') {
        const t = document.getElementById('toast');
        t.textContent = msg;
        t.className = `toast ${type} show`;
        setTimeout(() => t.className = 'toast', 2800);
    }

    // ── Fetch State ──
    async function fetchState() {
        try {
            const [stateRes, graderRes] = await Promise.all([
                fetch('/state'),
                fetch('/grader')
            ]);
            const state = await stateRes.json();
            const grader = await graderRes.json();
            updateKPIs(state, grader);
        } catch (e) {
            console.error('State fetch failed:', e);
        }
    }

    // ── Reset ──
    async function resetEnv() {
        const taskId = document.getElementById('taskSelect').value;
        document.getElementById('resetBtn').disabled = true;
        try {
            const res = await fetch(`/reset?task_id=${taskId}`, { method: 'POST' });
            currentObs = await res.json();
            portfolioHistory = [{ step: 0, value: currentObs.total_value }];
            updateChart();
            updateHoldings(currentObs);
            updatePriceTicker(currentObs);
            await fetchState();
            document.getElementById('taskBadge').textContent = taskId.replace('_', ' ').toUpperCase();
            document.getElementById('taskBadge').className = 'nav-badge ' +
                (taskId === 'task_easy' ? 'badge-easy' : taskId === 'task_medium' ? 'badge-medium' : 'badge-hard');
            document.getElementById('stepCounter').textContent = `Step: ${currentObs.step_count}`;
            showToast(`Environment reset: ${taskId}`, 'success');
        } catch (e) {
            showToast('Reset failed', 'error');
        } finally {
            document.getElementById('resetBtn').disabled = false;
        }
    }

    // ── Execute Trade ──
    async function executeTrade() {
        if (!currentObs) { showToast('Reset the environment first', 'error'); return; }

        const symbol = document.getElementById('tradeSymbol').value;
        const amount = parseFloat(document.getElementById('tradeAmount').value) || 1;

        const action = {
            actions: { [symbol]: selectedAction },
            amounts: { [symbol]: amount }
        };

        document.getElementById('executeTradeBtn').disabled = true;
        document.getElementById('tradeStatus').textContent = '';

        try {
            const res = await fetch('/step', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(action)
            });

            if (!res.ok) {
                const err = await res.json();
                showToast(err.detail || 'Trade failed', 'error');
                return;
            }

            const data = await res.json();
            currentObs = data.observation;

            portfolioHistory.push({ step: currentObs.step_count, value: currentObs.total_value });
            updateChart();
            updateHoldings(currentObs);
            updatePriceTicker(currentObs);
            await fetchState();

            document.getElementById('stepCounter').textContent = `Step: ${currentObs.step_count}`;

            const actionName = ['HOLD', 'BUY', 'SELL'][selectedAction];
            const reward = data.reward.value.toFixed(4);
            document.getElementById('tradeStatus').innerHTML =
                `<span class="${data.reward.value >= 0 ? 'positive' : 'negative'}">
                ${actionName} ${amount} ${symbol} → Reward: ${reward}
            </span>`;

            if (data.done) {
                showToast('Episode complete! Check your score.', 'info');
                clearInterval(autoRefreshTimer);
            }
        } catch (e) {
            showToast('Trade execution error', 'error');
        } finally {
            document.getElementById('executeTradeBtn').disabled = false;
        }
    }

    // ── Run Baseline ──
    async function runBaseline() {
        const btn = document.getElementById('baselineBtn');
        btn.disabled = true;
        btn.textContent = 'Running...';
        showToast('Running baseline evaluation...', 'info');

        try {
            const res = await fetch('/baseline', { method: 'POST' });
            const data = await res.json();

            if (data.error) {
                showToast('Baseline error: ' + data.error, 'error');
                return;
            }

            const container = document.getElementById('baselineScores');
            container.innerHTML = '';

            const taskLabels = { task_easy: 'Easy', task_medium: 'Medium', task_hard: 'Hard' };
            for (const [task, score] of Object.entries(data)) {
                const pct = (score * 100).toFixed(1);
                const color = score >= 0.7 ? 'var(--success)' : score >= 0.4 ? 'var(--warning)' : 'var(--danger)';
                container.innerHTML += `
                    <div class="score-item">
                        <div class="score-label">${taskLabels[task] || task}</div>
                        <div class="score-value" style="color:${color}">${pct}%</div>
                    </div>`;
            }

            document.getElementById('baselineResults').style.display = 'block';
            showToast('Baseline complete', 'success');
        } catch (e) {
            showToast('Baseline failed', 'error');
        } finally {
            btn.disabled = false;
            btn.textContent = 'Run Baseline';
        }
    }

    // ── UI Updates ──
    function updateKPIs(state, grader) {
        if (!currentObs) return;
        const profit = state.cumulative_reward;
        const cash = currentObs.cash;
        const nav = selectedSymbols.reduce((sum, s) => {
            return sum + (currentObs.prices[s] ?? 0) * (currentObs.holdings[s] ?? 0);
        }, cash);

        document.getElementById('cashBalance').textContent =
            '$' + cash.toLocaleString(undefined, { minimumFractionDigits: 2 });
        document.getElementById('netAssetValue').textContent =
            '$' + nav.toLocaleString(undefined, { minimumFractionDigits: 2 });
        document.getElementById('cumulativeProfit').innerHTML =
            `<span class="${profit >= 0 ? 'positive' : 'negative'}">
                ${profit >= 0 ? '+' : ''}$${profit.toLocaleString(undefined, { minimumFractionDigits: 2 })}
            </span>`;
        const score = grader.score;
        const scoreColor = score >= 0.7 ? 'var(--success)' : score >= 0.4 ? 'var(--warning)' : 'var(--danger)';
        document.getElementById('graderScore').innerHTML =
            `<span style="color:${scoreColor}">${(score * 100).toFixed(1)}%</span>`;
    }

    function updateHoldings(obs) {
        const tbody = document.getElementById('holdingsTable');
        tbody.innerHTML = '';
        const navOfSelected = selectedSymbols.reduce((sum, s) =>
            sum + (obs.prices[s] ?? 0) * (obs.holdings[s] ?? 0), obs.cash);
        for (const symbol of selectedSymbols) {
            const price = obs.prices[symbol] ?? 0;
            const qty = obs.holdings[symbol] ?? 0;
            const val = price * qty;
            const weight = navOfSelected > 0 ? (val / navOfSelected * 100) : 0;
            tbody.innerHTML += `
                    <tr>
                        <td>${symbol}</td>
                        <td>$${price.toFixed(2)}</td>
                        <td>${qty.toFixed(2)} units</td>
                        <td class="${val > 0 ? 'positive' : 'neutral'}">$${val.toLocaleString(undefined, { minimumFractionDigits: 2 })}</td>
                        <td>
                            <div class="weight-bar">
                                <div class="weight-track">
                                    <div class="weight-fill" style="width:${Math.min(weight, 100).toFixed(1)}%"></div>
                                </div>
                                <span class="weight-pct">${weight.toFixed(1)}%</span>
                            </div>
                        </td>
                    </tr>`;
        }
    }

    function updatePriceTicker(obs) {
        const ticker = document.getElementById('priceTicker');
        ticker.innerHTML = '';
        for (const [sym, price] of Object.entries(obs.prices)) {
            ticker.innerHTML += `
                <div class="ticker-row">
                    <span class="ticker-symbol">${sym}</span>
                    <span class="ticker-price">$${price.toFixed(2)}</span>
                </div>`;
        }
    }

    function updateChart() {
        chart.data.labels = portfolioHistory.map(p => `S${p.step}`);
        chart.data.datasets[0].data = portfolioHistory.map(p => p.value);
        chart.update('none');
    }

    // ── Action Button Toggle ──
    document.querySelectorAll('.action-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.action-btn').forEach(b => {
                b.classList.remove('active-buy', 'active-hold', 'active-sell');
            });
            selectedAction = parseInt(btn.dataset.action);
            if (selectedAction === 1) btn.classList.add('active-buy');
            else if (selectedAction === 0) btn.classList.add('active-hold');
            else if (selectedAction === 2) btn.classList.add('active-sell');
        });
    });

    // ── Event Listeners ──
    document.getElementById('resetBtn').addEventListener('click', resetEnv);
    document.getElementById('executeTradeBtn').addEventListener('click', executeTrade);
    document.getElementById('baselineBtn').addEventListener('click', runBaseline);
    document.getElementById('refreshBtn').addEventListener('click', fetchState);

    // ── Init — don't auto-reset, show blank until user configures ──
    // resetEnv() is called only when user clicks Reset or Apply Config
});
