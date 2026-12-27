import React from 'react';
import { createRoot } from 'react-dom/client';
import App from './App.jsx';
import './styles/template1.css';

createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);

