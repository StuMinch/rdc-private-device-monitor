import React, { useState } from 'react';
import Dashboard from './components/Dashboard';
import Settings from './components/Settings';
import { LayoutGrid, Settings as SettingsIcon } from 'lucide-react';

function App() {
  const [view, setView] = useState('dashboard');

  return (
    <div className="app-container">
      <nav className="navbar">
        <div className="nav-content">
          <div className="brand">
            <span className="brand-text">Sauce<span className="brand-accent">Monitor</span></span>
          </div>
          <div className="nav-links">
            <button
              onClick={() => setView('dashboard')}
              className={`nav-btn ${view === 'dashboard' ? 'active' : ''}`}
            >
              <LayoutGrid size={18} /> Dashboard
            </button>
            <button
              onClick={() => setView('settings')}
              className={`nav-btn ${view === 'settings' ? 'active' : ''}`}
            >
              <SettingsIcon size={18} /> Settings
            </button>
          </div>
        </div>
      </nav>

      <main className="main-content">
        {view === 'dashboard' ? <Dashboard /> : <Settings />}
      </main>
    </div>
  );
}

export default App;
