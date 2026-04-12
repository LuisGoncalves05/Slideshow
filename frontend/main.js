const runOptions = document.querySelector('#run-options');
const instanceSelect = document.querySelector('#instance-select');
const algorithmSelect = document.querySelector('#algorithm-select');
const algorithmParameters = document.querySelector('#algorithm-parameters');
const runButton = document.querySelector('#options button');
const runTabButton = document.querySelector('#run-tab');

const noResultsSection = document.querySelector('#no-results');
const noComparisonSection = document.querySelector('#no-comparison');
const loadingSection = document.querySelector('#loading');
const slideshowVisualizationSection = document.querySelector('#slideshow-visualization');
const slideshowVisualizationText = document.querySelector('h3:has(+ #slideshow-visualization)');
const slideshowVisualizationLabel = document.querySelector('label[for="slideshow-visualization"]');
const slideshowVisualizationGradientLabel = document.querySelector('#gradient-label');
const runResultSection = document.querySelector('#results');
const runScore = document.querySelector('#run-score');
const runTime = document.querySelector('#run-time');
const runEvolution = document.querySelector('#run-evolution');
const downloadButton = document.querySelector('#download');
let canvas = null;

const compareOptions = document.querySelector('#compare-options');
const compareResults = document.querySelector('#compare-results');
const compareButton = document.querySelector('#compare-button');
const file1 = document.querySelector('#file-1');
const file2 = document.querySelector('#file-2');

const compareSection = document.querySelector('#compare');
const evolutionCompare = document.querySelector('#compare canvas');
const algorithm1Name = document.querySelector('#algorithm-1');
const algorithm2Name = document.querySelector('#algorithm-2');
const time1 = document.querySelector('#time-1');
const time2 = document.querySelector('#time-2');
const score1 = document.querySelector('#score-1');
const score2 = document.querySelector('#score-2');

waitForWebSocket().then(() => getOptions());
runOptions.addEventListener('submit', (e) => {
    e.preventDefault();
    collectOptionsAndRun();
});
downloadButton.addEventListener('click', (e) => {
    e.preventDefault();
    downloadResults();
});
compareButton.addEventListener('click', (e) => {
    e.preventDefault();
    compare();
    compareOptions.reset();
});
runTabButton.addEventListener('click', (e) => {
    e.preventDefault();
    compareOptions.reset();
    getOptions();
});
file1.addEventListener('change', async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const content = await file.text();
    const statistics = JSON.parse(content);
    addStatistics1(statistics);
});
file2.addEventListener('change', async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const content = await file.text();
    const statistics = JSON.parse(content);
    addStatistics2(statistics);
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
    else if (state.name == 'compare') drawCompare();
}

function clear() {
    runOptions.classList.add('d-none');
    instanceSelect.replaceChildren();
    algorithmSelect.replaceChildren();
    algorithmParameters.classList.add('d-none');
    compareOptions.classList.add('d-none');
    noResultsSection.classList.add('d-none');
    noComparisonSection.classList.add('d-none');
    loadingSection.classList.add('d-none');
    runResultSection.classList.add('d-none');
    compareSection.classList.add('d-none');
    if (canvas) canvas.destroy();
}

function drawLoading() {
    // Nothing to draw here
    return;
}

function drawOptions() {
    runOptions.classList.remove('d-none');

    for (const instance of state.instances) {
        const option = document.createElement('option');
        option.value = instance;
        option.innerText = instance;
        instanceSelect.appendChild(option);
    }
    instanceSelect.value = state.instance || state.instances[0];

    for (const algorithm of state.algorithms) {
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

    const slideshow = state.statistics.solution.slideshow;
    createSlideshowVisualization(slideshowVisualizationSection, slideshow);

    const points = getPoints(state.statistics.time, state.statistics.evolution);
    canvas = createLineChart(points);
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
        if (parameter.step) input.step = parameter.step;
        input.value = parameter.value ?? parameter.default;
        input.classList.add('form-control');
        parameterDiv.appendChild(input);
    }
}

