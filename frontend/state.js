let state = {
    name: 'loading'
};

// Send an option request and draw screen accordingly.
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

// Send a run request and draw screen accordingly.
async function run(instance, algorithm) {
    state = {
        name: 'running',
        instances: state.instances,
        algorithms: state.algorithms,

        instance: instance,
        algorithm: algorithm
    };

    draw();

    processedParameters = {};
    for (const parameter of algorithm.parameters) {
        processedParameters[parameter.id] = parameter.value;
    }

    const response = await backend({
        type: 'run-request',
        instance,
        algorithm: {
            name: algorithm.id,
            parameters: processedParameters
        }
    });

    state = {
        name: 'run-result',
        instances: state.instances,
        algorithms: state.algorithms,

        instance: instance,
        algorithm: algorithm,
        statistics: response.statistics,
    };

    draw();
}

function compare() {
    state = {
        name: 'compare'
    };
    draw();
}

function addStatistics1(content) {
    state.statistics1 = content;
    draw();
}

function addStatistics2(content) {
    state.statistics2 = content;
    draw();
}
