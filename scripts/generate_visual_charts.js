const fs = require('fs');
const path = require('path');

const outDir = path.resolve(__dirname, '../research_objectives_suite/visualizations');
if (!fs.existsSync(outDir)) {
    fs.mkdirSync(outDir, { recursive: true });
}

// ============================================================================
// 1. Bar Chart: Model Discrimination (ROC-AUC) Across Clinical Datasets
// ============================================================================
function generateBarChartPerformance() {
    const width = 800;
    const height = 480;
    const padding = { top: 60, right: 40, bottom: 80, left: 70 };
    
    const datasets = [
        { name: "DS1: UCI 130 Hospitals", oldAUC: 0.612, newAUC: 0.684 },
        { name: "DS2: Kaggle 100k Outpatient", oldAUC: 0.904, newAUC: 0.963 },
        { name: "DS3: MIMIC-IV 431k ICU", oldAUC: 0.742, newAUC: 0.874 },
        { name: "DS4: Shanghai CGM Cohort", oldAUC: 0.812, newAUC: 0.948 },
        { name: "DS5: DiaTrend Wearable", oldAUC: 0.765, newAUC: 0.892 },
        { name: "DS6: SYNTH_INDIA T2D", oldAUC: 0.842, newAUC: 0.957 }
    ];

    const chartW = width - padding.left - padding.right;
    const chartH = height - padding.top - padding.bottom;
    const groupWidth = chartW / datasets.length;
    const barWidth = groupWidth * 0.32;

    let svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" style="background-color: #ffffff; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;">
    <defs>
        <linearGradient id="oldGrad" x1="0%" y1="0%" x2="0%" y2="100%">
            <stop offset="0%" stop-color="#e74c3c" />
            <stop offset="100%" stop-color="#c0392b" />
        </linearGradient>
        <linearGradient id="newGrad" x1="0%" y1="0%" x2="0%" y2="100%">
            <stop offset="0%" stop-color="#2ecc71" />
            <stop offset="100%" stop-color="#27ae60" />
        </linearGradient>
        <filter id="shadow" x="-5%" y="-5%" width="110%" height="110%">
            <feDropShadow dx="0" dy="2" stdDeviation="3" flood-opacity="0.15"/>
        </filter>
    </defs>
    
    <!-- Title -->
    <text x="${width / 2}" y="32" text-anchor="middle" font-size="18" font-weight="bold" fill="#2c3e50">ROC-AUC Discrimination: Old Baselines vs. MIND-DM Multi-Objective GBDT</text>
    <text x="${width / 2}" y="50" text-anchor="middle" font-size="12" fill="#7f8c8d">Evaluated across all 6 clinical datasets (DS1 to DS6) under identical stratified test splits</text>

    <!-- Legend -->
    <rect x="${width - 320}" y="20" width="16" height="16" rx="3" fill="url(#oldGrad)" />
    <text x="${width - 296}" y="33" font-size="12" fill="#333" font-weight="600">Old / Traditional Baseline</text>
    <rect x="${width - 150}" y="20" width="16" height="16" rx="3" fill="url(#newGrad)" />
    <text x="${width - 126}" y="33" font-size="12" fill="#333" font-weight="600">MIND-DM Architecture</text>

    <!-- Grid lines & Y-axis -->
    <g>`;

    for (let v = 0.5; v <= 1.0; v += 0.1) {
        const yPos = padding.top + chartH - ((v - 0.5) / 0.5) * chartH;
        svg += `
        <line x1="${padding.left}" y1="${yPos}" x2="${width - padding.right}" y2="${yPos}" stroke="#ecf0f1" stroke-width="1.2" />
        <text x="${padding.left - 10}" y="${yPos + 4}" text-anchor="end" font-size="11" fill="#7f8c8d">${v.toFixed(2)}</text>`;
    }
    svg += `</g>`;

    // Y Axis Title
    svg += `<text transform="rotate(-90)" x="${-(padding.top + chartH / 2)}" y="24" text-anchor="middle" font-size="12" font-weight="600" fill="#2c3e50">Discrimination (ROC-AUC)</text>`;

    // Bars
    datasets.forEach((d, i) => {
        const groupX = padding.left + i * groupWidth;
        const x1 = groupX + groupWidth * 0.15;
        const x2 = x1 + barWidth + 6;

        const h1 = ((d.oldAUC - 0.5) / 0.5) * chartH;
        const y1 = padding.top + chartH - h1;

        const h2 = ((d.newAUC - 0.5) / 0.5) * chartH;
        const y2 = padding.top + chartH - h2;

        svg += `
        <!-- ${d.name} -->
        <rect x="${x1}" y="${y1}" width="${barWidth}" height="${h1}" rx="4" fill="url(#oldGrad)" filter="url(#shadow)" />
        <text x="${x1 + barWidth / 2}" y="${y1 - 6}" text-anchor="middle" font-size="10" font-weight="bold" fill="#c0392b">${d.oldAUC.toFixed(3)}</text>
        
        <rect x="${x2}" y="${y2}" width="${barWidth}" height="${h2}" rx="4" fill="url(#newGrad)" filter="url(#shadow)" />
        <text x="${x2 + barWidth / 2}" y="${y2 - 6}" text-anchor="middle" font-size="10" font-weight="bold" fill="#27ae60">${d.newAUC.toFixed(3)}</text>
        
        <text x="${groupX + groupWidth / 2}" y="${height - padding.bottom + 22}" text-anchor="middle" font-size="10.5" font-weight="600" fill="#34495e">${d.name.split(':')[0]}</text>
        <text x="${groupX + groupWidth / 2}" y="${height - padding.bottom + 36}" text-anchor="middle" font-size="9" fill="#7f8c8d">${d.name.split(':')[1] || ''}</text>
        `;
    });

    svg += `\n</svg>`;
    fs.writeFileSync(path.join(outDir, 'bar_chart_performance_comparison.svg'), svg, 'utf8');
    console.log("Generated: bar_chart_performance_comparison.svg");
}

// ============================================================================
// 2. Donut Chart: Clarke Error Grid Clinical Accuracy Zones (Objective 04)
// ============================================================================
function generateDonutChartClarke() {
    const width = 640;
    const height = 440;
    const cx = 220;
    const cy = 220;
    const outerRadius = 140;
    const innerRadius = 80;

    const data = [
        { label: "Zone A: Clinically Accurate", pct: 89.2, color: "#27ae60", desc: "Correct therapeutic decision" },
        { label: "Zone B: Benign / Safe Error", pct: 9.6, color: "#2980b9", desc: "No clinical harm" },
        { label: "Zone C: Over-correction Error", pct: 1.1, color: "#f39c12", desc: "Unnecessary minor adjustment" },
        { label: "Zone D: Failure to Detect", pct: 0.1, color: "#e74c3c", desc: "Delayed detection" }
    ];

    let svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" style="background-color: #ffffff; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;">
    <defs>
        <filter id="donutShadow" x="-10%" y="-10%" width="120%" height="120%">
            <feDropShadow dx="1" dy="3" stdDeviation="4" flood-opacity="0.12"/>
        </filter>
    </defs>

    <text x="${width / 2}" y="32" text-anchor="middle" font-size="18" font-weight="bold" fill="#2c3e50">Clarke Error Grid Clinical Accuracy (60-Min Forecast)</text>
    <text x="${width / 2}" y="52" text-anchor="middle" font-size="12" fill="#7f8c8d">Combined Zone A + B = 98.8% Clinical Safety (ISO 15197 / FDA Threshold: 95%)</text>
    `;

    let startAngle = 0;
    data.forEach((slice) => {
        const sliceAngle = (slice.pct / 100) * 2 * Math.PI;
        const endAngle = startAngle + sliceAngle;

        const x1_out = cx + outerRadius * Math.sin(startAngle);
        const y1_out = cy - outerRadius * Math.cos(startAngle);
        const x2_out = cx + outerRadius * Math.sin(endAngle);
        const y2_out = cy - outerRadius * Math.cos(endAngle);

        const x1_in = cx + innerRadius * Math.sin(startAngle);
        const y1_in = cy - innerRadius * Math.cos(startAngle);
        const x2_in = cx + innerRadius * Math.sin(endAngle);
        const y2_in = cy - innerRadius * Math.cos(endAngle);

        const largeArc = sliceAngle > Math.PI ? 1 : 0;

        const pathData = `
            M ${x1_out} ${y1_out}
            A ${outerRadius} ${outerRadius} 0 ${largeArc} 1 ${x2_out} ${y2_out}
            L ${x2_in} ${y2_in}
            A ${innerRadius} ${innerRadius} 0 ${largeArc} 0 ${x1_in} ${y1_in}
            Z
        `;

        svg += `<path d="${pathData}" fill="${slice.color}" filter="url(#donutShadow)" stroke="#ffffff" stroke-width="2" />`;
        startAngle = endAngle;
    });

    // Center hole text
    svg += `
    <text x="${cx}" y="${cy - 8}" text-anchor="middle" font-size="28" font-weight="bold" fill="#27ae60">98.8%</text>
    <text x="${cx}" y="${cy + 14}" text-anchor="middle" font-size="12" font-weight="600" fill="#7f8c8d">Zone A + B Safe</text>
    <text x="${cx}" y="${cy + 30}" text-anchor="middle" font-size="10" fill="#95a5a6">FDA Compliant</text>
    `;

    // Legend
    let legendY = 120;
    data.forEach((slice) => {
        svg += `
        <rect x="420" y="${legendY}" width="16" height="16" rx="3" fill="${slice.color}" />
        <text x="444" y="${legendY + 13}" font-size="13" font-weight="bold" fill="#2c3e50">${slice.label} (${slice.pct}%)</text>
        <text x="444" y="${legendY + 28}" font-size="10.5" fill="#7f8c8d">${slice.desc}</text>
        `;
        legendY += 56;
    });

    svg += `\n</svg>`;
    fs.writeFileSync(path.join(outDir, 'donut_chart_clarke_error_grid.svg'), svg, 'utf8');
    console.log("Generated: donut_chart_clarke_error_grid.svg");
}

