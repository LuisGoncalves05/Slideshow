let state = {
    name: 'start'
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
        instance: response["instance"],
        statistics: response["statistics"]
    }

    draw();
}

const startSection = document.querySelector('#start');
const optionsSection = document.querySelector('#options');
const runResultSection = document.querySelector('#result');
const runForm = document.querySelector('#options form');
const instanceSelect = document.querySelector('#instance-select');
const algorithmSelect = document.querySelector('#algorithm-select');
const runAlgorithm = document.querySelector('#run-algorithm');
const runTime = document.querySelector('#run-time');
const runSolution = document.querySelector('#run-solution');
const runEvolution = document.querySelector('#run-evolution');


async function draw() {
    startSection.style.display = 'none';
    optionsSection.style.display = 'none';
    runResultSection.style.display = 'none';

    if (state.name == 'start') startSection.style.display = 'block';
    else if (state.name == 'options') {
        optionsSection.style.display = 'block';
        for (const instance of state.instances) {
            const option = document.createElement('option');
            option.value = instance;
            option.innerText = instance;
            instanceSelect.appendChild(option);
        }
        for (const algorithm of state.algorithms) {
            const option = document.createElement('option');
            option.value = algorithm;
            option.innerText = algorithm;
            algorithmSelect.appendChild(option);
        }
    } else if (state.name == 'run-result') {
        runResultSection.style.display = 'block';
        runAlgorithm.innerText = state.statistics.algorithm;
        runTime.innerText = state.statistics.time;
        runSolution.innerText = JSON.stringify(state.statistics.solution, null, 0);
        runEvolution.innerText = JSON.stringify(state.statistics.evolution, null, 0);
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
        
    run(instance, algorithm);
});
