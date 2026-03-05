import { useState, useEffect, useRef } from "react";

type State = {
    name: str,
    instances: [string],

}

export default function App() {
    const ws = useRef(null);

    useEffect(() => {
        ws.current = new WebSocket("ws://localhost:8765");

        ws.current.onopen = () => console.log("Connected");
        ws.current.onmessage = (e) => {
            const data = JSON.parse(e.data);
            if (data.type === 'error') console.error('An error occured');
            else console.log(data);
        };
        ws.current.onclose = () => console.log("Disconnected");

        return () => ws.current.close();
    }, []);

    const sendMessage = () => {
        ws.current.send(JSON.stringify({
            type: 'instance-request'
        }));
    };

    return (
        <div>
            <button onClick={sendMessage}>Send</button>
        </div>
    );
}
