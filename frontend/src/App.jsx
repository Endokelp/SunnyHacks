import React from 'react';
import Header from './components/Header';
import { Routes, Route } from 'react-router-dom';
import Home from './pages/Home';
import About from './pages/About';
import ScrollToAnchor from './components/ScrollToAnchor';

const App = () => {
  return (
    <div className="min-h-screen flex flex-col">
      <ScrollToAnchor />
      <Header />

      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/about" element={<About />} />
      </Routes>

      {/* footer / status bar - persists across pages */}
      <footer className="mt-auto bg-charcoal-dark/95 border-t border-bronze/10 px-6 h-10 flex items-center justify-between text-[9px] uppercase tracking-[0.2em] text-vellum/30 z-50">
        <div className="flex items-center gap-4">
          <span className="flex items-center gap-1.5"><span className="w-1.5 h-1.5 rounded-full bg-green-500/50" /> System Operational</span>
          <span>Inference Engine: Active</span>
        </div>
        <div>
          &copy; 2026 Medieval Marginalia Explorer &bull; SunnyHacks Hackathon Submission
        </div>
      </footer>
    </div>
  );
};

export default App;
