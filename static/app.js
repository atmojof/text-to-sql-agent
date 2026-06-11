document.addEventListener('DOMContentLoaded', () => {
    // UI Elements
    const queryForm = document.getElementById('query-form');
    const queryInput = document.getElementById('query-input');
    const clearInputBtn = document.getElementById('clear-input');
    const terminalSection = document.getElementById('terminal-section');
    const terminalBody = document.getElementById('terminal-body');
    const terminalToggleBtn = document.getElementById('terminal-toggle-btn');
    const errorBanner = document.getElementById('error-banner');
    const errorMsg = errorBanner.querySelector('.error-message');
    const resultsWorkspace = document.getElementById('results-workspace');
    const sqlCode = document.getElementById('sql-code');
    const copySqlBtn = document.getElementById('copy-sql-btn');
    const schemaCatalog = document.getElementById('schema-catalog');
    const resetDbBtn = document.getElementById('reset-db-btn');
    const insightsBody = document.getElementById('insights-body');
    
    // Visualization Tabs
    const tabButtons = document.querySelectorAll('.v-tab');
    const tabPanes = document.querySelectorAll('.tab-pane');
    
    // Chart Pane Elements
    const chartContainer = document.getElementById('chart-container');
    const kpiContainer = document.getElementById('kpi-container');
    const kpiValue = document.getElementById('kpi-value');
    const kpiLabel = document.getElementById('kpi-label');
    const noChartMsg = document.getElementById('no-chart-msg');
    const ctx = document.getElementById('analytics-chart').getContext('2d');
    
    let activeChart = null;
    let schemaCache = null;

    // Load initial database schema
    fetchSchema();

    // Toggle Input clear button visibility
    queryInput.addEventListener('input', () => {
        clearInputBtn.style.display = queryInput.value ? 'block' : 'none';
    });

    // Clear input handler
    clearInputBtn.addEventListener('click', () => {
        queryInput.value = '';
        clearInputBtn.style.display = 'none';
        queryInput.focus();
    });

    // Tab switcher
    tabButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            tabButtons.forEach(b => b.classList.remove('active'));
            tabPanes.forEach(p => p.classList.remove('active'));
            
            btn.classList.add('active');
            const targetPane = document.getElementById(btn.getAttribute('data-tab'));
            targetPane.classList.add('active');
        });
    });

    // Suggestion pills click
    document.querySelectorAll('.suggestion-pill').forEach(pill => {
        pill.addEventListener('click', () => {
            const query = pill.getAttribute('data-query');
            queryInput.value = query;
            clearInputBtn.style.display = 'block';
            
            // Auto submit
            queryForm.dispatchEvent(new Event('submit'));
        });
    });

    // Copy SQL Query button
    copySqlBtn.addEventListener('click', () => {
        const code = sqlCode.textContent;
        navigator.clipboard.writeText(code).then(() => {
            const originalText = copySqlBtn.innerHTML;
            copySqlBtn.innerHTML = '<i class="fa-solid fa-check"></i> Copied!';
            copySqlBtn.style.color = '#10b981';
            setTimeout(() => {
                copySqlBtn.innerHTML = originalText;
                copySqlBtn.style.color = '';
            }, 2000);
        });
    });

    // Reset Database handler
    resetDbBtn.addEventListener('click', async () => {
        if (!confirm('Are you sure you want to reset the SQLite database to its default seed data?')) {
            return;
        }
        
        resetDbBtn.disabled = true;
        resetDbBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Resetting...';
        
        try {
            const response = await fetch('/api/reset', { method: 'POST' });
            const data = await response.json();
            if (response.ok) {
                // Show a successful flash in the console if visible
                writeTerminalLog('SYSTEM', 'Database reset command received. Re-initializing sqlite seed...', 'warning');
                writeTerminalLog('SUCCESS', 'SQLite tables successfully seeded with 60+ transaction values.', 'success');
                alert('Database successfully reset and seeded!');
                fetchSchema(); // Refresh schema tree
            } else {
                alert('Reset failed: ' + data.detail);
            }
        } catch (err) {
            alert('Reset failed: ' + err.message);
        } finally {
            resetDbBtn.disabled = false;
            resetDbBtn.innerHTML = '<i class="fa-solid fa-rotate-left"></i> Reset DB';
        }
    });

    // Form Submission
    queryForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const queryText = queryInput.value.trim();
        if (!queryText) return;

        // Reset workspace views
        errorBanner.style.display = 'none';
        resultsWorkspace.style.display = 'none';
        terminalSection.style.display = 'block';
        terminalBody.innerHTML = '';
        
        // Disable search controls
        const submitBtn = queryForm.querySelector('button[type="submit"]');
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<i class="fa-solid fa-circle-notch fa-spin"></i> Processing';

        writeTerminalLog('USER', `Received NLP query request: "${queryText}"`, 'info');
        
        try {
            const response = await fetch('/api/query', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query: queryText })
            });
            
            const data = await response.json();
            
            // Animate reasoning logs sequentially
            await playThoughts(data.thoughts || ['Processing request...']);

            if (!response.ok || data.error) {
                const errorText = data.error || 'Query failed. Please refine your question.';
                showError(errorText);
                return;
            }

            if (!data.sql) {
                // Translator could not map the query
                showError('Query translation failed. Try utilizing suggested queries or schema structures.');
                insightsBody.innerHTML = marked.parse(data.insights);
                resultsWorkspace.style.display = 'grid';
                // Hide visualization/SQL panes since query translation failed
                document.querySelector('.sql-card').style.display = 'none';
                document.querySelector('.visualizer-card').style.display = 'none';
                return;
            }

            // Restore SQL and Visualizer visibility in case it was hidden
            document.querySelector('.sql-card').style.display = 'block';
            document.querySelector('.visualizer-card').style.display = 'block';

            // Show results
            displayResults(data);

        } catch (err) {
            showError('Network error connecting to analyst server. Ensure server is active: ' + err.message);
        } finally {
            submitBtn.disabled = false;
            submitBtn.innerHTML = '<span>Run Query</span> <i class="fa-solid fa-arrow-right"></i>';
        }
    });

    // Helper: Write log line to terminal
    function writeTerminalLog(prompt, message, type = 'info') {
        const line = document.createElement('div');
        line.className = `terminal-line ${type}`;
        
        const promptSpan = document.createElement('span');
        promptSpan.className = 'terminal-prompt';
        promptSpan.textContent = `[${prompt}] >`;
        
        const msgSpan = document.createElement('span');
        msgSpan.className = 'terminal-text';
        msgSpan.textContent = message;
        
        line.appendChild(promptSpan);
        line.appendChild(msgSpan);
        terminalBody.appendChild(line);
        terminalBody.scrollTop = terminalBody.scrollHeight;
    }

    // Helper: Delay function
    const delay = ms => new Promise(res => setTimeout(res, ms));

    // Helper: Animate thoughts list
    async function playThoughts(thoughts) {
        for (let i = 0; i < thoughts.length; i++) {
            const logText = thoughts[i];
            let type = 'info';
            let label = 'AGENT';
            
            if (logText.includes('ERROR')) {
                type = 'error';
                label = 'ERROR';
            } else if (logText.includes('WARNING')) {
                type = 'warning';
                label = 'WARN';
            } else if (logText.includes('successfully') || logText.includes('complete')) {
                type = 'success';
                label = 'SUCCESS';
            } else if (logText.includes('SQL:')) {
                label = 'SQL_GEN';
            }
            
            writeTerminalLog(label, logText, type);
            await delay(180); // Micro-animations delay
        }
        // Append blinking cursor at end
        const cursorLine = document.createElement('div');
        cursorLine.className = 'terminal-line';
        cursorLine.innerHTML = '<span class="terminal-prompt">[AWAIT] ></span> <span class="terminal-cursor"></span>';
        terminalBody.appendChild(cursorLine);
        terminalBody.scrollTop = terminalBody.scrollHeight;
    }

    // Helper: Fetch database schema and render sidebar
    async function fetchSchema() {
        try {
            const response = await fetch('/api/schema');
            const schema = await response.json();
            schemaCache = schema;
            renderSchema(schema);
        } catch (err) {
            schemaCatalog.innerHTML = `
                <div class="error-message" style="color: var(--danger); font-size: 0.75rem; padding: 10px;">
                    <i class="fa-solid fa-circle-xmark"></i> Failed to load database metadata.
                </div>
            `;
        }
    }

    // Helper: Render schema catalog UI
    function renderSchema(schema) {
        schemaCatalog.innerHTML = '';
        
        Object.keys(schema).forEach(tableName => {
            const columns = schema[tableName];
            
            const node = document.createElement('div');
            node.className = 'table-schema-node';
            
            const header = document.createElement('div');
            header.className = 'table-schema-header';
            header.innerHTML = `
                <span><i class="fa-solid fa-table" style="color: var(--primary-hover); margin-right: 8px;"></i>${tableName}</span>
                <i class="fa-solid fa-chevron-down chevron"></i>
            `;
            
            const columnsContainer = document.createElement('div');
            columnsContainer.className = 'table-schema-columns';
            
            columns.forEach(col => {
                let keyIcon = '';
                if (col.pk) {
                    keyIcon = '<i class="fa-solid fa-key col-key-icon pk" title="Primary Key"></i> ';
                } else if (col.fk) {
                    keyIcon = `<i class="fa-solid fa-link col-key-icon fk" title="Foreign Key to ${col.fk.to_table}.${col.fk.to_column}"></i> `;
                }
                
                const colRow = document.createElement('div');
                colRow.className = 'col-schema-row';
                colRow.innerHTML = `
                    <span class="col-name-container">${keyIcon}${col.name}</span>
                    <span class="col-type-badge">${col.type}</span>
                `;
                columnsContainer.appendChild(colRow);
            });
            
            node.appendChild(header);
            node.appendChild(columnsContainer);
            schemaCatalog.appendChild(node);
            
            // Click to toggle columns list accordion
            header.addEventListener('click', () => {
                node.classList.toggle('expanded');
            });
        });
    }

    // Helper: Show error banner
    function showError(message) {
        errorMsg.textContent = message;
        errorBanner.style.display = 'flex';
    }

    // Helper: Display SQL, raw tables, Chart.js, and Markdown insights
    function displayResults(data) {
        // Set SQL Query text
        sqlCode.textContent = formatSQL(data.sql);
        
        // Render raw data table
        const table = document.getElementById('results-table');
        const thead = table.querySelector('thead');
        const tbody = table.querySelector('tbody');
        
        thead.innerHTML = '';
        tbody.innerHTML = '';
        
        if (data.columns && data.columns.length > 0) {
            // Render Headers
            const trHead = document.createElement('tr');
            data.columns.forEach(col => {
                const th = document.createElement('th');
                th.textContent = col;
                trHead.appendChild(th);
            });
            thead.appendChild(trHead);
            
            // Render Rows
            data.results.forEach(row => {
                const trRow = document.createElement('tr');
                data.columns.forEach(col => {
                    const td = document.createElement('td');
                    const val = row[col];
                    // Format number values beautifully
                    if (typeof val === 'number') {
                        if (col.toLowerCase().includes('amount') || col.toLowerCase().includes('revenue') || col.toLowerCase().includes('price')) {
                            td.textContent = '$' + val.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
                        } else if (Number.isInteger(val)) {
                            td.textContent = val.toString();
                        } else {
                            td.textContent = val.toLocaleString('en-US', { maximumFractionDigits: 4 });
                        }
                    } else {
                        td.textContent = val !== null ? val.toString() : 'NULL';
                    }
                    trRow.appendChild(td);
                });
                tbody.appendChild(trRow);
            });
        }
        
        // Render Chart or KPI
        renderVisualization(data.chart);
        
        // Render Narrative insights
        insightsBody.innerHTML = marked.parse(data.insights);
        
        // Display Workspace container
        resultsWorkspace.style.display = 'grid';
    }

    // Helper: Formats basic SQL commands to read nicely on code blocks
    function formatSQL(sql) {
        if (!sql) return '';
        return sql
            .replace(/\b(SELECT|FROM|JOIN|ON|WHERE|GROUP BY|ORDER BY|LIMIT|SUM|AVG|COUNT)\b/g, '\n$1')
            .trim();
    }

    // Helper: Renders Chart.js configurations
    function renderVisualization(chartData) {
        // Destroy existing chart instance
        if (activeChart) {
            activeChart.destroy();
            activeChart = null;
        }
        
        // Reset element views
        chartContainer.style.display = 'none';
        kpiContainer.style.display = 'none';
        noChartMsg.style.display = 'none';
        
        const type = chartData.type;
        
        if (type === 'none') {
            noChartMsg.style.display = 'flex';
            // Auto switch tab to raw table view if no chart exists
            document.querySelector('.v-tab[data-tab="table-view"]').click();
        } 
        else if (type === 'kpi') {
            kpiContainer.style.display = 'flex';
            const targetVal = chartData.values[0];
            const isMonetary = chartData.labels[0].toLowerCase().includes('revenue') || 
                               chartData.labels[0].toLowerCase().includes('transaction') ||
                               chartData.labels[0].toLowerCase().includes('amount') || 
                               chartData.labels[0].toLowerCase().includes('price');
            
            kpiLabel.textContent = chartData.labels[0].replace(/_/g, ' ');
            
            // Count up KPI animation
            animateKPICounter(targetVal, isMonetary);
            document.querySelector('.v-tab[data-tab="chart-view"]').click();
        } 
        else {
            chartContainer.style.display = 'block';
            
            const labels = chartData.labels;
            const values = chartData.values;
            const labelName = (chartData.label_name || 'Value').replace(/_/g, ' ');
            
            // Build gradients for standard chart canvases
            let backgroundColors = [];
            let borderColors = [];
            
            if (type === 'pie') {
                backgroundColors = [
                    'rgba(139, 92, 246, 0.65)', // purple
                    'rgba(6, 182, 212, 0.65)',  // cyan
                    'rgba(16, 185, 129, 0.65)', // green
                    'rgba(245, 158, 11, 0.65)', // orange
                    'rgba(239, 68, 68, 0.65)'   // red
                ];
                borderColors = [
                    '#8b5cf6', '#06b6d4', '#10b981', '#f59e0b', '#ef4444'
                ];
            } else {
                // Create neon primary to accent cyan gradient
                const grad = ctx.createLinearGradient(0, 0, 0, 300);
                grad.addColorStop(0, 'rgba(139, 92, 246, 0.7)');
                grad.addColorStop(1, 'rgba(6, 182, 212, 0.15)');
                backgroundColors = grad;
                borderColors = '#8b5cf6';
            }
            
            const config = {
                type: type === 'line' ? 'line' : (type === 'pie' ? 'pie' : 'bar'),
                data: {
                    labels: labels,
                    datasets: [{
                        label: labelName,
                        data: values,
                        backgroundColor: backgroundColors,
                        borderColor: borderColors,
                        borderWidth: type === 'line' ? 3 : 1,
                        tension: type === 'line' ? 0.35 : 0,
                        fill: type === 'line' ? {
                            target: 'origin',
                            above: 'rgba(139, 92, 246, 0.08)'
                        } : false
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: type === 'pie',
                            labels: {
                                color: '#9ca3af',
                                font: { family: 'Inter', size: 11 }
                            }
                        },
                        tooltip: {
                            padding: 12,
                            titleFont: { family: 'Inter', weight: 'bold' },
                            bodyFont: { family: 'Inter' },
                            callbacks: {
                                label: function(context) {
                                    let label = context.dataset.label || '';
                                    if (label) label += ': ';
                                    
                                    const val = context.parsed.y !== undefined ? context.parsed.y : context.parsed;
                                    if (labelName.toLowerCase().includes('revenue') || labelName.toLowerCase().includes('amount') || labelName.toLowerCase().includes('price')) {
                                        label += '$' + val.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
                                    } else {
                                        label += val.toLocaleString('en-US');
                                    }
                                    return label;
                                }
                            }
                        }
                    },
                    scales: type === 'pie' ? {} : {
                        x: {
                            grid: { color: 'rgba(255, 255, 255, 0.04)' },
                            ticks: {
                                color: '#9ca3af',
                                font: { family: 'Inter', size: 10 }
                            }
                        },
                        y: {
                            grid: { color: 'rgba(255, 255, 255, 0.04)' },
                            ticks: {
                                color: '#9ca3af',
                                font: { family: 'Inter', size: 10 },
                                callback: function(value) {
                                    if (labelName.toLowerCase().includes('revenue') || labelName.toLowerCase().includes('amount') || labelName.toLowerCase().includes('price')) {
                                        return '$' + value.toLocaleString('en-US');
                                    }
                                    return value.toLocaleString('en-US');
                                }
                            }
                        }
                    }
                }
            };
            
            activeChart = new Chart(ctx, config);
            document.querySelector('.v-tab[data-tab="chart-view"]').click();
        }
    }

    // Helper: KPI counter animation
    function animateKPICounter(target, isMonetary) {
        let current = 0;
        const duration = 1000; // 1s
        const steps = 60;
        const increment = target / steps;
        const interval = duration / steps;
        
        const timer = setInterval(() => {
            current += increment;
            if (current >= target) {
                current = target;
                clearInterval(timer);
            }
            
            if (isMonetary) {
                kpiValue.textContent = '$' + current.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
            } else {
                kpiValue.textContent = Math.round(current).toLocaleString('en-US');
            }
        }, interval);
    }
});
