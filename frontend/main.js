const SENTINEL = -1;

let state = {
    name: 'options'
};

const algorithms = [
    {
        id: 'BruteForce',
        name: 'Brute Force',
        parameters: []
    }, {
        id: 'HillClimbing',
        name: 'Hill Climbing',
        parameters: [
            {
                id: 'neighbors',
                name: 'Number of Neighbors',
                type: 'number',
                default: 20
            }, {
                id: 'restarts',
                name: 'Number of Restarts',
                type: 'number',
                default: 5
            }
        ]
    }, {
        id: 'SimulatedAnnealing',
        name: 'Simulated Annealing',
        parameters: []
    }, {
        id: 'Genetic',
        name: 'Genetic Algorithm',
        parameters: [
            {
                id: 'population',
                name: 'Population Size',
                type: 'number',
                default: 10
            }, {
                id: 'plateau',
                name: 'Plateau Iterations',
                type: 'number',
                default: 20,
            }, {
                id: 'neighbors',
                name: 'Number of Neighbors',
                type: 'number',
                default: 3
            }, {
                id: 'sample',
                name: 'Tournament Sample Size',
                type: 'number',
                default: 2
            }
        ]
    }
];

async function getOptions() {
    const response = await backend({
        type: 'option-request'
    });

    state = {
        name: 'options',
        instances: response.instances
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
const algorithmParameters = document.querySelector('#algorithm-parameters');
const runAlgorithm = document.querySelector('#run-algorithm');
const runTime = document.querySelector('#run-time');
const runScore = document.querySelector('#run-score');
const runEvolution = document.querySelector('#run-evolution');


async function draw() {
    if (state.name == 'options') {
        for (const instance of state.instances) {
            const option = document.createElement('option');
            option.value = instance;
            option.innerText = instance;
            instanceSelect.appendChild(option);
        }

        for (const algorithm of algorithms) {
            const option = document.createElement('input');
            if (algorithm.id === state.selectedAlgorithm) {
                option.checked = true;
            }
            option.id = algorithm.id
            option.value = algorithm.id;
            option.name = 'algorithm';
            option.type = 'radio';
            algorithmSelect.appendChild(option);

            const label = document.createElement('label');
            label.for = algorithm.id;
            label.innerText = algorithm.name;
            algorithmSelect.appendChild(label);

            option.addEventListener('change', function () {
                algorithmParameters.replaceChildren();

                // Draw the parameter options
                if (algorithm.parameters.length === 0) {
                    const p = document.createElement('p');
                    p.innerText = 'No parameters';
                    algorithmParameters.appendChild(p);
                }

                for (const param of algorithm.parameters) {
                    const input = document.createElement('input');
                    input.id = param.id;
                    input.name = param.id;
                    input.type = param.type;
                    input.value = param.default;
                    algorithmParameters.appendChild(input);

                    const label = document.createElement('label');
                    label.for = param.id;
                    label.innerText = param.name;
                    algorithmParameters.appendChild(label);
                }
            });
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

    const algorithmId = document.querySelector('input[name="algorithm"]:checked').value;
    const algorithm = algorithms.find(a => a.id === algorithmId);
    const instance = instanceSelect.value;
    const parameters = {};
    for (const parameter of algorithm.parameters) {
        const input = document.getElementById(parameter.id);
        parameters[parameter.id] = input.value;
    }

    formButton.classList.add('d-none');
    loadingSpinner.classList.remove('d-none');

    run(instance, {
        name: algorithm.id,
        parameters
    });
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