function drawCompare() {
    compareOptions.classList.remove('d-none');

    if (state.statistics1 && state.statistics2) {
        compareSection.classList.remove('d-none');

        algorithm1Name.innerText = state.statistics1.algorithm;
        algorithm2Name.innerText = state.statistics2.algorithm;
        time1.innerText = state.statistics1.time.toFixed(2) + 's';
        time2.innerText = state.statistics2.time.toFixed(2) + 's';
        score1.innerText = state.statistics1.solution.score;
        score2.innerText = state.statistics2.solution.score;

        const points1 = getPoints(state.statistics1.time, state.statistics1.evolution);
        const points2 = getPoints(state.statistics2.time, state.statistics2.evolution);
        canvas = createDoubleLineChart(points1, points2);
    } else {
        noComparisonSection.classList.remove('d-none');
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

// Value used to indicate different runs of algorithms with restarts.
const SENTINEL = -1;

function getPoints(time, values) {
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
    let t = 0;
    let delta = time / (values.length - count) * 1e3;
    for (let i = 0; i < values.length; i++) {
        times.push(t.toFixed(4));
        if (values[i] !== null) {
            t += delta;
        }
    }

    if (length > 100) {
        // Downsample to 100 points for better performance.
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

    return data.map((v, i) => ({
        x: times[i],
        y: v
    }));
}

function createSlideshowVisualization(container, slideshow) {
    container.replaceChildren();
    if (slideshow.length > 100) {
        slideshowVisualizationText.innerText = 'Slideshow Visualization is not available for slideshows with more than 100 slides.';
        slideshowVisualizationLabel.classList.add('d-none');
        return;
    } else {
        slideshowVisualizationText.innerText = 'Slideshow Visualization of Final Solution:';
        slideshowVisualizationLabel.classList.remove('d-none');
    }

    // Calculate the transition waste for each pair of slides.
    let previous_tags = slideTags(slideshow[0]);
    let transition_waste = [];
    let transition_tags = [];
    let transition_tooltips = [];
    for (let i = 1; i < slideshow.length; i++) {
        const tags = slideTags(slideshow[i]);
        const tags_in_common = tags.filter(t => previous_tags.includes(t)).length;
        const tags_only_in_previous = previous_tags.filter(t => !tags.includes(t)).length;
        const tags_only_in_current = tags.filter(t => !previous_tags.includes(t)).length;

        const max = Math.max(tags_in_common, tags_only_in_previous, tags_only_in_current);
        const min = Math.min(tags_in_common, tags_only_in_previous, tags_only_in_current);
        const waste = max - min;

        transition_waste.push(waste);
        transition_tags.push(previous_tags.length + tags.length);
        transition_tooltips.push(`<p><b>Transition from slide ${i - 1} to slide ${i}:</b> <br>${waste} wasted tags of ${tags_only_in_current + tags_only_in_previous} total tags</p><p>Tags in common: ${tags_in_common}<br>Tags only in slide ${i - 1}: ${tags_only_in_previous}<br>Tags only in slide ${i}: ${tags_only_in_current}</p>`);
        previous_tags = tags;
    }

    // Set colors for each slide based on the transition waste.
    let previous_color = new Color("#dedede");
    const no_waste_color = new Color("#dedede");
    const max_waste_color = new Color("#e77000");
    slideshowVisualizationGradientLabel.style.backgroundImage = `linear-gradient(to right, ${no_waste_color.toString()} 0%, ${max_waste_color.toString()} 100%)`;
    const color_range = no_waste_color.range(max_waste_color);
    for (let i = 0; i < transition_waste.length; i++) {
        const waste = transition_waste[i];
        const number_tags = transition_tags[i];
        const proportional_waste = (waste / number_tags).toFixed(4);

        const s = document.createElement('div');
        let color = color_range(proportional_waste);

        s.style.backgroundImage = `linear-gradient(to right, ${previous_color.toString()} 0%, ${color.toString()} 100%)`;
        s.dataset.bsToggle = 'tooltip';
        s.dataset.bsPlacement = 'right';
        s.dataset.bsHtml = 'true';
        s.title = transition_tooltips[i];
        container.appendChild(s);
        previous_color = color;
    }

    // Last slide.
    const s = document.createElement('div');
    s.style.backgroundImage = `linear-gradient(to right, ${previous_color.toString()} 0%, #dedede 100%)`;
    container.appendChild(s);

    const tooltipTriggerList = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    tooltipTriggerList.forEach(el => new bootstrap.Tooltip(el));
}

function slideTags(slide) {
    if (slide.type === 'H') return slide.photo.tags;
    return [...slide.left.tags, ...slide.right.tags];
}

function createLineChart(points) {
    canvas = runEvolution;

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

function createDoubleLineChart(points1, points2) {
    const canvas = evolutionCompare;
    return new Chart(canvas, {
        type: 'line',
        data: {
            datasets: [{
                label: 'Algorithm 1',
                data: points1,
                spanGaps: false,
                borderColor: '#286c93',
                backgroundColor: '#286c93',
            }, {
                label: 'Algorithm 2',
                data: points2,
                spanGaps: false,
                borderColor: '#d47a27',
                backgroundColor: '#d47a27',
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
            },
            plugins: {
                legend: {
                    display: false,
                }
            }
        }
    });
}
