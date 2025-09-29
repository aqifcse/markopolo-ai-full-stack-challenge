import React, { useState, useEffect } from 'react';

const DataSourcePanel = () => {
  const [dataSources, setDataSources] = useState({});

  useEffect(() => {
    fetchDataSources();
  }, []);

  const fetchDataSources = async () => {
    try {
      const response = await fetch('http://localhost:8000/data-sources');
      const data = await response.json();
      setDataSources(data);
    } catch (error) {
      console.error('Error fetching data sources:', error);
    }
  };

  const toggleDataSource = async (sourceId) => {
    try {
      const response = await fetch(`http://localhost:8000/data-sources/${sourceId}/toggle`, {
        method: 'POST',
      });
      const data = await response.json();
      setDataSources(prev => ({
        ...prev,
        [sourceId]: data,
      }));
    } catch (error) {
      console.error('Error toggling data source:', error);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-lg p-4">
      <h2 className="text-lg font-semibold mb-4">Data Sources</h2>
      <div className="space-y-3">
        {Object.entries(dataSources).map(([id, source]) => (
          <div key={id} className="flex items-center justify-between">
            <span>{source.name}</span>
            <button
              onClick={() => toggleDataSource(id)}
              className={`px-3 py-1 rounded-full text-sm ${
                source.connected
                  ? 'bg-green-500 text-white'
                  : 'bg-gray-200 text-gray-700'
              }`}
            >
              {source.connected ? 'Connected' : 'Connect'}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};

export default DataSourcePanel;