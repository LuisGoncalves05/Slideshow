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
        instance: 'a',
        instaceDetails: response.instanceDetails,
        results: response.results
    }

    draw();
}

const startSection = document.querySelector('#start');
const optionsSection = document.querySelector('#options');
const runResultSection = document.querySelector('#result');
const runForm = document.querySelector('#options form');
const instanceSelect = document.querySelector('#instance-select');
const algorithmSelect = document.querySelector('#algorithm-select');
const runScore = document.querySelector('#run-score');
const runTime = document.querySelector('#run-time');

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
        runScore.innerText = state.results.score;
        runTime.innerText = state.results.time;
    }
}

waitForWebSocket().then(() => getOptions());
runForm.addEventListener('submit', (e) => {
    e.preventDefault();

    instance = instanceSelect.value;
    algorithm = {
        name: algorithmSelect.value,
        parameters: {}
    }
        
    run(instance, algorithm);
});
