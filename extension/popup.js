const API_BASE = "http://127.0.0.1:8013";
let isRunning = false;

// Mermaid initialization
mermaid.initialize({ startOnLoad: false, theme: 'dark', fontFamily: 'Inter' });

document.getElementById('startBtn').addEventListener('click', startSimulation);

async function startSimulation() {
    if (isRunning) return;
    const desc = document.getElementById('missionDesc').value;
    isRunning = true;
    document.getElementById('startBtn').innerText = "Running...";
    document.getElementById('memoryStream').innerHTML = '';

    try {
        await fetch(`${API_BASE}/reset`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ task_id: 'hard', project_description: desc })
        });
        
        loop();
    } catch (e) {
        console.error(e);
        addMemory("Error connecting to server", "Ensure BuildGenie-RL is running locally on port 8013.", "Connection Failed", true);
        isRunning = false;
        document.getElementById('startBtn').innerText = "Launch";
    }
}

async function loop() {
    while (isRunning) {
        // Pacing
        await new Promise(r => setTimeout(r, 2000));

        try {
            const recRes = await fetch(`${API_BASE}/recommend`);
            const recData = await recRes.json();
            
            const stepRes = await fetch(`${API_BASE}/step-extension`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ action: recData.recommendation })
            });
            const data = await stepRes.json();

            updateUI(data);

            if (data.done) {
                isRunning = false;
                document.getElementById('startBtn').innerText = "Launch";
                addMemory("Project Completed", "Terminal trajectory reached.", "Evaluation Done");
            }
        } catch (e) {
            console.error(e);
            isRunning = false;
        }
    }
}

function updateUI(data) {
    const state = data.state;
    
    // Metrics
    const healthVal = document.getElementById('val-health');
    const healthBar = document.getElementById('bar-health');
    if (state.system_reliability > 0.7) {
        healthVal.innerText = "Solid"; healthVal.style.color = "var(--green)"; healthBar.style.background = "var(--green)";
    } else {
        healthVal.innerText = "Strained"; healthVal.style.color = "var(--yellow)"; healthBar.style.background = "var(--yellow)";
    }
    healthBar.style.width = `${state.system_reliability * 100}%`;

    document.getElementById('val-budget').innerText = `$${Math.round(state.budget_remaining / 1000)}k`;
    document.getElementById('bar-budget').style.width = `${(state.budget_remaining / 500000) * 100}%`;

    // Memory
    if (data.info.memory_node) {
        addMemory(data.info.memory_node.what, data.info.memory_node.why, data.info.memory_node.impact);
    }

    // Mermaid
    renderMermaid(state);
}

function addMemory(what, why, impact, isError = false) {
    const stream = document.getElementById('memoryStream');
    const div = document.createElement('div');
    div.className = 'memory-entry';
    div.innerHTML = `
        <div class="entry-what">${what}</div>
        <div class="entry-why">${why}</div>
        <div class="entry-impact" style="${isError ? 'color: var(--red)' : ''}">${impact}</div>
    `;
    stream.insertBefore(div, stream.firstChild);
}

function renderMermaid(state) {
    let def = `graph LR\n  A[Gateway] --> B[Database]\n`;
    if (state.scalability_score > 0.4) def = `graph LR\n  A[Gateway] --> C[Cache] --> B[Database]\n`;
    if (state.scalability_score > 0.7) def = `graph LR\n  A[Gateway] --> Q[Kafka] --> W[Worker] --> B[Database]\n`;
    
    def += `  classDef default fill:#18181b,stroke:#3b82f6,color:#fff;\n`;

    const container = document.getElementById('mermaidContainer');
    mermaid.render('extGraph', def).then(res => {
        container.innerHTML = res.svg;
    }).catch(e => console.warn(e));
}
