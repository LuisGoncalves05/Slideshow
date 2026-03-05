import { useEffect, useRef, useState } from "react";
import Start from "./components/Start";
import Instances from "./components/Instances";

type StartState = {
  name: 'start'
}

type InstancesState = {
  name: 'instances',
  instances: string[]
}

type State = StartState | InstancesState;

export default function App() {
  const ws = useRef<WebSocket>(null);
  const [state, setState] = useState<State>({
    name: 'start'
  });

  function getInstances() {
    console.log('here')
    ws.current!.onmessage = (e) => {
      const data = JSON.parse(e.data);
      if (data.type === 'error') console.error('An error occured');
      else if (data.type === 'instance-list') {
        setState({
          name: 'instances',
          instances: data.instances
        });
      }
    };

    console.log('not here')

    ws.current!.send(JSON.stringify({
      type: 'instance-request'
    }));
  }

  useEffect(() => {
    ws.current = new WebSocket("ws://localhost:8765");

    ws.current.onopen = () => getInstances();;
    ws.current.onclose = () => console.log("Disconnected");

    return () => ws.current!.close();
  }, []);

  const sendMessage = () => {
    ws.current!.send(JSON.stringify({
      type: 'instance-request'
    }));
  };

  if (state.name == 'start') return <Start />
  return <Instances />
}
