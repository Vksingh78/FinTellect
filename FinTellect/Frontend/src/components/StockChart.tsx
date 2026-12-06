import React, { useState } from 'react';

interface StockChartProps {
  sessionId: string;
}

const StockChart: React.FC<StockChartProps> = ({ sessionId }) => {
  const [timeframe, setTimeframe] = useState('1M');

  const handleTimeframeChange = (tf: string) => {
    setTimeframe(tf);
  };

  const chartUrl = `http://127.0.0.1:5000/graphs?session_id=${sessionId}&timeframe=${timeframe}`;

  return (
    <div className="flex flex-col w-full bg-white p-4 md:p-6 rounded-2xl shadow-sm border border-gray-100">
      
      {/* Timeframes */}
      <div className="flex space-x-2 mb-4 bg-gray-50 p-1 rounded-lg w-max">
        {['1D', '1W', '1M', '1Y', '5Y'].map((tf) => (
          <button
            key={tf}
            onClick={() => handleTimeframeChange(tf)}
            className={`px-4 py-2 rounded-md text-xs md:text-sm font-semibold transition-all ${
              timeframe === tf 
                ? 'bg-indigo-600 text-white shadow-md' 
                : 'text-gray-600 hover:bg-gray-200'
            }`}
          >
            {tf}
          </button>
        ))}
      </div>

      {/* 
        GRAPH SIZE FIX: 
        Mobile pe height 450px, Desktop pe 600px taaki lamba na lage 
      */}
      <div className="w-full h-[450px] md:h-[600px] rounded-xl overflow-hidden border border-gray-100 relative">
        <iframe
          src={chartUrl}
          className="absolute top-0 left-0 w-full h-full border-none"
          title="Stock Chart"
          scrolling="no"
        />
      </div>
    </div>
  );
};

export default StockChart;
