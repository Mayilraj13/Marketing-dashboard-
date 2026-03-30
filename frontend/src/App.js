import React, { useState } from 'react';
import Dashboard from './components/Dashboard';
import './App.css';

function App() {
  const [selectedPlatform, setSelectedPlatform] = useState('website'); // Default

  return (
    <div className="App">
      <header className="App-header">
        <h1>IBee Analytics Dashboard</h1>
        <nav>
          <button onClick={() => setSelectedPlatform('website')}>Website Analytics</button>
          <button onClick={() => setSelectedPlatform('facebook')}>Facebook Performance</button>
          <button onClick={() => setSelectedPlatform('linkedin')}>LinkedIn Performance</button>
        </nav>
      </header>
      <main className="App-main">
        <Dashboard selectedPlatform={selectedPlatform} />
      </main>
    </div>
  );
}

export default App;