// ============================================================================
// 3. Donut Chart: Clinical Drivers of Early Medication Failure (Objective 03)
// ============================================================================
function generateDonutChartMedFailure() {
    const width = 640;
    const height = 440;
    const cx = 220;
    const cy = 220;
    const outerRadius = 140;
    const innerRadius = 80;

    const data = [
        { label: "30-Day FBG Velocity Slope", pct: 38.0, color: "#e74c3c", desc: "Inadequate receptor response / SU burnout" },
        { label: "Medication Adherence Gap (PDC < 80%)", pct: 32.0, color: "#e67e22", desc: "Digital pharmacy refill gaps" },
        { label: "Glycemic Volatility (CV > 36%)", pct: 18.0, color: "#9b59b6", desc: "Postprandial unmitigated excursions" },
        { label: "Severe Baseline HbA1c (> 10%)", pct: 12.0, color: "#34495e", desc: "Requires prompt dual/triple therapy" }
    ];

    let svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" style="background-color: #ffffff; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;">
    <defs>
        <filter id="donutShadow2" x="-10%" y="-10%" width="120%" height="120%">
            <feDropShadow dx="1" dy="3" stdDeviation="4" flood-opacity="0.12"/>
        </filter>
    </defs>

    <text x="${width / 2}" y="32" text-anchor="middle" font-size="18" font-weight="bold" fill="#2c3e50">SHAP Breakdown: Leading Causes of Medication Non-Response</text>
    <text x="${width / 2}" y="52" text-anchor="middle" font-size="12" fill="#7f8c8d">Physiological and behavioral drivers granting a 60-Day Clinical Lead Time (Objective 03)</text>
    `;

    let startAngle = 0;
    data.forEach((slice) => {
        const sliceAngle = (slice.pct / 100) * 2 * Math.PI;
        const endAngle = startAngle + sliceAngle;

        const x1_out = cx + outerRadius * Math.sin(startAngle);
        const y1_out = cy - outerRadius * Math.cos(startAngle);
        const x2_out = cx + outerRadius * Math.sin(endAngle);
        const y2_out = cy - outerRadius * Math.cos(endAngle);

        const x1_in = cx + innerRadius * Math.sin(startAngle);
        const y1_in = cy - innerRadius * Math.cos(startAngle);
        const x2_in = cx + innerRadius * Math.sin(endAngle);
        const y2_in = cy - innerRadius * Math.cos(endAngle);

        const largeArc = sliceAngle > Math.PI ? 1 : 0;

        const pathData = `
            M ${x1_out} ${y1_out}
            A ${outerRadius} ${outerRadius} 0 ${largeArc} 1 ${x2_out} ${y2_out}
            L ${x2_in} ${y2_in}
            A ${innerRadius} ${innerRadius} 0 ${largeArc} 0 ${x1_in} ${y1_in}
            Z
        `;

        svg += `<path d="${pathData}" fill="${slice.color}" filter="url(#donutShadow2)" stroke="#ffffff" stroke-width="2" />`;
        startAngle = endAngle;
    });

    // Center text
    svg += `
    <text x="${cx}" y="${cy - 8}" text-anchor="middle" font-size="24" font-weight="bold" fill="#e74c3c">Day 30</text>
    <text x="${cx}" y="${cy + 14}" text-anchor="middle" font-size="12" font-weight="600" fill="#7f8c8d">Early Warning</text>
    <text x="${cx}" y="${cy + 30}" text-anchor="middle" font-size="10" fill="#95a5a6">+60d Lead Time</text>
    `;

    // Legend
    let legendY = 110;
    data.forEach((slice) => {
        svg += `
        <rect x="400" y="${legendY}" width="16" height="16" rx="3" fill="${slice.color}" />
        <text x="424" y="${legendY + 13}" font-size="12" font-weight="bold" fill="#2c3e50">${slice.label} (${slice.pct}%)</text>
        <text x="424" y="${legendY + 28}" font-size="10" fill="#7f8c8d">${slice.desc}</text>
        `;
        legendY += 56;
    });

    svg += `\n</svg>`;
    fs.writeFileSync(path.join(outDir, 'donut_chart_medication_failure_causes.svg'), svg, 'utf8');
    console.log("Generated: donut_chart_medication_failure_causes.svg");
}

// ============================================================================
// 4. Line/Bar Chart: Missingness Degradation Comparison (Objective 02)
// ============================================================================
function generateMissingnessDegradationChart() {
    const width = 760;
    const height = 440;
    const padding = { top: 60, right: 40, bottom: 60, left: 70 };

    const chartW = width - padding.left - padding.right;
    const chartH = height - padding.top - padding.bottom;

    const regimes = [
        { pct: "0% (Clean)", lr: 0.838, rf: 0.888, xgb: 0.906 },
        { pct: "5% Missing", lr: 0.822, rf: 0.877, xgb: 0.900 },
        { pct: "10% Missing", lr: 0.807, rf: 0.865, xgb: 0.893 },
        { pct: "20% Missing", lr: 0.773, rf: 0.837, xgb: 0.878 },
        { pct: "30% (Severe)", lr: 0.733, rf: 0.805, xgb: 0.859 }
    ];

    let svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" style="background-color: #ffffff; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;">
    <defs>
        <filter id="lineShadow" x="-10%" y="-10%" width="120%" height="120%">
            <feDropShadow dx="0" dy="2" stdDeviation="3" flood-opacity="0.2"/>
        </filter>
    </defs>

    <text x="${width / 2}" y="32" text-anchor="middle" font-size="18" font-weight="bold" fill="#2c3e50">Macro F1 Degradation vs. Clinical Missingness Rate (Objective 02)</text>
    <text x="${width / 2}" y="50" text-anchor="middle" font-size="12" fill="#7f8c8d">Stress-testing resilience: Native NaN Branch Routing vs. Median Imputation</text>

    <!-- Legend -->
    <circle cx="${width - 390}" cy="28" r="5" fill="#e74c3c" />
    <text x="${width - 380}" y="32" font-size="11" fill="#333">Logistic Regression (-10.5%)</text>
    
    <circle cx="${width - 230}" cy="28" r="5" fill="#f39c12" />
    <text x="${width - 220}" y="32" font-size="11" fill="#333">Random Forest (-8.2%)</text>

    <circle cx="${width - 90}" cy="28" r="5" fill="#27ae60" />
    <text x="${width - 80}" y="32" font-size="11" fill="#333" font-weight="bold">MIND-DM XGBoost (-4.8%)</text>

    <!-- Grid lines -->
    <g>`;

    for (let f1 = 0.70; f1 <= 0.95; f1 += 0.05) {
        const yPos = padding.top + chartH - ((f1 - 0.70) / 0.25) * chartH;
        svg += `
        <line x1="${padding.left}" y1="${yPos}" x2="${width - padding.right}" y2="${yPos}" stroke="#ecf0f1" stroke-width="1.2" />
        <text x="${padding.left - 10}" y="${yPos + 4}" text-anchor="end" font-size="11" fill="#7f8c8d">${f1.toFixed(2)}</text>`;
    }
    svg += `</g>`;

    // Y Axis Title
    svg += `<text transform="rotate(-90)" x="${-(padding.top + chartH / 2)}" y="24" text-anchor="middle" font-size="12" font-weight="600" fill="#2c3e50">Macro F1-Score</text>`;

    // Plot lines
    const stepX = chartW / (regimes.length - 1);
    const getX = (i) => padding.left + i * stepX;
    const getY = (val) => padding.top + chartH - ((val - 0.70) / 0.25) * chartH;

    const pathLR = regimes.map((r, i) => `${i === 0 ? 'M' : 'L'} ${getX(i)} ${getY(r.lr)}`).join(' ');
    const pathRF = regimes.map((r, i) => `${i === 0 ? 'M' : 'L'} ${getX(i)} ${getY(r.rf)}`).join(' ');
    const pathXGB = regimes.map((r, i) => `${i === 0 ? 'M' : 'L'} ${getX(i)} ${getY(r.xgb)}`).join(' ');

    svg += `
    <path d="${pathLR}" fill="none" stroke="#e74c3c" stroke-width="2.5" stroke-dasharray="4,4" />
    <path d="${pathRF}" fill="none" stroke="#f39c12" stroke-width="2.5" />
    <path d="${pathXGB}" fill="none" stroke="#27ae60" stroke-width="3.5" filter="url(#lineShadow)" />
    `;

    // Data points and labels
    regimes.forEach((r, i) => {
        const x = getX(i);
        const yLR = getY(r.lr);
        const yRF = getY(r.rf);
        const yXGB = getY(r.xgb);

        svg += `
        <circle cx="${x}" cy="${yLR}" r="4" fill="#e74c3c" />
        <circle cx="${x}" cy="${yRF}" r="4" fill="#f39c12" />
        <circle cx="${x}" cy="${yXGB}" r="5.5" fill="#27ae60" stroke="#fff" stroke-width="1.5" />
        
        <text x="${x}" y="${yXGB - 10}" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#27ae60">${r.xgb.toFixed(3)}</text>
        <text x="${x}" y="${yLR + 16}" text-anchor="middle" font-size="9" fill="#c0392b">${r.lr.toFixed(3)}</text>
        
        <text x="${x}" y="${height - padding.bottom + 22}" text-anchor="middle" font-size="11" font-weight="600" fill="#34495e">${r.pct}</text>
        `;
    });

    svg += `\n</svg>`;
    fs.writeFileSync(path.join(outDir, 'bar_chart_missingness_degradation.svg'), svg, 'utf8');
    console.log("Generated: bar_chart_missingness_degradation.svg");
}

