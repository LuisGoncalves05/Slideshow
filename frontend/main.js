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

async function run() {
    const response = await backend({
        type: 'run-request',
        instance: 'a',
        algorithm: {
            name: 'simmulated-annealing',
            temperature: 0.05,
            coolingRate: 0.5
        }
    });

    state = {
        name: 'run-result',
        instance: response.instance,
        instaceDetails: response.instanceDetails,
        results: response.results
    }

    draw();
}

async function draw() {
    if (state.name == 'start') document.body.innerText = 'start';
    else if (state.name == 'instances') document.body.innerText = 'instances: ' + state.instances.join(', ');
    else if (state.name == 'run-result') document.body.innerText = `run result: ${state.results.score} (${state.results.time}s)`;
}

waitForWebSocket().then(() => getInstances());
