import { createRoot } from 'react-dom/client';
import { useState, useEffect } from 'react';
import WrenAvatar3D from '../../../worldofaiagent/packages/ui/src/kocco/WrenAvatar3D';
import { emitWren } from '../../../worldofaiagent/packages/ui/src/kocco/events';

function Stage() {
  const [mood, setMood] = useState<any>('idle');
  useEffect(() => { (window as any).__setMood = setMood; (window as any).__emit = emitWren; (window as any).__ready = true; }, []);
  return <div id="k" style={{ width: 400, height: 400 }}><WrenAvatar3D mood={mood} size={400} active onUnavailable={() => { (window as any).__unavailable = true; }} maxDpr={1} /></div>;
}
createRoot(document.getElementById('root')!).render(<Stage />);