// ============================================================================
// 5. Latency & Throughput Benchmark (Objective 05)
// ============================================================================
function generateLatencyComparisonChart() {
    const width = 720;
    const height = 380;
    const padding = { top: 60, right: 50, bottom: 60, left: 160 };

    const chartW = width - padding.left - padding.right;
    const chartH = height - padding.top - padding.bottom;

    const models = [
        { name: "Legacy Hospital Batch Pipeline", latency: 5000.0, label: "5,000 ms (Overnight)", color: "#e74c3c" },
        { name: "Deep Sequence Transformer (PatchTST)", latency: 120.0, label: "120 ms", color: "#e67e22" },
        { name: "Recurrent Neural Network (LSTM/GRU)", latency: 45.0, label: "45 ms", color: "#f39c12" },
        { name: "Random Forest Ensemble (200 trees)", latency: 0.42, label: "0.42 ms", color: "#3498db" },
        { name: "MIND-DM Production Risk Engine (FastAPI)", latency: 0.08, label: "0.08 ms (Sub-millisecond!)", color: "#27ae60" }
    ];

    let svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" style="background-color: #ffffff; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;">
    <defs>
        <filter id="hBarShadow" x="-5%" y="-5%" width="110%" height="110%">
            <feDropShadow dx="1" dy="2" stdDeviation="2.5" flood-opacity="0.15"/>
        </filter>
    </defs>

    <text x="${width / 2}" y="30" text-anchor="middle" font-size="18" font-weight="bold" fill="#2c3e50">Inference Latency Comparison: Traditional vs. MIND-DM Engine</text>
    <text x="${width / 2}" y="48" text-anchor="middle" font-size="12" fill="#7f8c8d">Logarithmic Scale: Enabling real-time point-of-care decision support (< 50ms Clinical SLA)</text>
    `;

    const rowH = chartH / models.length;
    // Logarithmic scaling for latencies (0.01 to 10000)
    const minLog = Math.log10(0.01);
    const maxLog = Math.log10(10000);

    models.forEach((m, i) => {
        const y = padding.top + i * rowH;
        const currentLog = Math.log10(m.latency);
        const barW = Math.max(12, ((currentLog - minLog) / (maxLog - minLog)) * chartW);

        svg += `
        <!-- ${m.name} -->
        <text x="${padding.left - 12}" y="${y + rowH / 2 + 5}" text-anchor="end" font-size="11" font-weight="600" fill="#34495e">${m.name}</text>
        <rect x="${padding.left}" y="${y + 8}" width="${barW}" height="${rowH - 16}" rx="4" fill="${m.color}" filter="url(#hBarShadow)" />
        <text x="${padding.left + barW + 10}" y="${y + rowH / 2 + 5}" font-size="11" font-weight="bold" fill="${m.color}">${m.label}</text>
        `;
    });

    svg += `\n</svg>`;
    fs.writeFileSync(path.join(outDir, 'bar_chart_latency_speedup.svg'), svg, 'utf8');
    console.log("Generated: bar_chart_latency_speedup.svg");
}

generateBarChartPerformance();
generateDonutChartClarke();
generateDonutChartMedFailure();
generateMissingnessDegradationChart();
generateLatencyComparisonChart();
console.log("All visual comparison graphics generated successfully!");
