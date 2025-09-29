import React, { useState, useEffect } from 'react';

const ChannelPanel = () => {
  const [channels, setChannels] = useState({});

  useEffect(() => {
    fetchChannels();
  }, []);

  const fetchChannels = async () => {
    try {
      const response = await fetch('http://localhost:8000/channels');
      const data = await response.json();
      setChannels(data);
    } catch (error) {
      console.error('Error fetching channels:', error);
    }
  };

  const toggleChannel = async (channelId) => {
    try {
      const response = await fetch(`http://localhost:8000/channels/${channelId}/toggle`, {
        method: 'POST',
      });
      const data = await response.json();
      setChannels(prev => ({
        ...prev,
        [channelId]: data,
      }));
    } catch (error) {
      console.error('Error toggling channel:', error);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-lg p-4">
      <h2 className="text-lg font-semibold mb-4">Channels</h2>
      <div className="space-y-3">
        {Object.entries(channels).map(([id, channel]) => (
          <div key={id} className="flex items-center justify-between">
            <span>{channel.name}</span>
            <button
              onClick={() => toggleChannel(id)}
              className={`px-3 py-1 rounded-full text-sm ${
                channel.enabled
                  ? 'bg-blue-500 text-white'
                  : 'bg-gray-200 text-gray-700'
              }`}
            >
              {channel.enabled ? 'Enabled' : 'Disabled'}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};

export default ChannelPanel;