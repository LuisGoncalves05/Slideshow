let state = {
    name: 'loading'
};

async function getOptions() {
    const response = await backend({
        type: 'option-request'
    });

    state = {
        name: 'options',
        instances: response.instances,
        algorithms
    }

    draw();
}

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
