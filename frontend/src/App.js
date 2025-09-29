import React from 'react';
import './App.css';
import ChatInterface from './components/ChatInterface';
import DataSourcePanel from './components/DataSourcePanel';
import ChannelPanel from './components/ChannelPanel';

function App() {
  return (
    <div className="min-h-screen bg-gray-100">
      <div className="container mx-auto p-4">
        <h1 className="text-3xl font-bold text-center mb-8 text-gray-800">
          Markopolo AI Chat Interface
        </h1>
        
        <div className="grid grid-cols-1 md:grid-cols-12 gap-4">
          {/* Sidebar with Data Sources and Channels */}
          <div className="md:col-span-3 space-y-4">
            <DataSourcePanel />
            <ChannelPanel />
          </div>
          
          {/* Main Chat Interface */}
          <div className="md:col-span-9">
            <ChatInterface />
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;