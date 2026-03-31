const SENTINEL = -1;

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
        instance: response.instance,
        statistics: response.statistics
    };

    draw();
}

const optionsSection = document.querySelector('#options');
const runResultSection = document.querySelector('#result');
const runForm = document.querySelector('#options form');
const formButton = document.querySelector('#options button');
const loadingSpinner = document.querySelector('#options .spinner-grow');
const doneButton = document.querySelector('#options button:nth-of-type(2)');
const instanceSelect = document.querySelector('#instance-select');
const algorithmSelect = document.querySelector('#algorithm-select');
const runAlgorithm = document.querySelector('#run-algorithm');
const runTime = document.querySelector('#run-time');
const runScore = document.querySelector('#run-score');
const runEvolution = document.querySelector('#run-evolution');


async function draw() {
    if (state.name == 'options') {
        if (instanceSelect.options.length === 0 && algorithmSelect.options.length === 0) {
            for (const instance of state.instances) {
                const option = document.createElement('option');
                option.value = instance;
                option.innerText = instance;
                instanceSelect.appendChild(option);
            }

            let first = true;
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
        }
    } else if (state.name == 'run-result') {
        loadingSpinner.classList.add('d-none');
        doneButton.classList.remove('d-none');
        runResultSection.classList.remove('d-none');
        runScore.innerText = state.statistics.solution.score;
        runTime.innerText = state.statistics.time.toFixed(2);

        const chart = createLineChart(state.statistics.time, state.statistics.evolution);

        doneButton.addEventListener('click', function () {
            state.name = 'options';
            doneButton.classList.add('d-none');
            runResultSection.classList.add('d-none');
            chart.destroy();
            formButton.classList.remove('d-none');
            draw();
        })
    }
}

waitForWebSocket().then(() => getOptions());
runForm.addEventListener('submit', (e) => {
    e.preventDefault();

    const instance = instanceSelect.value;
    const algorithm = {
        name: algorithmSelect.value,
        parameters: {} // TODO make parameters usable
    }

    formButton.classList.add('d-none');
    loadingSpinner.classList.remove('d-none');

    run(instance, algorithm);
});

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
