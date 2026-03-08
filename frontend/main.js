let state = {
    name: 'start'
};

async function getInstances() {
    const response = await backend({
        type: 'instance-request'
    });

    state = {
        name: 'instances',
        instances: response.instances
    }

    draw();
}

async function run(instance) {
    const response = await backend({
        type: 'run-request',
        instance: instance,
        algorithm: {
            name: 'brute-force'
        }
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
const instancesSection = document.querySelector('#instances');
const runResultSection = document.querySelector('#result');
const runForm = document.querySelector('#instances form');
const instanceSelect = document.querySelector('#instances form select');
const runScore = document.querySelector('#run-score');
const runTime = document.querySelector('#run-time');

async function draw() {
    startSection.style.display = 'none';
    instancesSection.style.display = 'none';
    runResultSection.style.display = 'none';

    if (state.name == 'start') startSection.style.display = 'block';
    else if (state.name == 'instances') {
        instancesSection.style.display = 'block';
        for (const instance of state.instances) {
            const option = document.createElement('option');
            option.value = instance;
            option.innerText = instance;
            instanceSelect.appendChild(option);
        }
    }
    else if (state.name == 'run-result') {
        runResultSection.style.display = 'block';
        runScore.innerText = state.results.score;
        runTime.innerText = state.results.time;
    }
}

waitForWebSocket().then(() => getInstances());
runForm.addEventListener('submit', (e) => {
    e.preventDefault();

    instance = instanceSelect.value;
    run(instance);
});
