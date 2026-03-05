import { useState, useEffect, useRef } from "react";

export default function App() {
    const [messages, setMessages] = useState([]);
    const ws = useRef(null);

    useEffect(() => {
        ws.current = new WebSocket("ws://localhost:8765");

        ws.current.onopen = () => console.log("Connected");
        ws.current.onmessage = (e) => setMessages(prev => [...prev, e.data]);
        ws.current.onclose = () => console.log("Disconnected");

        return () => ws.current.close(); // cleanup on unmount
    }, []);

    const sendMessage = () => {
        ws.current.send("Hello from React!");
    };

    return (
        <div>
            <button onClick={sendMessage}>Send</button>
            {messages.map((msg, i) => <p key={i}>{msg}</p>)}
        </div>
    );
}
