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
        parameters: [
            {
                id: 'temperature',
                name: 'Initial Temperature',
                type: 'number',
                step: 'any',
                default: 25
            }, {
                id: 'cooling',
                name: 'Cooling Factor',
                type: 'number',
                step: 'any',
                default: 0.99
            }, {
                id: 'tolerance',
                name: "Temperature Tolerance",
                type: 'number',
                step: 'any',
                default: 1e-3
            }
        ]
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
