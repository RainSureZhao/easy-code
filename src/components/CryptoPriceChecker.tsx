import React, { useState, useEffect, useCallback } from 'react';
import { TrendingUp, TrendingDown, Search, RefreshCw, DollarSign, Activity, Clock } from 'lucide-react';

interface PriceData {
  symbol: string;
  price: string;
  priceChange: string;
  priceChangePercent: string;
  volume: string;
  quoteVolume: string;
}

const POPULAR_PAIRS = [
  'BTCUSDT',
  'ETHUSDT',
  'BNBUSDT',
  'SOLUSDT',
  'ADAUSDT',
  'XRPUSDT',
  'DOGEUSDT',
  'AVAXUSDT',
];

const CryptoPriceChecker: React.FC = () => {
  const [searchTerm, setSearchTerm] = useState<string>('');
  const [prices, setPrices] = useState<Map<string, PriceData>>(new Map());
  const [loading, setLoading] = useState<boolean>(true);
  const [lastUpdated, setLastUpdated] = useState<Date>(new Date());
  const [error, setError] = useState<string | null>(null);

  const fetchPrice = useCallback(async (symbol: string): Promise<PriceData | null> => {
    try {
      const response = await fetch(
        `https://api.binance.com/api/v3/ticker/24hr?symbol=${symbol.toUpperCase()}`
      );
      if (!response.ok) {
        throw new Error(`Failed to fetch ${symbol}`);
      }
      const data = await response.json();
      return {
        symbol: data.symbol,
        price: data.lastPrice,
        priceChange: data.priceChange,
        priceChangePercent: data.priceChangePercent,
      };
    } catch (err) {
      console.error(`Error fetching ${symbol}:`, err);
      return null;
    }
  }, []);

  const fetchAllPrices = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const results = await Promise.all(
        POPULAR_PAIRS.map(async (pair) => {
          const data = await fetchPrice(pair);
          return [pair, data] as const;
        })
      );

      const newPrices = new Map<string, PriceData>();
      results.forEach(([pair, data]) => {
        if (data) {
          newPrices.set(pair, data);
        }
      });

      setPrices(newPrices);
      setLastUpdated(new Date());
    } catch (err) {
      setError('Failed to fetch cryptocurrency prices. Please try again later.');
      console.error('Fetch error:', err);
    } finally {
      setLoading(false);
    }
  }, [fetchPrice]);

  const handleSearch = async () => {
    if (!searchTerm.trim()) {
      fetchAllPrices();
      return;
    }

    setLoading(true);
    const symbol = searchTerm.trim().toUpperCase();
    const data = await fetchPrice(symbol);
    if (data) {
      setPrices(new Map([[symbol, data]]));
      setLastUpdated(new Date());
      setError(null);
    } else {
      setError(`No data found for symbol "${symbol}". Please check the symbol and try again (e.g., BTCUSDT).`);
    }
    setLoading(false);
  };

  const formatPrice = (price: string): string => {
    const numPrice = parseFloat(price);
    if (numPrice < 1) {
      return numPrice.toFixed(4);
    } else if (numPrice < 1000) {
      return numPrice.toFixed(2);
    } else {
      return numPrice.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    }
  };

  useEffect(() => {
    fetchAllPrices();
    const interval = setInterval(fetchAllPrices, 30000);
    return () => clearInterval(interval);
  }, [fetchAllPrices]);

  return (
    <div className="max-w-6xl mx-auto">
      <div className="text-center mb-8">
        <h1 className="text-4xl font-bold text-slate-900 mb-2 flex items-center justify-center gap-3">
          <DollarSign className="w-10 h-10 text-blue-600" />
          Cryptocurrency Price Checker
        </h1>
        <p className="text-slate-500 text-lg">Real-time prices from Binance</p>
      </div>

      <div className="bg-white rounded-xl shadow-lg p-6 mb-6">
        <div className="flex gap-3 mb-4">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 w-5 h-5" />
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
              placeholder="Enter trading pair (e.g., BTCUSDT, ETHUSDT)"
              className="w-full pl-10 pr-4 py-3 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>
          <button
            onClick={handleSearch}
            className="px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white font-medium rounded-lg transition-colors flex items-center gap-2"
          >
            <Search className="w-5 h-5" />
            Search
          </button>
          <button
            onClick={fetchAllPrices}
            disabled={loading}
            className="px-6 py-3 bg-slate-100 hover:bg-slate-200 text-slate-700 font-medium rounded-lg transition-colors flex items-center gap-2"
          >
            <RefreshCw className={`w-5 h-5 ${loading ? 'animate-spin' : ''}`} />
            Refresh
          </button>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 text-red-700 mb-4">
            {error}
          </div>
        )}

        <div className="flex items-center gap-2 text-sm text-slate-500">
          <Clock className="w-4 h-4" />
          <span>Last updated: {lastUpdated.toLocaleTimeString()}</span>
        </div>
      </div>

      {loading && prices.size === 0 ? (
        <div className="text-center py-12">
          <RefreshCw className="w-12 h-12 animate-spin mx-auto text-blue-600 mb-4" />
          <p className="text-slate-500">Loading prices...</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {Array.from(prices.entries()).map(([symbol, data]) => {
            const changePercent = parseFloat(data.priceChangePercent);
            const isPositive = changePercent >= 0;
            const baseSymbol = symbol.replace('USDT', '');
            
            return (
              <div
                key={symbol}
                className="bg-white rounded-xl shadow-md hover:shadow-lg transition-shadow p-6 border border-slate-100"
              >
                <div className="flex items-center justify-between mb-4">
                  <div>
                    <h3 className="text-2xl font-bold text-slate-900">{baseSymbol}</h3>
                    <p className="text-slate-400 text-sm">{symbol}</p>
                  </div>
                  <Activity className="w-8 h-8 text-blue-500" />
                </div>

                <div className="mb-3">
                  <p className="text-3xl font-bold text-slate-800">
                    ${formatPrice(data.price)}
                  </p>
                </div>

                <div className={`flex items-center gap-2 text-lg font-semibold ${
                  isPositive ? 'text-green-600' : 'text-red-600'
                }`}>
                  {isPositive ? (
                    <TrendingUp className="w-5 h-5" />
                  ) : (
                    <TrendingDown className="w-5 h-5" />
                  )}
                  <span>
                    {isPositive ? '+' : ''}
                    {changePercent.toFixed(2)}%
                  </span>
                </div>

                <div className="mt-4 pt-4 border-t border-slate-100">
                  <p className="text-sm text-slate-500">
                    24h Change: {isPositive ? '+' : ''}${formatPrice(data.priceChange)}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      )}

      <div className="mt-8 text-center text-slate-500 text-sm">
        <p>Data updates automatically every 30 seconds. Powered by Binance API.</p>
      </div>
    </div>
  );
};

export default CryptoPriceChecker;
