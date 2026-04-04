const options = document.querySelector('#options form');
const instanceSelect = document.querySelector('#instance-select');
const algorithmSelect = document.querySelector('#algorithm-select');
const algorithmParameters = document.querySelector('#algorithm-parameters');
const runButton = document.querySelector('#options button');

const noResultsSection = document.querySelector('#no-results');
const loadingSection = document.querySelector('#loading');
const runResultSection = document.querySelector('#results');
const runScore = document.querySelector('#run-score');
const runTime = document.querySelector('#run-time');
const runEvolution = document.querySelector('#run-evolution');
const downloadButton = document.querySelector('#download');
let canvas = null;

waitForWebSocket().then(() => getOptions());
options.addEventListener('submit', (e) => {
    e.preventDefault();
    collectOptionsAndRun();
});
downloadButton.addEventListener('click', (e) => {
    e.preventDefault();
    downloadResults();
});


function collectOptionsAndRun() {
    const instance = instanceSelect.value;

    const algorithm = state.algorithms.find(a => a.id === algorithmSelect.value);
    const parameters = [];
    for (const parameter of algorithm.parameters) {
        const input = document.getElementById(parameter.id);
        parameters.push({
            ...parameter,
            value: input.value
        });
    }

    run(instance, {
        ...algorithm,
        parameters
    });
}

function draw() {
    clear();
    if (state.name == 'loading') drawLoading();
    else if (state.name == 'options') drawOptions();
    else if (state.name == 'running') drawRunning();
    else if (state.name == 'run-result') drawRunResult();
}

function clear() {
    instanceSelect.replaceChildren();
    algorithmSelect.replaceChildren();
    algorithmParameters.classList.add('d-none');
    noResultsSection.classList.add('d-none');
    loadingSection.classList.add('d-none');
    runResultSection.classList.add('d-none');
    if (canvas) canvas.destroy();
}

function drawLoading() {
    // Nothing to draw here
    return;
}

function drawOptions() {
    for (const instance of state.instances) {
        const option = document.createElement('option');
        option.value = instance;
        option.innerText = instance;
        instanceSelect.appendChild(option);
    }
    instanceSelect.value = state.instance || state.instances[0];

    for (const algorithm of algorithms) {
        // Let's use selects instead of options
        const option = document.createElement('option');
        option.value = algorithm.id;
        option.innerText = algorithm.name;
        algorithmSelect.appendChild(option);
    }
    algorithmSelect.value = state.algorithm ? state.algorithm.id : state.algorithms[0].id;

    drawAlgorithmParameters(state.algorithm || state.algorithms[0]);

    algorithmSelect.addEventListener('change', (e) => {
        const algorithm = state.algorithms.find(a => a.id === e.target.value);
        drawAlgorithmParameters(algorithm);
    });

    if (state.name == 'options') noResultsSection.classList.remove('d-none');
}

function drawRunning() {
    drawOptions();
    loadingSection.classList.remove('d-none');
}

function drawRunResult() {
    drawOptions();

    runResultSection.classList.remove('d-none');
    runScore.innerText = state.statistics.solution.score;
    runTime.innerText = state.statistics.time.toFixed(2);

    canvas = createLineChart(state.statistics.time, state.statistics.evolution);
}

function drawAlgorithmParameters(algorithm) {
    algorithmParameters.classList.add('d-none');
    if (algorithm.parameters.length === 0) return;

    algorithmParameters.classList.remove('d-none');
    const parameterDiv = algorithmParameters.children[1];

    parameterDiv.replaceChildren();
    for (const parameter of algorithm.parameters) {
        const label = document.createElement('label');
        label.for = parameter.id;
        label.innerText = parameter.name;
        label.classList.add('form-text');
        parameterDiv.appendChild(label);

        const input = document.createElement('input');
        input.id = parameter.id;
        input.name = parameter.id;
        input.type = parameter.type;
        input.value = parameter.default;
        input.classList.add('form-control');
        parameterDiv.appendChild(input);
    }
}

function downloadResults() {
    const content = JSON.stringify(state.statistics);

    // This is a little trick to trigger the download of the content. We create
    // a temporary anchor that points to the file and force a download.

    const blob = new Blob([content], { type: 'application/json' });
    const url = URL.createObjectURL(blob);

    const a = document.createElement('a');
    a.href = url;
    a.download = `results_${state.instance}_${state.algorithm.id}.json`;
    document.body.appendChild(a);
    a.click();

    document.body.removeChild(a);
}

// Value used to indicate different runs of algorithms with restarts
const SENTINEL = -1;

function createLineChart(time, values) {
    const canvas = document.querySelector("canvas");
    let length = values.length;
    let data = values
    let count = 0;
    for (let i = 0; i < values.length; i++) {
        if (values[i] === SENTINEL) {
            values[i] = null;
            count++;
        }
    }

    let times = [];
    let t = 0; let delta = time / (values.length - count) * 1e3;
    for (let i = 0; i < values.length; i++) {
        times.push(t.toFixed(4));
        if (values[i] !== null) {
            t += delta;
        }
    }

    if (length > 100) {
        // downsample to 100 points for better performance
        const step = Math.ceil(length / 100);
        const lastIndex = data[data.length - 1];

        const newData = [];
        const newTimes = [];
        for (let i = 0; i < data.length - 1; i++) {
            if (i % step === 0 || data[i] === null) {
                newData.push(data[i]);
                newTimes.push(times[i]);
            }
        }

        newData.push(lastIndex);
        newTimes.push((time * 1e3).toFixed(4));

        data = newData
        times = newTimes
    }

    const points = data.map((v, i) => ({
        x: times[i],
        y: v
    }));


    const maxY = Math.max(...points.map(p => p !== null ? p.y : -1));
    let first = true;
    const pointColors = points.map(function (p) {
        if (p.y === maxY && first) {
            first = false;
            return 'rgba(157, 127, 212, 0.8)';
        }

        return 'rgba(75, 192, 192, 0.4)';
    });

    return new Chart(canvas, {
        type: 'line',
        data: {
            labels: times,
            datasets: [{
                label: 'Score',
                data: points,
                pointBackgroundColor: pointColors,
                spanGaps: false
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    type: 'linear',
                    title: {
                        display: true,
                        text: 'Time (ms)'
                    }
                },

                y: {
                    beginAtZero: true
                }
            }
        }
    });
}
