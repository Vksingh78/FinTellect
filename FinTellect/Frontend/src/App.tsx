import React, { useState, useEffect } from 'react';
import { Search, TrendingUp, TrendingDown, Bell, User } from 'lucide-react';
import StockSearch from './components/StockSearch';
import SentimentMeter from './components/SentimentMeter';
import StockChart from './components/StockChart';
import ValidationCarousel from './components/ValidationCarousel';
import InvestmentSummary from './components/InvestmentSummary';
import ChatOutput from './components/ChatOutput';

function App() {
  const [searchedCompany, setSearchedCompany] = useState('');
  const [sentimentLabel, setSentimentLabel] = useState<'bullish' | 'bearish' | 'neutral'>('neutral');
  const [sentimentValue, setSentimentValue] = useState(0);
  const [showResults, setShowResults] = useState(false);
  const [chatMessages, setChatMessages] = useState<Array<{ text: string, type: 'system' }>>([]);
  const [recommendation, setRecommendation] = useState<any>(null);
  const [sessionId, setSessionId] = useState("");
  const [loadingSearch, setLoadingSearch] = useState(false);

  // States for Live Market Data
  const [indices, setIndices] = useState<any[]>([]);
  const [topStocks, setTopStocks] = useState<any[]>([]);
  const [loadingMarket, setLoadingMarket] = useState(true);

  // Fetch Live Data on Load
  useEffect(() => {
    const fetchMarketData = async () => {
      try {
        const response = await fetch('http://127.0.0.1:5000/market_overview');
        const data = await response.json();
        if (data.indices) setIndices(data.indices);
        if (data.stocks) setTopStocks(data.stocks);
      } catch (error) {
        console.error("Failed to fetch market data:", error);
      } finally {
        setLoadingMarket(false);
      }
    };
    fetchMarketData();
  }, []);

  const handleSearch = async (query: string, newSessionId: string) => {
    setLoadingSearch(true);
    setSessionId(newSessionId);
    setSearchedCompany(query);
    setShowResults(true);
    setChatMessages([]);
    setRecommendation(null);

    try { await fetch(`http://127.0.0.1:5000/query_concurrent?session_id=${newSessionId}`); } catch (error) {}
    try {
      const sentimentRes = await fetch(`http://127.0.0.1:5000/sentiment?session_id=${newSessionId}`);
      const sentimentData = await sentimentRes.json();
      const sentimentResult = sentimentData.result[0];
      if (sentimentResult) {
        const label = sentimentResult.label.toLowerCase();
        const score = sentimentResult.score;
        if (label === "bullish") { setSentimentLabel('bullish'); setSentimentValue(score); }
        else if (label === "bearish") { setSentimentLabel('bearish'); setSentimentValue(-score); }
        else { setSentimentLabel('neutral'); setSentimentValue(0); }
      }
    } catch (error) {}
    try {
      const outputRes = await fetch(`http://127.0.0.1:5000/output_text?session_id=${newSessionId}`);
      const outputData = await outputRes.json();
      if (outputData.insights) setChatMessages([{ text: outputData.insights, type: 'system' }]);
    } catch (error) {}
    try {
      const recommendationRes = await fetch(`http://127.0.0.1:5000/recommendation?session_id=${newSessionId}`);
      const recommendationData = await recommendationRes.json();
      setRecommendation(recommendationData.result);
      if (recommendationData.sentiment) setSentimentLabel(recommendationData.sentiment.toLowerCase() as any);
    } catch (error) {}
    setLoadingSearch(false);
  };

  const handleCardClick = async (symbol: string) => {
    setLoadingSearch(true);
    try {
      const response = await fetch(`http://127.0.0.1:5000/query`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: `Should I buy ${symbol}?` }),
      });
      const data = await response.json();
      if (data.session_id) {
        handleSearch(`Should I buy ${symbol}?`, data.session_id);
      }
    } catch (error) {
      console.error("Error initializing card search:", error);
      setLoadingSearch(false);
    }
  };

  const handleBackToHome = () => {
    setShowResults(false);
  };

  return (
    <div className="min-h-screen bg-[#f8f9fa] text-[#1e2329] flex flex-col font-sans">
      {/* Header */}
      <header className="bg-white shadow-sm sticky top-0 z-50 py-4 px-4 md:px-8">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-2 cursor-pointer" onClick={handleBackToHome}>
            <div className="bg-[#00b386] p-1.5 rounded-lg">
              <TrendingUp className="h-5 w-5 text-white" />
            </div>
            <h1 className="text-2xl font-bold text-[#1e2329] tracking-tight">FinTellect</h1>
          </div>
          <div className="flex items-center gap-4 text-gray-500">
            <Bell className="w-5 h-5 cursor-pointer hover:text-gray-800" />
            <User className="w-6 h-6 cursor-pointer hover:text-gray-800 border rounded-full p-0.5" />
          </div>
        </div>
      </header>

      <main className="max-w-7xl w-full mx-auto px-4 md:px-8 py-8 flex-grow">
        {!showResults ? (
          /* --- HOME PAGE --- */
          <div className="space-y-8 animate-fade-in">
            <div className="text-center space-y-3 mb-8">
              <h2 className="text-3xl font-bold text-[#1e2329]">Invest in your future, today.</h2>
              <p className="text-gray-500">Search any Nifty50 stock to get AI-powered predictions.</p>
            </div>
            
            <StockSearch onSearch={handleSearch} />

            {/* Market Indices */}
            <div>
              <h3 className="text-lg font-semibold mb-4 text-gray-800">Market Indices</h3>
              {loadingMarket ? (
                <p className="text-gray-500">Loading live data...</p>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {indices.map((idx, i) => (
                    <div key={i} className="bg-white p-5 rounded-xl shadow-sm border border-gray-100 flex justify-between items-center">
                      <div>
                        <p className="font-semibold text-gray-700">{idx.name}</p>
                        <p className="text-xl font-bold mt-1">₹{idx.value}</p>
                      </div>
                      <span className={`flex items-center text-sm font-medium ${idx.up ? 'text-[#00b386]' : 'text-[#eb5b3c]'}`}>
                        {idx.up ? <TrendingUp className="w-4 h-4 mr-1"/> : <TrendingDown className="w-4 h-4 mr-1"/>}
                        {idx.change}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Top Stocks */}
            <div>
              <h3 className="text-lg font-semibold mb-4 text-gray-800">Top Stocks to Analyze</h3>
              {loadingMarket ? (
                <p className="text-gray-500">Loading live data...</p>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                  {topStocks.map((stock, i) => (
                    <div 
                      key={i} 
                      onClick={() => handleCardClick(stock.symbol)}
                      className="bg-white p-5 rounded-xl shadow-sm border border-gray-100 hover:shadow-lg transition-shadow cursor-pointer"
                    >
                      <div className="flex justify-between items-start mb-4">
                        <div className="bg-gray-50 w-10 h-10 rounded-full flex items-center justify-center font-bold text-gray-500">
                          {stock.name.charAt(0)}
                        </div>
                        <span className={`text-sm font-medium ${stock.up ? 'text-[#00b386]' : 'text-[#eb5b3c]'}`}>
                          {stock.change}
                        </span>
                      </div>
                      <p className="font-semibold text-gray-800">{stock.name}</p>
                      <p className="text-sm text-gray-500">{stock.symbol}</p>
                      <p className="text-lg font-bold mt-2">₹{stock.price}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        ) : (
          /* --- DASHBOARD PAGE --- */
          <div className="space-y-8 animate-fade-in">
             {/* (Same dashboard code as before) */}
             {loadingSearch && (
                <div className="fixed inset-0 bg-white/80 z-50 flex flex-col items-center justify-center backdrop-blur-sm">
                  <div className="animate-spin rounded-full h-16 w-16 border-t-4 border-b-4 border-[#00b386]"></div>
                  <p className="mt-4 text-gray-700 font-medium">Analyzing {searchedCompany}... Please wait.</p>
                </div>
             )}
             
             <div className="flex items-center mb-2">
              <button onClick={handleBackToHome} className="text-sm font-medium text-[#00b386] flex items-center hover:underline">
                &larr; Back to Market
              </button>
            </div>

            <section>
              <h2 className="text-lg font-semibold mb-4 text-gray-800">Sources from the Web</h2>
              <ValidationCarousel sessionId={sessionId} />
            </section>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-2 space-y-6">
                <div>
                  <h2 className="text-lg font-semibold mb-4 text-gray-800">Predicted Performance</h2>
                  <StockChart sessionId={sessionId} />
                </div>
                {recommendation && (
                  <section>
                    <h2 className="text-lg font-semibold mb-4 text-gray-800">Recommendation Summary</h2>
                    <InvestmentSummary 
                      company={searchedCompany} 
                      sentiment={sentimentLabel} 
                      recommendation={recommendation} 
                    />
                  </section>
                )}
              </div>
              
              <div className="space-y-6">
                <div>
                  <h2 className="text-lg font-semibold mb-4 text-gray-800">Market Sentiment</h2>
                  <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 h-[250px] flex items-center justify-center">
                    <SentimentMeter value={sentimentValue} />
                  </div>
                </div>
                
                <div>
                  <h2 className="text-lg font-semibold mb-4 text-gray-800">AI Insights</h2>
                  <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 min-h-[250px]">
                    <ChatOutput messages={chatMessages} />
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </main>

      <footer className="bg-white border-t border-gray-100 py-6 mt-auto">
        <div className="max-w-7xl mx-auto px-4 text-center text-sm text-gray-500">
          © 2026 FinTellect - AI Powered Stock Analysis.
        </div>
      </footer>
    </div>
  );
}

export default App;
