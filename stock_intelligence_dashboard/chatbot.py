import streamlit as st
import yfinance as yf
from typing import Dict, List, Optional
import pandas as pd
from datetime import datetime, timedelta


class StockChatbot:
    """AI-powered chatbot for stock information and company search"""
    
    def __init__(self):
        """Initialize the chatbot"""
        # Initialize chat history in session state
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        
        # Popular stock symbols database
        self.stock_database = {
            # US Tech Giants
            'AAPL': {'name': 'Apple Inc.', 'sector': 'Technology', 'exchange': 'NASDAQ'},
            'MSFT': {'name': 'Microsoft Corporation', 'sector': 'Technology', 'exchange': 'NASDAQ'},
            'GOOGL': {'name': 'Alphabet Inc. (Google)', 'sector': 'Technology', 'exchange': 'NASDAQ'},
            'AMZN': {'name': 'Amazon.com Inc.', 'sector': 'Consumer Cyclical', 'exchange': 'NASDAQ'},
            'META': {'name': 'Meta Platforms Inc.', 'sector': 'Technology', 'exchange': 'NASDAQ'},
            'TSLA': {'name': 'Tesla Inc.', 'sector': 'Automotive', 'exchange': 'NASDAQ'},
            'NVDA': {'name': 'NVIDIA Corporation', 'sector': 'Technology', 'exchange': 'NASDAQ'},
            'AMD': {'name': 'Advanced Micro Devices Inc.', 'sector': 'Technology', 'exchange': 'NASDAQ'},
            'INTC': {'name': 'Intel Corporation', 'sector': 'Technology', 'exchange': 'NASDAQ'},
            'NFLX': {'name': 'Netflix Inc.', 'sector': 'Entertainment', 'exchange': 'NASDAQ'},
            
            # US Financial
            'JPM': {'name': 'JPMorgan Chase & Co.', 'sector': 'Financial', 'exchange': 'NYSE'},
            'BAC': {'name': 'Bank of America Corp.', 'sector': 'Financial', 'exchange': 'NYSE'},
            'WFC': {'name': 'Wells Fargo & Co.', 'sector': 'Financial', 'exchange': 'NYSE'},
            'GS': {'name': 'Goldman Sachs Group Inc.', 'sector': 'Financial', 'exchange': 'NYSE'},
            'V': {'name': 'Visa Inc.', 'sector': 'Financial', 'exchange': 'NYSE'},
            'MA': {'name': 'Mastercard Inc.', 'sector': 'Financial', 'exchange': 'NYSE'},
            
            # US Healthcare & Consumer
            'JNJ': {'name': 'Johnson & Johnson', 'sector': 'Healthcare', 'exchange': 'NYSE'},
            'PFE': {'name': 'Pfizer Inc.', 'sector': 'Healthcare', 'exchange': 'NYSE'},
            'UNH': {'name': 'UnitedHealth Group Inc.', 'sector': 'Healthcare', 'exchange': 'NYSE'},
            'MRK': {'name': 'Merck & Co.', 'sector': 'Healthcare', 'exchange': 'NYSE'},
            'ABBV': {'name': 'AbbVie Inc.', 'sector': 'Healthcare', 'exchange': 'NYSE'},
            'WMT': {'name': 'Walmart Inc.', 'sector': 'Retail', 'exchange': 'NYSE'},
            'PG': {'name': 'Procter & Gamble Co.', 'sector': 'Consumer Goods', 'exchange': 'NYSE'},
            'KO': {'name': 'Coca-Cola Company', 'sector': 'Beverages', 'exchange': 'NYSE'},
            'PEP': {'name': 'PepsiCo Inc.', 'sector': 'Beverages', 'exchange': 'NASDAQ'},
            'DIS': {'name': 'The Walt Disney Company', 'sector': 'Entertainment', 'exchange': 'NYSE'},
            
            # Energy & Industrials
            'XOM': {'name': 'Exxon Mobil', 'sector': 'Energy', 'exchange': 'NYSE'},
            'CVX': {'name': 'Chevron', 'sector': 'Energy', 'exchange': 'NYSE'},
            'BA': {'name': 'Boeing', 'sector': 'Aerospace', 'exchange': 'NYSE'},
            'CAT': {'name': 'Caterpillar', 'sector': 'Industrials', 'exchange': 'NYSE'},
            
            # Automotive & Transport
            'F': {'name': 'Ford Motor Company', 'sector': 'Automotive', 'exchange': 'NYSE'},
            'GM': {'name': 'General Motors', 'sector': 'Automotive', 'exchange': 'NYSE'},
            'DAL': {'name': 'Delta Air Lines', 'sector': 'Aviation', 'exchange': 'NYSE'},
            
            # Indian Stocks (BSE)
            'RELIANCE.BO': {'name': 'Reliance Industries Ltd.', 'sector': 'Energy', 'exchange': 'BSE'},
            'TCS.BO': {'name': 'Tata Consultancy Services Ltd.', 'sector': 'IT Services', 'exchange': 'BSE'},
            'HDFCBANK.BO': {'name': 'HDFC Bank Ltd.', 'sector': 'Banking', 'exchange': 'BSE'},
            'ICICIBANK.BO': {'name': 'ICICI Bank Ltd.', 'sector': 'Banking', 'exchange': 'BSE'},
            'INFY.BO': {'name': 'Infosys Ltd.', 'sector': 'IT Services', 'exchange': 'BSE'},
            'HINDUNILVR.BO': {'name': 'Hindustan Unilever Ltd.', 'sector': 'FMCG', 'exchange': 'BSE'},
            'BAJFINANCE.BO': {'name': 'Bajaj Finance Ltd.', 'sector': 'Finance', 'exchange': 'BSE'},
            'BHARTIARTL.BO': {'name': 'Bharti Airtel Ltd.', 'sector': 'Telecom', 'exchange': 'BSE'},
            'MARUTI.BO': {'name': 'Maruti Suzuki India Ltd.', 'sector': 'Automotive', 'exchange': 'BSE'},
            'TMPV.BO': {'name': 'Tata Motors Passenger Vehicles', 'sector': 'Automotive', 'exchange': 'BSE'},
            'WIPRO.BO': {'name': 'Wipro Ltd.', 'sector': 'IT Services', 'exchange': 'BSE'},
            
            # Indian Stocks (NSE)
            'RELIANCE.NS': {'name': 'Reliance Industries Ltd.', 'sector': 'Energy', 'exchange': 'NSE'},
            'TCS.NS': {'name': 'Tata Consultancy Services Ltd.', 'sector': 'IT Services', 'exchange': 'NSE'},
            'HDFCBANK.NS': {'name': 'HDFC Bank Ltd.', 'sector': 'Banking', 'exchange': 'NSE'},
            'ICICIBANK.NS': {'name': 'ICICI Bank Ltd.', 'sector': 'Banking', 'exchange': 'NSE'},
            'INFY.NS': {'name': 'Infosys Ltd.', 'sector': 'IT Services', 'exchange': 'NSE'},
            'TMPV.NS': {'name': 'Tata Motors Passenger Vehicles', 'sector': 'Automotive', 'exchange': 'NSE'},
            
            # ETFs
            'SPY': {'name': 'SPDR S&P 500 ETF', 'sector': 'ETF', 'exchange': 'NYSE'},
            'QQQ': {'name': 'Invesco QQQ Trust', 'sector': 'ETF', 'exchange': 'NASDAQ'},
            'DIA': {'name': 'SPDR Dow Jones Industrial Average ETF', 'sector': 'ETF', 'exchange': 'NYSE'},
            'IWM': {'name': 'iShares Russell 2000 ETF', 'sector': 'ETF', 'exchange': 'NYSE'},
            
            # Indices
            '^GSPC': {'name': 'S&P 500 Index', 'sector': 'Index', 'exchange': 'INDEX'},
            '^DJI': {'name': 'Dow Jones Industrial Average', 'sector': 'Index', 'exchange': 'INDEX'},
            '^IXIC': {'name': 'NASDAQ Composite', 'sector': 'Index', 'exchange': 'INDEX'},
            '^BSESN': {'name': 'BSE Sensex', 'sector': 'Index', 'exchange': 'BSE'},
            '^NSEI': {'name': 'Nifty 50 Index', 'sector': 'Index', 'exchange': 'NSE'},
        }
    
    def search_companies(self, query: str) -> List[Dict]:
        """
        Search for companies by name or symbol
        
        Args:
            query: Search query (company name or symbol)
            
        Returns:
            List of matching companies
        """
        query = query.upper().strip()
        results = []
        
        for symbol, info in self.stock_database.items():
            # Search in symbol or name
            if (query in symbol.upper() or 
                query in info['name'].upper() or
                query in info['sector'].upper()):
                results.append({
                    'symbol': symbol,
                    'name': info['name'],
                    'sector': info['sector'],
                    'exchange': info['exchange']
                })
        
        return results
    
    def get_company_details(self, symbol: str) -> Optional[Dict]:
        """
        Get detailed information about a company
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Dictionary with company details
        """
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            # Get historical data for price info
            hist = ticker.history(period="1d")
            
            details = {
                'symbol': symbol,
                'name': info.get('longName', info.get('shortName', symbol)),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'exchange': info.get('exchange', 'N/A'),
                'currency': info.get('currency', 'USD'),
                'current_price': info.get('currentPrice', hist['Close'].iloc[-1] if not hist.empty else 0),
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': info.get('trailingPE', 'N/A'),
                'dividend_yield': info.get('dividendYield', 0) * 100 if info.get('dividendYield') else 0,
                'beta': info.get('beta', 'N/A'),
                'fifty_two_week_high': info.get('fiftyTwoWeekHigh', 'N/A'),
                'fifty_two_week_low': info.get('fiftyTwoWeekLow', 'N/A'),
                'volume': info.get('volume', 0),
                'avg_volume': info.get('averageVolume', 0),
                'description': info.get('longBusinessSummary', 'No description available.'),
                'website': info.get('website', 'N/A'),
                'employees': info.get('fullTimeEmployees', 'N/A'),
            }
            
            return details
        except Exception as e:
            return None
    
    def get_price_history(self, symbol: str, period: str = "1mo") -> Optional[pd.DataFrame]:
        """
        Get price history for a symbol
        
        Args:
            symbol: Stock symbol
            period: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, max)
            
        Returns:
            DataFrame with price history
        """
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period=period)
            return hist
        except Exception as e:
            return None
    
    def process_query(self, query: str) -> str:
        """
        Process user query and generate response
        
        Args:
            query: User query
            
        Returns:
            Response string
        """
        query_lower = query.lower().strip()
        
        # Greeting
        if any(word in query_lower for word in ['hello', 'hi', 'hey', 'greetings', 'sup']):
            import random
            greetings = [
                f"👋 Hello there! I'm your Stock Intelligence Assistant. How can I help you navigate the markets today?",
                f"Hi! Ready to dive into some market data? I'm here to help you find whatever you need.",
                f"Hey! Good to see you. I've got my eye on the markets—what are we looking at today?",
                f"Greetings! Looking for some specific stock insights? Just let me know what's on your mind."
            ]
            return random.choice(greetings) + "\n\n" + \
                   "**I can help you with things like:**\n" \
                   "• **Finding companies** (e.g., 'search tech' or 'find Apple')\n" \
                   "• **Deep dives** (e.g., 'tell me about AAPL' or 'info on Tesla')\n" \
                   "• **Price checks** (e.g., 'current price of MSFT')\n" \
                   "• **Sector browsing** (e.g., 'show banking stocks')\n\n" \
                   "What's the first thing we should check out?"

        # Help
        if any(word in query_lower for word in ['help', 'what can you do', 'commands', 'how to use']):
            return "I'm here to make market analysis easy for you! 🤖\n\n" \
                   "**You can talk to me like a human, or use these simple commands:**\n\n" \
                   "🔹 **'Search [name]'**: I'll look through my database to find matches.\n" \
                   "🔹 **'Info [ticker]'**: I'll fetch a detailed company report.\n" \
                   "🔹 **'Price [ticker]'**: Quick check on the latest trading price.\n" \
                   "🔹 **'Analyze [ticker]'**: I'll instantly load this stock into your dashboard.\n" \
                   "🔹 **'How to add company'**: I'll guide you on adding custom stocks.\n\n" \
                   "**Try saying:** _\"Analyze TSLA\"_ or _\"How do I perform analysis?\"_"
                   
        # How to add a company
        if all(word in query_lower for word in ['how', 'add']) and any(word in query_lower for word in ['company', 'stock', 'ticker']):
            return "➕ **How to Add a Custom Company:**\n\n" \
                   "1. Open the **sidebar** on the left side of your screen.\n" \
                   "2. Scroll down and click to expand the **'➕ Add New Industry'** section.\n" \
                   "3. Enter a custom **Industry Name** (e.g., 'EV Startups').\n" \
                   "4. Enter the **Tickers** separated by commas (e.g., 'RIVN, LCID').\n" \
                   "5. Click **Create Industry**. The new stocks will be instantly available in your dropdown menus!"
                   
        # How to perform analysis
        if all(word in query_lower for word in ['how', 'analyze']) or all(word in query_lower for word in ['how', 'analysis']):
            return "📈 **How to Perform an Analysis:**\n\n" \
                   "**Manual Method:**\n" \
                   "1. Go to the **sidebar**.\n" \
                   "2. Select an Industry and a Ticker Symbol from the dropdowns.\n" \
                   "3. Click the blue **'Analyze Now'** button.\n\n" \
                   "**Direct Method (Fastest):**\n" \
                   "Just tell me! Type **'Analyze [symbol]'** (e.g., 'Analyze AAPL') right here, and I'll load the charts and predictions for you immediately."

        # Direct Analysis
        if query_lower.startswith('analyze') or query_lower.startswith('perform analysis on'):
            words = query_lower.replace('perform analysis on', '').replace('analyze', '').strip().split()
            
            if not words:
                return "Please specify a company symbol to analyze. For example: 'Analyze AAPL' or 'Analyze MSFT'"
                
            symbol = words[0].upper()
            
            # Verify if it's a valid symbol (basic check)
            if symbol not in self.stock_database:
                # Try searching first
                search_results = self.search_companies(symbol)
                if search_results:
                    symbol = search_results[0]['symbol']
            
            # Set Streamlit session state to trigger the dashboard fetch
            st.session_state.symbol = symbol
            st.session_state.force_fetch = True
            
            return f"🚀 **Analysis Initiated!**\n\n" \
                   f"I've successfully loaded the data for **{symbol}** into your dashboard. " \
                   f"Your charts, technical indicators, and AI predictions are updating right now in the background.\n\n" \
                   f"Feel free to close this chat window to view your results."
        
        # Search companies
        if any(word in query_lower for word in ['search', 'find', 'look for']):
            search_term = query_lower.replace('search', '').replace('find', '').replace('look for', '').strip()
            
            if not search_term or search_term in ['companies', 'stocks', 'company', 'stock']:
                return "Please specify what you're looking for. For example:\n" \
                       "• 'search Apple'\n" \
                       "• 'find tech companies'\n" \
                       "• 'search banking stocks'"
            
            results = self.search_companies(search_term)
            
            if results:
                response = f"Sure thing! I found **{len(results)}** companies that might interest you:\n\n"
                for r in results[:10]:
                    response += f"🏢 **{r['name']}** ({r['symbol']})\n"
                    response += f"   _{r['sector']} | {r['exchange']}_\n\n"
                
                if len(results) > 10:
                    response += f"I actually found {len(results) - 10} more, but I've kept it to the top 10 for now.\n\n"
                
                response += "💡 If any of these look right, just say **'info [symbol]'** and I'll get you the full scoop!"
                return response
            else:
                return f"Hmm, I searched high and low but couldn't find anything for '{search_term}'. 😕\n\n" \
                       "Maybe try a broader category (like 'tech' or 'finance') or check the spelling of the ticker symbol?"
        
        # List all companies
        if 'list all' in query_lower or 'show all' in query_lower:
            response = "📋 **Available Companies by Sector:**\n\n"
            
            # Group by sector
            sectors = {}
            for symbol, info in self.stock_database.items():
                sector = info['sector']
                if sector not in sectors:
                    sectors[sector] = []
                sectors[sector].append(f"{symbol} - {info['name']}")
            
            for sector, companies in sorted(sectors.items()):
                response += f"**{sector}:**\n"
                for company in companies[:5]:  # Limit per sector
                    response += f"  • {company}\n"
                if len(companies) > 5:
                    response += f"  _...and {len(companies) - 5} more_\n"
                response += "\n"
            
            return response
        
        # Company info/details
        if any(word in query_lower for word in ['info', 'about', 'details', 'tell me about']):
            # Extract symbol
            words = query_lower.replace('info', '').replace('about', '').replace('details', '').replace('tell me about', '').strip().split()
            
            if not words:
                return "Please specify a company symbol. For example: 'info AAPL' or 'about Tesla'"
            
            symbol = words[0].upper()
            
            # Check if it's a company name, try to find symbol
            if symbol not in self.stock_database:
                search_results = self.search_companies(symbol)
                if search_results:
                    symbol = search_results[0]['symbol']
                else:
                    return f"❌ Company '{symbol}' not found. Try searching first: 'search {symbol}'"
            
            details = self.get_company_details(symbol)
            
            if details:
                response = f"Of course! Here's a detailed look at **{details['name']}** ({details['symbol']}):\n\n"
                
                response += f"**The Basics:**\n"
                response += f"• It operates in the **{details['sector']}** sector, specifically within **{details['industry']}**.\n"
                response += f"• They are traded on the **{details['exchange']}** using **{details['currency']}**.\n\n"
                
                response += f"**How the stock is performing:**\n"
                response += f"• The current price is **{details['currency']} {details['current_price']:.2f}**.\n"
                
                if details['market_cap'] > 0:
                    market_cap_b = details['market_cap'] / 1_000_000_000
                    response += f"• It has a market capitalization of roughly **{details['currency']} {market_cap_b:.2f}B**.\n"
                
                if details['pe_ratio'] != 'N/A':
                    response += f"• Traders are currently seeing a P/E ratio of **{details['pe_ratio']:.2f}**.\n"
                
                if details['dividend_yield'] > 0:
                    response += f"• It offers a dividend yield of **{details['dividend_yield']:.2f}%**.\n"
                
                response += f"\n**Trading Range:**\n"
                response += f"In the last year, it's moved between a low of **{details['currency']} {details['fifty_two_week_low']:.2f}** and a high of **{details['currency']} {details['fifty_two_week_high']:.2f}**.\n"
                
                if details['website'] != 'N/A':
                    response += f"\n🔗 **Official Website:** {details['website']}\n"
                
                if details['description'] and details['description'] != 'No description available.':
                    response += f"\n**Company Story:**\n{details['description'][:400]}..."
                
                response += "\n\nIs there anything specific in these numbers you'd like me to explain?"
                return response
            else:
                return f"I'm sorry, I tried to get the details for {symbol} but hit a snag. 📉 Could you double-check the symbol for me?"
        
        # Price query
        if 'price' in query_lower:
            words = query_lower.replace('price', '').replace('of', '').strip().split()
            
            if not words:
                return "Please specify a company symbol. For example: 'price AAPL'"
            
            symbol = words[0].upper()
            
            details = self.get_company_details(symbol)
            
            if details:
                return f"💰 **{details['name']} ({symbol})**\n\n" \
                       f"Current Price: **{details['currency']} {details['current_price']:.2f}**\n\n" \
                       f"52-Week Range: {details['fifty_two_week_low']:.2f} - {details['fifty_two_week_high']:.2f}\n" \
                       f"Volume: {details['volume']:,}"
            else:
                return f"❌ Could not fetch price for {symbol}"
        
        # Default response
        return "I'm not exactly sure what you mean by that, but I'm still learning! 🧠\n\n" \
               "Could you try rephrasing? For example, you can ask me to **'search'** for a company, **'tell me more'** about a stock, or **'show'** you current prices."
    
    def render_chatbot(self):
        """Render a simplified search-only interface"""
        st.markdown("### 🔍 Stock Intelligence Search")
        st.markdown("Enter any company name or ticker symbol to retrieve detailed market intelligence.")
        
        # Search Input
        user_input = st.text_input(
            "Search markets:",
            key="chatbot_search_input",
            placeholder="Search by ticker (e.g. AAPL) or name (e.g. Google)..."
        )
        
        # Process input
        if user_input:
            with st.spinner("Retrieving intelligence..."):
                # Smart query handling: if it's a single word, assume 'info' request
                query = user_input
                if len(user_input.split()) == 1:
                    query = f"info {user_input}"
                
                response = self.process_query(query)
                
                # Professional result card
                st.markdown("""
                <style>
                    .search-result-container {
                        background: white;
                        padding: 2rem;
                        border-radius: 16px;
                        border: 1px solid #E2E8F0;
                        margin-top: 1.5rem;
                        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
                    }
                </style>
                """, unsafe_allow_html=True)
                
                st.markdown('<div class="search-result-container">', unsafe_allow_html=True)
                st.markdown("#### Intelligent Response")
                st.markdown(response)
                st.markdown('</div>', unsafe_allow_html=True)
    def render_floating_assistant(self, current_symbol: str = None, predictions: List = None):
        """Render a persistent chatbot in the bottom right corner"""
        
        # Initialize visibility state
        if 'assistant_visible' not in st.session_state:
            st.session_state.assistant_visible = False

        if 'mini_chat_history' not in st.session_state:
            st.session_state.mini_chat_history = [
                {"role": "assistant", "content": "Hello again. I'd be happy to help you with your market analysis.\n\nWe have some amazing stocks in our database. Some of my top recommendations include:\nAAPL: Known for its strong tech presence and ecosystem.\nTSLA: Famous for its dramatic growth and electric vehicles.\nMSFT: A robust cloud and software leader.\n\nWhich one of these interests you the most? Or would you like more options?"}
            ]

        # Inject CSS for the chatbot
        st.markdown("""
        <style>
            /* Minimized State Icon */
            .chatbot-minimized {
                position: fixed;
                bottom: 20px;
                right: 20px;
                width: 60px;
                height: 60px;
                background-color: #4A89F3;
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                cursor: pointer;
                box-shadow: 0 4px 15px rgba(0,0,0,0.2);
                z-index: 999998;
                transition: transform 0.3s ease;
            }
            .chatbot-minimized:hover {
                transform: scale(1.1);
            }
            
            /* Target the specific toggle buttons in Streamlit to hide them */
            .st-key-asst_toggle_min, .st-key-asst_toggle_close, .st-key-asst_toggle_refresh, .st-key-asst_toggle_sound {
                display: none !important;
            }

            /* Custom chat bubbles */
            .chat-container {
                padding: 15px;
                height: 350px;
                overflow-y: auto;
                display: flex;
                flex-direction: column;
                gap: 15px;
                background: #FCFCFC;
            }
            .chat-container::-webkit-scrollbar {
                width: 6px;
            }
            .chat-container::-webkit-scrollbar-thumb {
                background: #ccc;
                border-radius: 3px;
            }
            .bot-bubble {
                align-self: flex-start;
                background-color: #F1F3F5;
                color: #334155;
                padding: 14px 18px;
                border-radius: 12px;
                border-top-left-radius: 4px;
                max-width: 90%;
                font-size: 0.9rem;
                line-height: 1.5;
            }
            .user-bubble {
                align-self: flex-end;
                background-color: #4A89F3;
                color: white;
                padding: 14px 18px;
                border-radius: 12px;
                border-top-right-radius: 4px;
                max-width: 90%;
                font-size: 0.9rem;
                line-height: 1.5;
            }
            
            /* Header Styling */
            .ib-header {
                background: #4A89F3;
                padding: 12px 16px;
                color: white;
                display: flex;
                justify-content: space-between;
                align-items: center;
                border-radius: 12px 12px 0 0;
            }
            .header-left {
                display: flex;
                align-items: center;
                gap: 10px;
            }
            .header-icon {
                background: #FFB042;
                border-radius: 50%;
                width: 32px;
                height: 32px;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 1.1rem;
            }
            .header-text h4 {
                margin: 0;
                font-size: 1rem;
                font-weight: 700;
                color: white;
                display: flex;
                align-items: center;
                gap: 4px;
            }
            .header-text p {
                margin: 0;
                font-size: 0.75rem;
                display: flex;
                align-items: center;
                gap: 4px;
                opacity: 0.9;
                color: white;
            }
            .online-dot {
                width: 6px;
                height: 6px;
                background-color: #2ed573;
                border-radius: 50%;
                display: inline-block;
            }
            .header-right {
                display: flex;
                align-items: center;
                gap: 8px;
            }
            .action-icon {
                background: rgba(255, 255, 255, 0.2);
                border-radius: 50%;
                width: 28px;
                height: 28px;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 0.85rem;
                color: white;
            }
            
            /* Dark divider */
            .dark-divider {
                height: 12px;
                background: #1e1e1e;
                width: 100%;
            }

            /* Styling Streamlit native inputs */
            .stTextInput input {
                border-radius: 8px !important;
                background: #F8F9FA !important;
                border: 1px solid #E2E8F0 !important;
            }
            .stButton > button {
                border-radius: 8px !important;
                background: white !important;
                border: 1px solid #E2E8F0 !important;
                color: #12263F !important;
                height: 42px !important;
            }
        </style>
        """, unsafe_allow_html=True)

        if not st.session_state.assistant_visible:
            # Minimized State Icon
            st.markdown("""
            <div class="chatbot-minimized" id="chatbot-min-btn">
                <svg viewBox="0 0 24 24" width="28" height="28" stroke="white" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"></path>
                    <circle cx="8" cy="12" r="1.5" fill="white" stroke="none"></circle>
                    <circle cx="12" cy="12" r="1.5" fill="white" stroke="none"></circle>
                    <circle cx="16" cy="12" r="1.5" fill="white" stroke="none"></circle>
                </svg>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("Open Assistant", key="asst_toggle_min"):
                st.session_state.assistant_visible = True
                st.rerun()
                
            # JS to bind the click event (since Streamlit strips inline onclick)
            st.components.v1.html("""
            <script>
                const minBtn = window.parent.document.getElementById('chatbot-min-btn');
                if (minBtn) {
                    minBtn.addEventListener('click', function() {
                        const stBtn = window.parent.document.querySelector('.st-key-asst_toggle_min button');
                        if(stBtn) stBtn.click();
                    });
                }
            </script>
            """, height=0, width=0)

        else:
            # Expanded Box State
            with st.container():
                st.markdown('<div id="chatbot-container-marker"></div>', unsafe_allow_html=True)
                
                # Header
                st.markdown("""
                <div class="ib-header">
                    <div class="header-left">
                        <div class="header-icon">✨</div>
                        <div class="header-text">
                            <h4>Stock AI 🔗</h4>
                            <p><span class="online-dot"></span> Online</p>
                        </div>
                    </div>
                    <div class="header-right">
                        <div class="action-icon" style="cursor: pointer;" id="cb-action-sound">🔊</div>
                        <div class="action-icon" style="cursor: pointer;" id="cb-action-refresh">↻</div>
                        <div class="action-icon" style="cursor: pointer;" id="cb-action-close">✕</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Hidden buttons to process JS clicks
                if st.button("Close", key="asst_toggle_close"):
                    st.session_state.assistant_visible = False
                    st.rerun()
                if st.button("Refresh", key="asst_toggle_refresh"):
                    st.session_state.mini_chat_history = [
                        {"role": "assistant", "content": "Hello again. I'd be happy to help you with your market analysis.\n\nWe have some amazing stocks in our database. Some of my top recommendations include:\nAAPL: Known for its strong tech presence and ecosystem.\nTSLA: Famous for its dramatic growth and electric vehicles.\nMSFT: A robust cloud and software leader.\n\nWhich one of these interests you the most? Or would you like more options?"}
                    ]
                    st.rerun()
                if st.button("Sound", key="asst_toggle_sound"):
                    pass # Placeholder for sound functionality

                # Chat History Content
                import html
                import re
                
                chat_html = '<div class="chat-container" id="chat-container">'
                for msg in st.session_state.mini_chat_history:
                    content = html.escape(msg["content"])
                    content = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', content)
                    content = content.replace('\n', '<br>')
                    
                    if msg["role"] == "user":
                        chat_html += f'<div class="user-bubble">{content}</div>'
                    else:
                        chat_html += f'<div class="bot-bubble">{content}</div>'
                
                chat_html += """
                </div>
                <script>
                    var chatContainer = document.parent?.document.getElementById("chat-container") || document.getElementById("chat-container");
                    if(chatContainer) {
                        chatContainer.scrollTop = chatContainer.scrollHeight;
                    }
                </script>
                """
                st.markdown(chat_html, unsafe_allow_html=True)
                
                # Dark divider
                st.markdown('<div class="dark-divider"></div>', unsafe_allow_html=True)

                # Input Area
                with st.form("mini_chat_form", clear_on_submit=True, border=False):
                    col1, col2 = st.columns([5, 1])
                    with col1:
                        user_msg = st.text_input("Ask or tap to speak...", label_visibility="collapsed", placeholder="Ask or tap to speak...")
                    with col2:
                        submitted = st.form_submit_button("➤", use_container_width=True)
                    
                    if submitted and user_msg.strip():
                        st.session_state.mini_chat_history.append({"role": "user", "content": user_msg})
                        response = self.process_query(user_msg)
                        st.session_state.mini_chat_history.append({"role": "assistant", "content": response})
                        st.rerun()

            # JS to float the entire Streamlit container
            st.components.v1.html("""
            <script>
                const marker = window.parent.document.getElementById('chatbot-container-marker');
                if (marker) {
                    const container = marker.closest('div[data-testid="stVerticalBlock"]');
                    if (container) {
                        container.style.position = 'fixed';
                        container.style.bottom = '20px';
                        container.style.right = '20px';
                        container.style.width = '400px';
                        container.style.zIndex = '999998';
                        container.style.background = 'white';
                        container.style.borderRadius = '12px';
                        container.style.boxShadow = '0 8px 30px rgba(0,0,0,0.15)';
                        container.style.padding = '0';
                        container.style.border = '1px solid #E2E8F0';
                        
                        // Hide padding of internal Streamlit elements to make header flush
                        const innerElements = container.querySelectorAll('div[data-testid="stVerticalBlock"] > div');
                        innerElements.forEach(el => {
                            el.style.padding = '0';
                            el.style.gap = '0';
                        });
                    }
                }

                // Bind click events for header actions
                const bindClick = (id, stKey) => {
                    const el = window.parent.document.getElementById(id);
                    if (el) {
                        el.addEventListener('click', function() {
                            const btn = window.parent.document.querySelector(`.st-key-${stKey} button`);
                            if (btn) btn.click();
                        });
                    }
                };

                bindClick('cb-action-sound', 'asst_toggle_sound');
                bindClick('cb-action-refresh', 'asst_toggle_refresh');
                bindClick('cb-action-close', 'asst_toggle_close');
            </script>
            """, height=0, width=0)
