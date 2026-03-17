let state = {
    name: 'options'
};

async function getOptions() {
    const response = await backend({
        type: 'option-request'
    });

    state = {
        name: 'options',
        instances: response.instances,
        algorithms: response.algorithms
    }

    draw();
}

async function run(instance, algorithm) {
    const response = await backend({
        type: 'run-request',
        instance,
        algorithm
    });

    state = {
        name: 'run-result',
        instance: 'a',
        instanceDetails: response.instanceDetails,
        results: response.results
    }

    draw();
}

const optionsSection = document.querySelector('#options');
const runResultSection = document.querySelector('#result');
const runForm = document.querySelector('#options form');
const formButton = document.querySelector('#options button');
const loadingSpinner = document.querySelector('#options .spinner-grow');
const doneButton = document.querySelector('#options button.disabled');
const instanceSelect = document.querySelector('#instance-select');
const algorithmSelect = document.querySelector('#algorithm-select');
const runScore = document.querySelector('#run-score');
const runTime = document.querySelector('#run-time');

async function draw() {
    if (state.name == 'options') {
        let first = true;
        for (const instance of state.instances) {
            const option = document.createElement('option');
            option.value = instance;
            option.innerText = instance;
            instanceSelect.appendChild(option);
        }
        for (const algorithm of state.algorithms) {
            const option = document.createElement('option');
            if (first) {
                option.selected = true;
                first = false;
            }
            option.value = algorithm;
            option.innerText = algorithm;
            option.classList.add('mt-1');
            option.classList.add('rounded');
            algorithmSelect.appendChild(option);
        }
    } else if (state.name == 'run-result') {
        loadingSpinner.classList.add('d-none');
        doneButton.classList.remove('d-none');
        runResultSection.classList.remove('d-none');
        runScore.innerText = state.results.score;
        runTime.innerText = state.results.time;

        let data = state.results.evolution;
        createLineChart(state.results.time, data);
    }
}

waitForWebSocket().then(() => getOptions());
runForm.addEventListener('submit', (e) => {
    e.preventDefault();

    let instance = instanceSelect.value;
    let algorithm = {
        name: algorithmSelect.value,
        parameters: {}
    }

    formButton.classList.add('d-none');
    loadingSpinner.classList.remove('d-none');

    run(instance, algorithm);
});

function createLineChart(time, values) {
    const canvas = document.querySelector("canvas");
    let length = values.length;
    let data = values.map(v => v[0]);

    let times = [];
    let t = 0; let delta = time / values.length * 1e3;
    for (let i = 0; i < values.length; i++) {
        times.push(t.toFixed(4));
        t += delta;
    }

    if (length > 100) {
        // downsample to 100 points for better performance
        const step = Math.ceil(length / 100);
        const lastIndex = data[-1];
        data = data.filter((_, i) => i % step === 0);
        data.push(lastIndex);
        times = times.filter((_, i) => i % step === 0);
        times.push((time * 1e3).toFixed(4));
    }

    new Chart(canvas, {
        type: 'line',
        data: {
            labels: times,
            datasets: [{
                label: 'Score',
                data: data,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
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
