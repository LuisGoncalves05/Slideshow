let ws = new WebSocket("ws://localhost:8765");


function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}

async function waitForWebSocket() {
    while (ws.readyState !== WebSocket.OPEN) {
        if (ws.readyState === WebSocket.CLOSED || ws.readyState === WebSocket.CLOSING) {
            ws = new WebSocket("ws://localhost:8765");
        }
        await sleep(100);
    }
}

async function backend(data) {
    // Create a promise that will resolve when the answer is received
    const messagePromise = new Promise((resolve) => {
        // Single-use message handler
        ws.onmessage = (e) => {
            const data = JSON.parse(e.data);
            if (data.type === 'error') console.error('An error occured');
            else resolve(data);
            ws.onmessage = null;
        };
    });

    // Send the data to the server
    ws.send(JSON.stringify(data));

    // Wait for the message to be received and return the result
    return await messagePromise;
}
