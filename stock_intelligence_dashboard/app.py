import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.graph_objects as go
from typing import List, Dict, Optional
import warnings
import json
import os

# Import our modules
from data_engine import YahooFinanceEngine
from feature_engine import MarketIntelligenceEngine
from model_engine import MultiModelPredictionEngine
from visualization import StockVisualizationEngine
from auth import AuthenticationManager
from auth import AuthenticationManager
from logo_manager import LogoManager
from chatbot import StockChatbot

# Page configuration
st.set_page_config(
    page_title="AI Stock Intelligence Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Blue & White Theme
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;500;600;700;800&display=swap');
    
    /* GLOABL STYLES */
    .stApp {
        background-color: #F8F9FA;
        font-family: 'Public Sans', -apple-system, sans-serif;
    }
    
    /* TOP NAVIGATION (Bloomberg Style) */
    .nav-wrapper {
        background-color: #12263F;
        padding: 0 4rem;
        height: 55px;
        display: flex;
        align-items: center;
        margin: -5rem -5rem 2rem -5rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.15);
        color: white;
        z-index: 1000;
        position: relative;
    }
    
    /* TASKBAR AVATAR */
    .taskbar-user {
        display: flex;
        align-items: center;
        gap: 10px;
        color: black;
        font-weight: 600;
        font-size: 0.85rem;
    }
    .taskbar-avatar {
        width: 32px;
        height: 32px;
        border-radius: 50%;
        border: 2px solid rgba(255,255,255,0.8);
        object-fit: cover;
        box-shadow: 0 0 10px rgba(0,0,0,0.3);
    }
    .taskbar-placeholder {
        width: 32px;
        height: 32px;
        background: rgba(255,255,255,0.1);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.9rem;
        border: 2px solid rgba(255,255,255,0.6);
    }
    
    /* HEADER SECTION */
    .main-title-container {
        text-align: center;
        margin: 30px 0;
        padding-bottom: 20px;
        border-bottom: 1px solid #E3F2FD;
    }
    .main-title {
        font-size: 2.8rem;
        font-weight: 800;
        color: #12263F;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin: 0;
    }
    .main-subtitle {
        font-size: 0.95rem;
        color: #95AAC9;
        font-weight: 500;
        margin-top: 5px;
    }
    
    /* MARKET INDEX CARDS */
    .index-card {
        background: linear-gradient(135deg, #1A3E5E 0%, #12263F 100%);
        border-radius: 4px;
        padding: 20px;
        color: white;
        border-top: 3px solid #00D094;
        transition: transform 0.2s ease;
    }
    .index-card-neg { border-top: 3px solid #FF4D4D; }
    .index-label { font-size: 0.7rem; font-weight: 700; opacity: 0.8; text-transform: uppercase; }
    .index-price { font-size: 1.6rem; font-weight: 800; margin: 8px 0; }
    .index-change { font-size: 0.85rem; font-weight: 600; color: #00D094; }
    .change-neg { color: #FF4D4D; }
    
    /* CONTENT CARDS (News, Gainers, etc.) */
    .portal-card {
        background: white;
        border: 1px solid #E6E9EF;
        border-radius: 4px;
        padding: 24px;
        height: 100%;
        box-shadow: 0 1px 3px rgba(0,0,0,0.03);
    }
    .portal-card-title {
        color: #12263F;
        font-size: 0.85rem;
        font-weight: 800;
        text-transform: uppercase;
        margin-bottom: 15px;
        border-bottom: 2px solid #F1F3F8;
        padding-bottom: 8px;
        display: flex;
        justify-content: space-between;
    }
    
    /* LIST ITEMS */
    .news-item {
        padding: 12px 0;
        border-bottom: 1px solid #F1F3F8;
    }
    .news-head { font-weight: 700; color: #12263F; font-size: 0.95rem; line-height: 1.3; cursor: pointer; }
    .news-head:hover { color: #1976D2; }
    .news-time { font-size: 0.7rem; color: #95AAC9; margin-top: 4px; }
    
    .stock-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 10px 0;
        border-bottom: 1px solid #F1F3F8;
    }
    .stock-symbol { font-weight: 700; color: #12263F; font-size: 0.9rem; }
    .stock-p { font-weight: 700; color: #00D094; }
    .stock-p-neg { color: #FF4D4D; }
    
    /* BUTTONS */
    div.stButton > button {
        border-radius: 4px;
        text-transform: uppercase;
        font-size: 0.75rem;
        font-weight: 800;
        padding: 0.5rem 1rem;
        transition: all 0.2s ease;
    }
</style>
""", unsafe_allow_html=True)


class StockIntelligenceDashboard:
    """Main dashboard application"""

    def __init__(self):
        # Initialize authentication
        self.auth_manager = AuthenticationManager()
        
        # Initialize engines
        self.data_engine = YahooFinanceEngine()
        self.feature_engine = MarketIntelligenceEngine()
        self.model_engine = MultiModelPredictionEngine()
        self.viz_engine = StockVisualizationEngine()
        self.logo_manager = LogoManager()
        self.chatbot = StockChatbot()
        self.market_metadata_file = "market_metadata.json"
        
        # Ensure metadata file exists
        if not os.path.exists(self.market_metadata_file):
            with open(self.market_metadata_file, 'w') as f:
                json.dump({"industries": {}, "custom_tickers": {}}, f)

        # Session state initialization
        if 'symbol' not in st.session_state:
            st.session_state.symbol = 'AAPL'
        if 'interval' not in st.session_state:
            st.session_state.interval = '1d'
        if 'period' not in st.session_state:
            st.session_state.period = '3mo'
        if 'data' not in st.session_state:
            st.session_state.data = pd.DataFrame()
        if 'predictions' not in st.session_state:
            st.session_state.predictions = []
        if 'model_trained' not in st.session_state:
            st.session_state.model_trained = False
        if 'stock_info' not in st.session_state:
            st.session_state.stock_info = {}
        # Navigation history stack for back navigation
        if 'nav_history' not in st.session_state:
            st.session_state.nav_history = []
        # Gallery analyze selection state
        if 'gallery_analyze_symbol' not in st.session_state:
            st.session_state.gallery_analyze_symbol = None
        if 'custom_user_stocks' not in st.session_state:
            st.session_state.custom_user_stocks = {}
        if 'analysis_history' not in st.session_state:
            st.session_state.analysis_history = []
        
        # Load and merge dynamic metadata
        self._load_market_metadata()

        # Popular symbols with names
        self.popular_symbols_with_names = {
            # Tech & Communication
            'AAPL': 'Apple Inc.',
            'MSFT': 'Microsoft Corporation',
            'GOOGL': 'Alphabet Inc. (Google)',
            'AMZN': 'Amazon.com Inc.',
            'TSLA': 'Tesla Inc.',
            'META': 'Meta Platforms Inc.',
            'NVDA': 'NVIDIA Corporation',
            'AMD': 'Advanced Micro Devices Inc.',
            'INTC': 'Intel Corporation',
            'CSCO': 'Cisco Systems Inc.',
            'ORCL': 'Oracle Corporation',
            'IBM': 'International Business Machines',
            'NFLX': 'Netflix Inc.',
            
            # Financials
            'JPM': 'JPMorgan Chase & Co.',
            'BAC': 'Bank of America Corp',
            'GS': 'Goldman Sachs Group',
            'MS': 'Morgan Stanley',
            'WFC': 'Wells Fargo & Company',
            'V': 'Visa Inc.',
            'MA': 'Mastercard Inc.',

            # Retail & Consumer Goods
            'WMT': 'Walmart Inc.',
            'TGT': 'Target Corporation',
            'COST': 'Costco Wholesale Corp.',
            'PG': 'Procter & Gamble Co.',
            'KO': 'Coca-Cola Company',
            'PEP': 'PepsiCo Inc.',
            
            # Healthcare & Pharmaceuticals
            'JNJ': 'Johnson & Johnson',
            'PFE': 'Pfizer Inc.',
            'MRK': 'Merck & Co.',
            'ABBV': 'AbbVie Inc.',
            'UNH': 'UnitedHealth Group Inc.',
            'AZN': 'AstraZeneca PLC',

            # Telecommunications
            'T': 'AT&T Inc.',
            'VZ': 'Verizon Communications',
            'TMUS': 'T-Mobile US Inc.',

            # Automotive (Global)
            'TM': 'Toyota Motor Corp.',
            'F': 'Ford Motor Company',
            'GM': 'General Motors Company',
            'HMC': 'Honda Motor Co.',

            # Energy
            'XOM': 'Exxon Mobil Corporation',
            'CVX': 'Chevron Corporation',
            'SHEL': 'Shell plc',
            'BP': 'BP p.l.c.',

            # Industrials & Aerospace
            'BA': 'Boeing Company',
            'CAT': 'Caterpillar Inc.',
            'GE': 'General Electric Company',
            'MMM': '3M Company',
            'LMT': 'Lockheed Martin',

            # Aviation & Transport
            'DAL': 'Delta Air Lines',
            'UAL': 'United Airlines',
            'AAL': 'American Airlines',
            'UPS': 'United Parcel Service',
            'FDX': 'FedEx Corporation',

            # Media & Entertainment
            'DIS': 'The Walt Disney Company',
            'CMCSA': 'Comcast Corporation',
            # Media & Entertainment
            'DIS': 'The Walt Disney Company',
            'CMCSA': 'Comcast Corporation',
            'WBD': 'Warner Bros. Discovery',

            # Indian Stocks (BSE)
            'RELIANCE.BO': 'Reliance Industries Ltd.',
            'TCS.BO': 'Tata Consultancy Services',
            'HDFCBANK.BO': 'HDFC Bank Ltd.',
            'ICICIBANK.BO': 'ICICI Bank Ltd.',
            'INFY.BO': 'Infosys Ltd.',
            'BAJFINANCE.BO': 'Bajaj Finance Ltd.',
            'BHARTIARTL.BO': 'Bharti Airtel Ltd.',
            'MARUTI.BO': 'Maruti Suzuki India',
            'SUZLON.BO': 'Suzlon Energy Ltd.',
            'TMPV.BO': 'Tata Motors Passenger Vehicles (BSE)',
            'ITC.BO': 'ITC Ltd.',
            'LT.BO': 'Larsen & Toubro Ltd.',
            'SUNPHARMA.BO': 'Sun Pharma Ltd.',
            '^BSESN': 'BSE Sensex',
            
            # Indian Stocks (NSE)
            'RELIANCE.NS': 'Reliance Industries Ltd.',
            'TCS.NS': 'Tata Consultancy Services',
            'HDFCBANK.NS': 'HDFC Bank Ltd.',
            'ICICIBANK.NS': 'ICICI Bank Ltd.',
            'INFY.NS': 'Infosys Ltd.',
            'BAJFINANCE.NS': 'Bajaj Finance Ltd.',
            'BHARTIARTL.NS': 'Bharti Airtel Ltd.',
            'MARUTI.NS': 'Maruti Suzuki India',
            'SUZLON.NS': 'Suzlon Energy Ltd.',
            'TMPV.NS': 'Tata Motors Passenger Vehicles (NSE)',
            'ONGC.NS': 'Oil & Natural Gas Corp.',
            'ASIANPAINT.NS': 'Asian Paints Ltd.',
            '^NSEI': 'Nifty 50 Index',

            # Global ETFs & Indices
            'SPY': 'SPDR S&P 500 ETF',
            'QQQ': 'Invesco QQQ Trust',
            'DIA': 'SPDR Dow Jones ETF',
            'IWM': 'iShares Russell 2000',
            'VTI': 'Vanguard Total Market',
            
            # Commodities
            'GC=F': 'Gold Futures',
            'CL=F': 'Crude Oil Futures',
            'SI=F': 'Silver Futures',
            'HG=F': 'Copper Futures',
            'NG=F': 'Natural Gas Futures',
            'GLD': 'SPDR Gold Shares',
            'USO': 'United States Oil Fund',
            'SLV': 'iShares Silver Trust',
            'DBA': 'Invesco Agriculture ETF',
        }
        
        # --- Industry Master Map (Centralized for Dynamic Integration) ---
        self.industry_map = {
            "Tech & Communication": ["AAPL", "MSFT", "GOOGL", "META", "NVDA", "ADBE", "NFLX", "STNE", "INTU", "CRM"],
            "Financials": ["JPM", "BAC", "WFC", "GS", "MS", "V", "MA", "AXP", "PYPL", "BRK-B"],
            "Retail": ["AMZN", "WMT", "HD", "COST", "TGT", "BABA", "JD", "MELI", "SHOP", "EBAY"],
            "Healthcare": ["JNJ", "PFE", "UNH", "ABT", "ABBV", "BMY", "LLY", "MRK", "MRNA", "GILD"],
            "Automotive": ["TSLA", "TM", "F", "GM", "HMC", "RIVN", "LCID", "NIO", "XPEV", "LI"],
            "Energy": ["XOM", "CVX", "SHEL", "TTE", "BP", "COP", "SLB", "PBR", "EQNR", "OXY"],
            "Indian Markets": ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "ICICIBANK.NS", "INFY.NS", "TATAMOTORS.NS", "SBIN.NS", "BHARTIARTL.NS", "HINDUNILVR.NS", "ITC.NS"],
            "Indices & ETFs": ["^GSPC", "^DJI", "^IXIC", "^FTSE", "^N225", "^NSEI", "SPY", "QQQ", "IWM", "EEM"],
            "Commodities": ["GC=F", "CL=F", "SI=F", "HG=F", "NG=F"]
        }
        
        # Merge market metadata dynamic industries
        if hasattr(self, 'dynamic_industries'):
            self.industry_map.update(self.dynamic_industries)
        
        # Merge dynamically added stocks into the active selection list
        self.popular_symbols_with_names.update(st.session_state.custom_user_stocks)
        
        # Merge market metadata custom tickers
        if hasattr(self, 'dynamic_tickers'):
            self.popular_symbols_with_names.update(self.dynamic_tickers)

        # Interval options
        self.interval_options = {
            '1m': '1 Minute',
            '5m': '5 Minutes',
            '1h': '1 Hour',
            '1d': '1 Day',
            '1wk': '1 Week',
            '1mo': '1 Month'
        }

        # Period options
        self.period_options = {
            '1d': '1 Day',
            '5d': '5 Days',
            '1mo': '1 Month',
            '3mo': '3 Months',
            '6mo': '6 Months',
            '1y': '1 Year',
            '2y': '2 Years'
        }

    def get_currency_symbol(self, symbol: str = "") -> str:
        """Get currency symbol based on real-time sidebar preference"""
        if 'display_currency' in st.session_state:
            return st.session_state.display_currency
            
        user_info = self.auth_manager.get_user_info()
        if user_info and user_info.get('preferred_currency'):
            return user_info.get('preferred_currency', '$')
            
        return '$'

    def convert_value(self, value: float, from_currency: str = None) -> float:
        """Convert a value from stock base currency to sidebar display currency"""
        if value is None or not isinstance(value, (int, float)):
            return 0.0
            
        target_currency = self.get_currency_symbol()
        base_currency = from_currency or st.session_state.stock_info.get('currency', 'USD')
        
        # If already in target currency, return value
        if base_currency == target_currency:
            return float(value)
            
        rate = self.data_engine.get_exchange_rate(base_currency, target_currency)
        return float(value) * rate

    def _navigate_to(self, tab_name):
        """Navigate to a tab, pushing current tab to history stack"""
        current = st.session_state.get('active_tab', 'Dashboard')
        if current != tab_name:
            st.session_state.nav_history.append(current)
        st.session_state.active_tab = tab_name

    def _go_back(self):
        """Go back to the previous page from history stack"""
        if st.session_state.nav_history:
            prev = st.session_state.nav_history.pop()
            st.session_state.active_tab = prev
        else:
            st.session_state.active_tab = "Home"

    def _load_market_metadata(self):
        """Load custom industries and tickers from JSON"""
        try:
            if os.path.exists(self.market_metadata_file):
                with open(self.market_metadata_file, 'r') as f:
                    data = json.load(f)
                    self.dynamic_industries = data.get("industries", {})
                    self.dynamic_tickers = data.get("custom_tickers", {})
                    
                    # Also update main industry map if it exists
                    if hasattr(self, 'industry_map'):
                        self.industry_map.update(self.dynamic_industries)
            else:
                self.dynamic_industries = {}
                self.dynamic_tickers = {}
        except Exception as e:
            st.error(f"Error loading metadata: {e}")
            self.dynamic_industries = {}
            self.dynamic_tickers = {}

    def _save_market_metadata(self):
        """Save custom industries and tickers to JSON"""
        try:
            with open(self.market_metadata_file, 'w') as f:
                json.dump({
                    "industries": self.dynamic_industries,
                    "custom_tickers": self.dynamic_tickers
                }, f, indent=4)
        except Exception as e:
            st.error(f"Error saving metadata: {e}")

    def _add_new_industry(self, industry_name, tickers_str):
        """Parse tickers, fetch names, and save to metadata"""
        if not industry_name or not tickers_str:
            st.error("Please provide both industry name and tickers.")
            return

        # Parse tickers
        tickers = [t.strip().upper() for t in tickers_str.split(",") if t.strip()]
        if not tickers:
            st.error("No valid tickers found.")
            return

        new_tickers_map = {}
        valid_tickers = []
        with st.spinner(f"Discovering companies for {industry_name}..."):
            for ticker in tickers:
                test_data = self.data_engine.get_stock_data(ticker, period='1mo', interval='1d')
                if test_data.empty:
                    st.warning(f"No data found for {ticker} on Yahoo Finance. It will be skipped.")
                    continue
                valid_tickers.append(ticker)
                
                if ticker not in self.popular_symbols_with_names:
                    # Fetch name via data engine
                    info = self.data_engine.get_stock_info(ticker)
                    name = info.get('name', ticker)
                    new_tickers_map[ticker] = name
                else:
                    new_tickers_map[ticker] = self.popular_symbols_with_names[ticker]
                    
        if not valid_tickers:
            st.error("No valid tickers with data could be added.")
            return

        # Update live state for instant reflection
        self.dynamic_industries[industry_name] = valid_tickers
        self.dynamic_tickers.update(new_tickers_map)
        
        # Sync with master maps
        self.industry_map[industry_name] = valid_tickers
        self.popular_symbols_with_names.update(new_tickers_map)
        
        self._save_market_metadata()
        st.success(f"Industry '{industry_name}' added successfully!")
        st.rerun()

    def _calculate_optimal_entry_time(self, symbol: str) -> Dict:
        """Calculate the average 'daily dip' time based on last 5 days of 5m data"""
        try:
            # Check cache in session state to avoid redundant intensive calls
            cache_key = f"entry_time_{symbol}"
            if cache_key in st.session_state:
                last_calc, result = st.session_state[cache_key]
                if (datetime.now() - last_calc).total_seconds() < 3600: # 1 hour cache
                    return result

            # Fetch 5-minute data for the last 5 days
            data = self.data_engine.get_stock_data(symbol, interval='5m', period='5d')
            
            if data.empty:
                return {"window": "Morning Session", "status": "Ready", "time": "10:30 AM"}

            # Group by time and find average low
            data.index = pd.to_datetime(data.index)
            # Find the time of day with the lowest average price relative to the daily open
            daily_groups = data.groupby(data.index.date)
            normalized_lows = []
            
            for date, group in daily_groups:
                if len(group) > 0:
                    open_price = group['Open'].iloc[0]
                    # Get time of absolute low for the day
                    low_time = group['Low'].idxmin().time()
                    normalized_lows.append(low_time)

            if not normalized_lows:
                return {"window": "10:15 AM - 11:00 AM", "status": "Estimated"}

            # Calculate "Average" time (heuristically taking the median)
            normalized_lows.sort()
            avg_time = normalized_lows[len(normalized_lows) // 2]
            
            # Format window (approx 45 mins)
            base_dt = datetime.combine(datetime.today(), avg_time)
            start_window = (base_dt - timedelta(minutes=20)).strftime("%I:%M %p")
            end_window = (base_dt + timedelta(minutes=25)).strftime("%I:%M %p")
            
            result = {
                "window": f"{start_window} - {end_window}",
                "status": "Power hour detected",
                "time": avg_time.strftime("%I:%M %p")
            }
            
            st.session_state[cache_key] = (datetime.now(), result)
            return result
        except Exception as e:
            print(f"Error calculating entry time: {e}")
            return {"window": "10:30 AM - 11:15 AM", "status": "Market Standard"}

    def run(self):
        """Run the dashboard application"""
        
        # Check authentication
        if not self.auth_manager.is_authenticated():
            self.auth_manager.render_login_page()
            return

        # Sidebar (Rendered first to ensure state is consistent)
        self._render_sidebar()

        # Initialize active_tab if not present
        if 'active_tab' not in st.session_state:
            st.session_state.active_tab = "Home"

        # === TOP NAVIGATION BAR (Bloomberg Method) ===
        # Mapping image labels to application tabs
        nav_mapping = {
            "Home": "Home",
            "Analysis": "Dashboard",
            "Markets": "Market Gallery"
        }
        
        # Inject custom CSS for the dark wrapper
        st.markdown('<div class="nav-wrapper">', unsafe_allow_html=True)
        
        # Navigation columns
        nav_cols = st.columns([1, 0.8, 0.8, 5.5, 0.9])
        
        for i, (label, target) in enumerate(nav_mapping.items()):
            with nav_cols[i]:
                is_active = st.session_state.active_tab == target
                btn_type = "primary" if is_active else "secondary"
                if st.button(label.upper(), key=f"topnav_{label}", use_container_width=True, type=btn_type):
                    st.session_state.active_tab = target
                    st.rerun()
        
        with nav_cols[-1]:
            if st.button("LOGOUT", key="topnav_logout", use_container_width=True, type="secondary"):
                self.auth_manager.logout()
                st.rerun()
        
        # Auto-refresh loop for Live Signal Sync
        if st.session_state.get('live_sync') and not st.session_state.data.empty:
            import time
            if 'last_refresh' not in st.session_state:
                st.session_state.last_refresh = time.time()
            
            if time.time() - st.session_state.last_refresh > 60:
                st.session_state.last_refresh = time.time()
                self._trigger_fetch(st.session_state.symbol)
                st.rerun()

        # Page Rendering
        if st.session_state.active_tab == "Home":
            self._render_welcome_screen()
        elif st.session_state.active_tab == "Dashboard":
            if st.session_state.data.empty:
                st.warning("Please select a stock symbol and click 'Analyze' to begin.")
                self._render_welcome_screen()
            else:
                self._render_dashboard()
        elif st.session_state.active_tab == "History":
            self._render_history_page()
        elif st.session_state.active_tab == "Market Gallery":
            self._render_market_gallery()
        elif st.session_state.active_tab == "Profile":
            self.auth_manager.render_profile_manager()

        # Handle Force Fetch from Floating Assistant
        if st.session_state.get('force_fetch'):
            st.session_state.force_fetch = False
            self._trigger_fetch(st.session_state.symbol)

        # Render floating chatbot assistant
        self.chatbot.render_floating_assistant(
            current_symbol=st.session_state.get('symbol'),
            predictions=st.session_state.get('predictions')
        )

    def _render_sidebar(self):
        """Render sidebar controls with integrated profile"""
        with st.sidebar:

            # ADMINISTRATOR (Integrated into Taskbar/Sidebar)
            user_info = self.auth_manager.get_user_info() or {}
            username = self.auth_manager.get_current_user()
            
            if username:
                p_photo_sidebar = user_info.get('profile_photo', '')
                full_name_val = str(user_info.get('full_name', 'User'))
                parts_sidebar = full_name_val.split()
                display_name_sidebar = (parts_sidebar[0] if parts_sidebar else "User")
                
                # Premium Sidebar Profile Item
                st.markdown(f"""
                <style>
                    .sidebar-profile {{
                        display: flex;
                        align-items: center;
                        gap: 12px;
                        padding: 15px 0;
                        margin-bottom: 10px;
                    }}
                    .sidebar-avatar {{
                        width: 42px;
                        height: 42px;
                        border-radius: 50%;
                        border: 2px solid #1E3E5E;
                        object-fit: cover;
                        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
                    }}
                    .sidebar-placeholder {{
                        width: 42px;
                        height: 42px;
                        background: #F1F3F8;
                        border-radius: 50%;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        font-size: 1.3rem;
                        border: 2px solid #1E3E5E;
                        color: #1E3E5E;
                    }}
                </style>
                <div class="sidebar-profile">
                    {f'<img src="data:image/png;base64,{p_photo_sidebar}" class="sidebar-avatar">' if p_photo_sidebar else '<div class="sidebar-placeholder">👤</div>'}
                    <div style="font-weight: 700; color: #12263F; font-size: 1.1rem;">{display_name_sidebar}</div>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button("Manage Profile Settings", use_container_width=True, key="sidebar_profile_btn"):
                    st.session_state.active_tab = "Profile"
                    st.rerun()
            
            st.markdown("---")
            st.markdown("### Stock Selection")
            
            # --- Industry & Asset Selection (Dynamic Integration) ---
            industry_list = ["All Industries"] + list(self.industry_map.keys())
            
            selected_industry = st.selectbox("Select Industry", options=industry_list, key="ind_sel_sidebar")
            
            if selected_industry != "All Industries":
                user_info = self.auth_manager.get_user_info() or {}
                favs = user_info.get('favorites', [])
                is_fav_ind = any(f.get('id') == selected_industry and f.get('is_industry') for f in favs)
                if st.button("⭐ Remove Industry" if is_fav_ind else "☆ Favorite Industry", key="fav_ind_btn", use_container_width=True):
                    username = self.auth_manager.get_current_user()
                    if username:
                        self.auth_manager.toggle_favorite(username, selected_industry, is_industry=True)
                        st.rerun()

            base_symbols = list(self.popular_symbols_with_names.keys())
            
            if selected_industry != "All Industries":
                base_symbols = self.industry_map.get(selected_industry, base_symbols)
            
            combined_options = [f"{s} - {self.popular_symbols_with_names.get(s, s)}" for s in base_symbols]
            final_symbol = st.session_state.symbol
            if combined_options:
                sel_opt = st.selectbox("Select Ticker", options=combined_options, key="tick_sel_sidebar")
                final_symbol = sel_opt.split(" - ")[0]
            
            # Interval selection
            selected_interval = st.selectbox(
                "Time Interval",
                options=list(self.interval_options.keys()),
                format_func=lambda x: self.interval_options[x],
                index=list(self.interval_options.keys()).index(st.session_state.interval)
                if st.session_state.interval in self.interval_options else 3,
                key="interval_select"
            )

            # Period selection
            selected_period = st.selectbox(
                "Time Period",
                options=list(self.period_options.keys()),
                format_func=lambda x: self.period_options[x],
                index=list(self.period_options.keys()).index(st.session_state.period)
                if st.session_state.period in self.period_options else 3,
                key="period_select"
            )

            if st.button("Analyze Now", type="primary", use_container_width=True, key="anal_btn_sidebar"):
                st.session_state.interval = selected_interval
                st.session_state.period = selected_period
                self._trigger_fetch(final_symbol)

            st.markdown("---")
            st.markdown("### ⭐ Favorites")
            user_info = self.auth_manager.get_user_info() or {}
            favs = user_info.get('favorites', [])
            if favs:
                fav_stocks = [f['id'] for f in favs if not f.get('is_industry')]
                fav_inds = [f['id'] for f in favs if f.get('is_industry')]
                
                if fav_stocks:
                    st.markdown("**Stocks**")
                    for s in fav_stocks:
                        if st.button(f"📊 {s}", key=f"sb_fav_{s}", use_container_width=True):
                            self._trigger_fetch(s)
                            
                if fav_inds:
                    st.markdown("**Industries**")
                    for ind in fav_inds:
                        if ind in self.industry_map or ind == "All Industries":
                            if st.button(f"🏢 {ind}", key=f"sb_fav_ind_{ind}", use_container_width=True):
                                st.session_state.ind_sel_sidebar = ind
                                st.rerun()
            else:
                st.caption("No favorites added yet.")

            st.markdown("---")
            st.markdown("### ⚡ Live Intelligence")
            st.session_state.live_sync = st.toggle("Live Signal Sync", value=st.session_state.get('live_sync', False))
            
            with st.expander("➕ Add New Industry", expanded=False):
                new_ind_name = st.text_input("Industry Name", placeholder="e.g. AI Semiconductors")
                new_ind_tickers = st.text_area("Tickers (Comma separated)", placeholder="e.g. NVDA, AMD, INTC")
                if st.button("Create Industry", use_container_width=True, type="primary"):
                    if new_ind_name and new_ind_tickers:
                        self._add_new_industry(new_ind_name, new_ind_tickers)
                    else:
                        st.warning("Please fill all fields.")
            
            with st.expander("🗑️ Delete Items", expanded=False):
                del_type = st.radio("What would you like to delete?", ["Industry", "Stock Symbol"])
                if del_type == "Industry":
                    custom_inds = list(self.dynamic_industries.keys())
                    if custom_inds:
                        del_ind_name = st.selectbox("Select Industry to Delete", custom_inds)
                        if st.button("Delete Industry", use_container_width=True, type="primary"):
                            if del_ind_name in self.dynamic_industries:
                                del self.dynamic_industries[del_ind_name]
                                if del_ind_name in self.industry_map:
                                    del self.industry_map[del_ind_name]
                                self._save_market_metadata()
                                st.success(f"Industry '{del_ind_name}' deleted successfully!")
                                st.rerun()
                    else:
                        st.info("No custom industries to delete.")
                else:
                    custom_ticks = list(self.dynamic_tickers.keys())
                    if custom_ticks:
                        del_tick_name = st.selectbox("Select Symbol to Delete", custom_ticks)
                        if st.button("Delete Symbol", use_container_width=True, type="primary"):
                            if del_tick_name in self.dynamic_tickers:
                                del self.dynamic_tickers[del_tick_name]
                                if del_tick_name in self.popular_symbols_with_names:
                                    del self.popular_symbols_with_names[del_tick_name]
                                for ind, t_list in self.dynamic_industries.items():
                                    if del_tick_name in t_list:
                                        t_list.remove(del_tick_name)
                                        if ind in self.industry_map and del_tick_name in self.industry_map[ind]:
                                            self.industry_map[ind].remove(del_tick_name)
                                self._save_market_metadata()
                                st.success(f"Symbol '{del_tick_name}' deleted successfully!")
                                st.rerun()
                    else:
                        st.info("No custom symbols to delete.")
            
            if st.session_state.live_sync:
                st.info("Auto-refreshing every 60s.")

            st.markdown("---")

            st.markdown("---")
            st.markdown("### Global Settings")
            
            # Interactive Currency Picker as requested by user
            currency_opts = {"$": "USD ($)", "₹": "INR (₹)", "€": "EUR (€)", "£": "GBP (£)"}
            
            # Default to profile preference or USD
            user_pref = self.auth_manager.get_user_info().get('preferred_currency', '$') if self.auth_manager.get_user_info() else '$'
            
            st.session_state.display_currency = st.radio(
                "Final Result Currency:",
                options=list(currency_opts.keys()),
                format_func=lambda x: currency_opts[x],
                index=list(currency_opts.keys()).index(user_pref) if user_pref in currency_opts else 0,
                help="Choose the currency for all price displays and prediction boxes"
            )
            
            st.markdown("---")

            st.markdown("---")
            st.markdown("### Quick Actions")

            # Model retraining
            if st.button("Retrain Models", use_container_width=True):
                if not st.session_state.data.empty:
                    with st.spinner("Retraining models..."):
                        self._train_models(st.session_state.data)
                        st.success("Models retrained successfully!")

            # Download data
            if not st.session_state.data.empty:
                csv = st.session_state.data.to_csv()
                st.download_button(
                    label="Download Data",
                    data=csv,
                    file_name=f"{st.session_state.symbol}_data.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            st.markdown("---")
            st.markdown("### 🛠️ Utilities")
            if st.button("📜 Research History", use_container_width=True, type="secondary"):
                st.session_state.active_tab = "History"
                st.rerun()
            
            st.markdown("---")



    def _render_welcome_screen(self):
        """Render professional welcome screen inspired by Bloomberg/Yahoo Finance portals"""

        # --- HEADER ---
        st.markdown("""
        <div class="main-title-container">
            <h1 class="main-title">STOCK PREDICT ANALYSIS</h1>
            <p class="main-subtitle">Future Update & Live Prediction & Defined Market Analysis</p>
        </div>
        """, unsafe_allow_html=True)

        # --- TOP INDICES ---
        idx_col1, idx_col2, idx_col3 = st.columns(3)
        with idx_col1:
            self._render_index_box("DOW JONES", "34,838.20", "+235.67", "0.68%", True)
        with idx_col2:
            self._render_index_box("S&P 500", "4,515.77", "+32.45", "0.75%", True)
        with idx_col3:
            self._render_index_box("NASDAQ", "14,031.81", "+145.23", "1.12%", True)

        st.markdown("<br>", unsafe_allow_html=True)

        # --- NEWS, GAINERS, LOSERS ---
        col_news, col_gain, col_lose = st.columns([1.5, 1, 1])
        
        with col_news:
            st.markdown('<div class="portal-card"><div class="portal-card-title">MARKET NEWS <span>LIVE</span></div>', unsafe_allow_html=True)
            news_items = [
                ("Tech Stocks Rally as Investors Gain Confidence", "15m ago"),
                ("Federal Reserve Signals Rate Hike Pause", "1h ago"),
                ("Oil Prices Higher as Supply Concerns Mount", "2h ago"),
                ("Retail Sector Shows Strong Q4 Performance", "4h ago")
            ]
            for head, time in news_items:
                st.markdown(f'<div class="news-item"><div class="news-head">{head}</div><div class="news-time">{time}</div></div>', unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with col_gain:
            st.markdown('<div class="portal-card"><div class="portal-card-title">TOP GAINERS</div>', unsafe_allow_html=True)
            gainers = [("TSLA", "+5.87%"), ("SHOP", "+4.32%"), ("NVDA", "+3.95%"), ("AMD", "+2.88%")]
            for sym, perc in gainers:
                st.markdown(f'<div class="stock-row"><span class="stock-symbol">{sym}</span><span class="stock-p">{perc} ▲</span></div>', unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with col_lose:
            st.markdown('<div class="portal-card"><div class="portal-card-title">TOP LOSERS</div>', unsafe_allow_html=True)
            losers = [("ZM", "-3.12%"), ("PTON", "-2.85%"), ("F", "-2.47%"), ("INTC", "-1.95%")]
            for sym, perc in losers:
                st.markdown(f'<div class="stock-row"><span class="stock-symbol">{sym}</span><span class="stock-p-neg">{perc} ▼</span></div>', unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        # --- LIVE STOCK CHART (Sample/Preview) ---
        st.markdown('<div class="main-title-container" style="text-align:left; border-bottom:none; margin-top:40px;"><h3>LIVE STOCK CHART</h3></div>', unsafe_allow_html=True)
        
        # Create professional sample chart
        dates = pd.date_range(end=datetime.now(), periods=100, freq='D')
        base = 150
        trend = np.linspace(0, 15, 100)
        noise = np.random.normal(0, 1.2, 100).cumsum()
        sample_close = base + trend + noise
        
        sample_data = pd.DataFrame({
            'Open': sample_close * 0.99,
            'High': sample_close * 1.01,
            'Low': sample_close * 0.98,
            'Close': sample_close,
            'Volume': np.random.randint(2000000, 8000000, 100)
        }, index=dates)

        fig = self.viz_engine.create_main_chart(sample_data, show_predictions=False)
        fig.update_layout(height=450, margin={"l": 0, "r": 0, "t": 10, "b": 10}, template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)

    def _render_index_box(self, name, value, change, perc, positive=True):
        """Helper to render an index box with sparkline"""
        change_class = "index-change" if positive else "index-change change-neg"
        box_class = "index-card" if positive else "index-card index-card-neg"
        arrow = "▲" if positive else "▼"
        
        # Sparkline SVG
        path = "M0,20 L10,15 L20,18 L30,10 L40,12 L50,5 L60,8 L70,2 L80,5 L90,1 L100,4" if positive else \
               "M0,5 L10,10 L20,8 L30,15 L40,12 L50,20 L60,18 L70,25 L80,22 L90,30 L100,28"
        color = "#00D094" if positive else "#FF4D4D"
        
        st.markdown(f"""
        <div class="{box_class}">
            <div class="index-label">{name}</div>
            <div class="index-price">{value}</div>
            <div style="display: flex; justify-content: space-between; align-items: flex-end;">
                <div class="{change_class}">{change} ({perc}) {arrow}</div>
                <svg width="80" height="30" viewBox="0 0 100 30">
                    <path d="{path}" fill="none" stroke="{color}" stroke-width="3"/>
                </svg>
            </div>
        </div>
        """, unsafe_allow_html=True)

    def _trigger_fetch(self, symbol):
        """Helper to trigger stock fetch from welcome screen buttons"""
        try:
            # Use session state interval/period if set (e.g. from gallery), else defaults
            period = st.session_state.get('period', '1y')
            interval = st.session_state.get('interval', '1d')
            
            stock_info = self.data_engine.get_stock_info(symbol)
            st.session_state.stock_info = stock_info
            
            data = self.data_engine.get_stock_data(symbol, period=period, interval=interval)
            
            if not data.empty:
                st.session_state.data = data
                # Only train/update if symbol changed or predictions are missing
                if st.session_state.get('symbol') != symbol or not st.session_state.get('predictions'):
                    st.session_state.symbol = symbol
                    st.session_state.period = period
                    st.session_state.interval = interval
                    st.session_state.active_tab = "Dashboard"
                    
                    processed_data = self.feature_engine.add_technical_indicators(data)
                    self._train_models(processed_data)
                else:
                    st.session_state.active_tab = "Dashboard"
                
                st.rerun()
            else:
                st.error(f"No data found for {symbol}")
        except Exception as e:
            st.error(f"Error: {str(e)}")

    def _render_dashboard(self):
        """Render main dashboard"""

        data = st.session_state.data
        symbol = st.session_state.symbol

        # 1. Display stock header
        self._render_stock_header()

        # 2. Top metrics row
        #         # 2. Market Basics Row (4 Columns: Price, Range, Volume, RSI)
        st.markdown('<div style="margin-bottom: 25px;">', unsafe_allow_html=True)
        m_col1, m_col2, m_col3, m_col4 = st.columns(4)
        
        # Get last close price for prediction calculation
        last_close = data['Close'].iloc[-1] if not data.empty else 0
        currency = self.get_currency_symbol()

        with m_col1:
            # Live Price
            quote = self.data_engine.get_live_quote(symbol)
            if quote:
                price = quote.get('price', 0)
                change = quote.get('change', 0)
                change_pct = quote.get('change_percent', 0)
                delta_prefix = "+" if change >= 0 else ""
                c_price = self.convert_value(price)
                
                st.markdown(f"""
                <div style="background: white; padding: 15px; border-radius: 12px; border: 1px solid #E3F2FD; box-shadow: 0 4px 6px rgba(0,0,0,0.05); text-align: center; height: 120px; display: flex; flex-direction: column; justify-content: center;">
                    <p style="margin: 0; font-size: 0.75rem; color: #78909C; font-weight: bold; text-transform: uppercase;">Live Price</p>
                    <h3 style="margin: 5px 0; color: #0D47A1; font-size: 1.4rem;">{currency}{c_price:,.2f}</h3>
                    <p style="margin: 0; font-size: 0.85rem; color: {'#1976D2' if change >= 0 else '#D32F2F'}; font-weight: 600;">{delta_prefix}{change_pct:.2f}%</p>
                </div>
                """, unsafe_allow_html=True)

        with m_col2:
            # Daily Range
            if not data.empty:
                day_high = data['High'].iloc[-1] if 'High' in data.columns else 0
                day_low = data['Low'].iloc[-1] if 'Low' in data.columns else 0
                c_high = self.convert_value(day_high)
                c_low = self.convert_value(day_low)

                st.markdown(f"""
                <div style="background: white; padding: 15px; border-radius: 12px; border: 1px solid #E3F2FD; box-shadow: 0 4px 6px rgba(0,0,0,0.05); text-align: center; height: 120px; display: flex; flex-direction: column; justify-content: center;">
                    <p style="margin: 0; font-size: 0.75rem; color: #78909C; font-weight: bold; text-transform: uppercase;">Daily Range</p>
                    <h4 style="margin: 5px 0; color: #0D47A1; font-size: 0.95rem;">{currency}{c_low:,.2f} - {currency}{c_high:,.2f}</h4>
                    <p style="margin: 0; font-size: 0.7rem; color: #90A4AE;">Intraday High/Low</p>
                </div>
                """, unsafe_allow_html=True)

        with m_col3:
            # Volume
            if not data.empty:
                volume = data['Volume'].iloc[-1] if 'Volume' in data.columns else 0
                avg_volume = data['Volume'].mean() if len(data) > 0 else 0
                volume_ratio = volume / avg_volume if avg_volume > 0 else 1
                vol_color = "#2E7D32" if volume_ratio > 1.2 else "#D32F2F" if volume_ratio < 0.8 else "#546E7A"
                v_str = f"{volume / 1e6:.1f}M" if volume >= 1e6 else f"{volume / 1e3:.1f}K" if volume >= 1e3 else f"{volume:,.0f}"

                st.markdown(f"""
                <div style="background: white; padding: 15px; border-radius: 12px; border: 1px solid #E3F2FD; box-shadow: 0 4px 6px rgba(0,0,0,0.05); text-align: center; height: 120px; display: flex; flex-direction: column; justify-content: center;">
                    <p style="margin: 0; font-size: 0.75rem; color: #78909C; font-weight: bold; text-transform: uppercase;">Volume</p>
                    <h3 style="margin: 5px 0; color: #0D47A1; font-size: 1.4rem;">{v_str}</h3>
                    <p style="margin: 0; font-size: 0.8rem; color: {vol_color}; font-weight: 600;">{volume_ratio:.1f}x Avg</p>
                </div>
                """, unsafe_allow_html=True)

        with m_col4:
            # RSI
            if 'RSI' in data.columns and not data.empty:
                rsi = data['RSI'].iloc[-1]
                rsi_status = "Overbought" if rsi > 70 else "Oversold" if rsi < 30 else "Neutral"
                rsi_color = "#D32F2F" if rsi > 70 else "#2E7D32" if rsi < 30 else "#546E7A"

                st.markdown(f"""
                <div style="background: white; padding: 15px; border-radius: 12px; border: 1px solid #E3F2FD; box-shadow: 0 4px 6px rgba(0,0,0,0.05); text-align: center; height: 120px; display: flex; flex-direction: column; justify-content: center;">
                    <p style="margin: 0; font-size: 0.75rem; color: #78909C; font-weight: bold; text-transform: uppercase;">RSI (14)</p>
                    <h3 style="margin: 5px 0; color: #0D47A1; font-size: 1.4rem;">{rsi:.1f}</h3>
                    <p style="margin: 0; font-size: 0.8rem; color: {rsi_color}; font-weight: 600;">{rsi_status}</p>
                </div>
                """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)

        # 3. Intelligence Section (Clean & Well-Aligned)
        st.markdown('<div style="margin-bottom: 30px;">', unsafe_allow_html=True)
        ai_col1, ai_col2, ai_col3 = st.columns(3)

        with ai_col1:
            # Predicted Value Card (Instant Logic: Live Price vs Daily Range)
            if not data.empty:
                # Calculate instant trend target (as requested)
                sma20 = data['SMA_20'].iloc[-1] if 'SMA_20' in data.columns else (data['Close'].rolling(window=20).mean().iloc[-1] if len(data) >= 20 else last_close)
                day_high = data['High'].iloc[-1]
                day_low = data['Low'].iloc[-1]
                
                # Logic: Compare Live Price vs Daily Range
                # Target is the weighted average tending towards the high for bullish momentum
                initial_target = (last_close + day_high) / 2
                
                target_diff = initial_target - last_close
                target_pct = (target_diff / last_close) * 100
                
                # Status based on SMA20 position
                is_bullish = last_close >= sma20
                badge_text = "MARKET STRENGTH" if is_bullish else "MARKET CAUTION"
                badge_color = "#2E7D32" if is_bullish else "#D32F2F"
                panel_color = "#1976D2" if is_bullish else "#D32F2F"
                insight_msg = "Bullish: Price above SMA20. Trend remains strong." if is_bullish else \
                              "Caution: Price below SMA20. Potential for loss or correction during analysis."
                
                # Visual bar positions
                range_total = (day_high - day_low) if day_high != day_low else 1
                live_pos = max(0, min(100, ((last_close - day_low) / range_total) * 100))
                target_pos = max(0, min(100, ((initial_target - day_low) / range_total) * 100))

                st.markdown(f"""
                <div style="background: white; padding: 25px; border-radius: 12px; border: 1px solid #E3F2FD; box-shadow: 0 4px 6px rgba(0,0,0,0.05); height: 300px; display: flex; flex-direction: column; justify-content: center; text-align: center; position: relative;">
                    <div style="position: absolute; top: 15px; left: 50%; transform: translateX(-50%);">
                        <span style="background: {badge_color}; color: white; padding: 4px 12px; border-radius: 20px; font-size: 0.75rem; font-weight: 800; letter-spacing: 0.05em;">{badge_text}</span>
                    </div>
                    <p style="margin: 20px 0 0 0; font-size: 0.8rem; color: #546E7A; font-weight: 800; text-transform: uppercase;">PREDICTED VALUE</p>
                    <h1 style="margin: 5px 0; color: #12263F; font-size: 2.6rem; font-weight: 900;">{currency}{self.convert_value(initial_target):,.2f}</h1>
                    <p style="margin: 0; font-size: 0.85rem; color: #78909C; font-weight: 600;">Initial Trend Target (AI Processing...)</p>
                    <div style="margin: 20px 0; height: 8px; background: #ECEFF1; border-radius: 4px; position: relative;">
                        <div style="position: absolute; left: 0; width: 100%; height: 100%; background: linear-gradient(90deg, #D32F2F, #2E7D32); opacity: 0.1; border-radius: 4px;"></div>
                        <div style="position: absolute; left: {live_pos}%; width: 2px; height: 16px; top: -4px; background: #12263F; z-index: 2;"></div>
                        <div style="position: absolute; left: {target_pos}%; width: 4px; height: 16px; top: -4px; background: {panel_color}; border-radius: 2px; box-shadow: 0 0 5px {panel_color}; z-index: 3;"></div>
                    </div>
                    <div style="display: flex; justify-content: space-between; font-size: 0.7rem; color: #90A4AE; font-weight: 700; margin-bottom: 15px;">
                        <span>LOW: {currency}{self.convert_value(day_low):,.2f}</span>
                        <span>HIGH: {currency}{self.convert_value(day_high):,.2f}</span>
                    </div>
                    <div style="background: #F1F8FF; padding: 10px; border-radius: 8px; border: 1px solid #D1E9FF; text-align: left; display: flex; align-items: flex-start; gap: 8px;">
                        <span style="font-size: 1.1rem;">💡</span>
                        <div>
                            <p style="margin: 0; font-size: 0.75rem; color: #12263F; font-weight: 800; text-transform: uppercase;">INITIAL INSIGHT</p>
                            <p style="margin: 2px 0 0 0; font-size: 0.75rem; color: #455A64; line-height: 1.2;">{insight_msg}</p>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

        with ai_col2:
            # Predicting Time Card (Dynamic Timing Engine)
            if not data.empty:
                entry_intel = self._calculate_optimal_entry_time(symbol)
                latest_pred = st.session_state.predictions[-1] if st.session_state.predictions else {}
                bullish_prob = latest_pred.get('bullish_prob', 0.5)
                
                # Dynamic Logic: Multi-Factor Intelligence
                rsi = data['RSI'].iloc[-1] if 'RSI' in data.columns else 50
                sma20 = data['SMA_20'].iloc[-1] if 'SMA_20' in data.columns else last_close
                
                # Calculate a Timing Score (0 to 10)
                timing_score = 5 # Start at neutral
                if bullish_prob > 0.505: timing_score += 2
                if bullish_prob < 0.495: timing_score -= 2
                if rsi < 35: timing_score += 4 # Strong oversold buy signal
                if rsi > 65: timing_score -= 4 # Strong overbought sell signal
                if last_close > sma20: timing_score += 2 # Momentum support
                if last_close < sma20: timing_score -= 2 # Bearish trend
                
                # Final Decision
                if timing_score >= 6:
                    timing_val = "GOOD TIME"
                    timing_color = "#2E7D32" # Green
                    timing_bg = "#E8F5E9"
                    timing_icon = "✅"
                elif timing_score <= 4:
                    timing_val = "BAD TIME"
                    timing_color = "#D32F2F" # Red
                    timing_bg = "#FFEBEE"
                    timing_icon = "❌"
                else:
                    timing_val = "NEUTRAL / WAIT"
                    timing_color = "#546E7A" # Grey/Blue-Grey
                    timing_bg = "#F5F7F9"
                    timing_icon = "⚖️"

                st.markdown(f"""
                <div style="background: white; padding: 25px; border-radius: 12px; border: 1px solid #E3F2FD; box-shadow: 0 4px 6px rgba(0,0,0,0.05); height: 300px; display: flex; flex-direction: column; justify-content: center; text-align: center;">
                    <p style="margin: 0; font-size: 0.8rem; color: #546E7A; font-weight: 800; text-transform: uppercase; letter-spacing: 0.05em;">PREDICTING TIME</p>
                    <div style="background: {timing_bg}; padding: 18px; border-radius: 12px; margin: 15px 0; border: 1px solid {timing_color}44;">
                        <h2 style="margin: 0; color: {timing_color}; font-size: 1.8rem; font-weight: 900;">{timing_icon} {timing_val}</h2>
                    </div>
                    <div style="background: #F8F9FA; padding: 15px; border-radius: 8px; border: 1px solid #ECEFF1;">
                        <p style="margin: 0; font-size: 0.75rem; color: #78909C; font-weight: 800;">OFFICIAL ENTRY WINDOW</p>
                        <p style="margin: 5px 0 0 0; font-size: 1.15rem; color: {timing_color}; font-weight: 900;">{entry_intel['window']}</p>
                    </div>
                </div>
                """, unsafe_allow_html=True)

        with ai_col3:
            # Profit & Loss Prediction Card
            if not data.empty:
                # 1. Expected Profit (Derived from Predicted Target)
                # Using the initial_target calculated in ai_col1 (we'll re-calculate or share it)
                day_high = data['High'].iloc[-1]
                target_price = (last_close + day_high) / 2
                profit_pct = max(0, (target_price / last_close) - 1)
                
                # 2. Possible Loss (Derived from ATR / Volatility)
                atr = data['ATR'].iloc[-1] if 'ATR' in data.columns else (last_close * 0.02)
                loss_pct = (atr / last_close) * 1.2 # 1.2x ATR as a standard stop-loss risk
                
                # 3. Currency Conversion for ₹30,000 baseline
                base_inr = 30000
                # Convert the base investment to the target currency
                base_investment = self.convert_value(base_inr, from_currency="INR")
                
                profit_val = base_investment * profit_pct
                loss_val = base_investment * loss_pct

                st.markdown(f"""
                <div style="background: white; padding: 25px; border-radius: 12px; border: 1px solid #E3F2FD; box-shadow: 0 4px 6px rgba(0,0,0,0.05); height: 300px; display: flex; flex-direction: column; justify-content: center; text-align: center;">
                    <p style="margin: 0; font-size: 0.8rem; color: #546E7A; font-weight: 800; text-transform: uppercase; letter-spacing: 0.05em;">P&L PREDICTION</p>
                    <div style="margin: 15px 0; padding: 12px; background: #E8F5E9; border-radius: 10px; border: 1px solid #2E7D3233;">
                        <p style="margin: 0; font-size: 0.7rem; color: #2E7D32; font-weight: 800; text-transform: uppercase;">EXPECTED PROFIT</p>
                        <h2 style="margin: 2px 0; color: #1B5E20; font-size: 1.6rem; font-weight: 900;">+{profit_pct:.1%} <span style="font-size: 1rem; opacity: 0.8;">({currency}{profit_val:,.0f})</span></h2>
                    </div>
                    <div style="margin: 0; padding: 12px; background: #FFEBEE; border-radius: 10px; border: 1px solid #D32F2F33;">
                        <p style="margin: 0; font-size: 0.7rem; color: #D32F2F; font-weight: 800; text-transform: uppercase;">POSSIBLE LOSS</p>
                        <h2 style="margin: 2px 0; color: #B71C1C; font-size: 1.6rem; font-weight: 900;">-{loss_pct:.1%} <span style="font-size: 1rem; opacity: 0.8;">({currency}{loss_val:,.0f})</span></h2>
                    </div>
                    <p style="margin: 15px 0 0 0; font-size: 0.7rem; color: #90A4AE; font-weight: 600; font-style: italic;">Based on {currency}{base_investment:,.0f} Example Investment</p>
                </div>
                """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)

        # 3. Prediction List & History Section (Consolidated signal overview)
        if st.session_state.predictions:
            with st.expander("AI Prediction History & List", expanded=False):
                st.markdown("### Recent Model Signals")
                # Create a dataframe for the last 7 predictions
                pred_count = min(7, len(st.session_state.predictions))
                recent_preds = st.session_state.predictions[-pred_count:][::-1] # Reverse to get latest first
                
                history_data = []
                # Use dates from data index if they match
                indices = data.index[-pred_count:][::-1]
                
                for idx, pred in enumerate(recent_preds):
                    date_str = indices[idx].strftime('%Y-%m-%d') if idx < len(indices) else f"T-{idx}"
                    direction = pred.get('direction', 'neutral').upper()
                    conf = f"{pred.get('confidence', 0)*100:.1f}%"
                    prob = f"{pred.get('bullish_prob', 0)*100:.1f}%"
                    
                    history_data.append({
                        "Date": date_str,
                        "Signal": direction,
                        "Confidence": conf,
                        "Bullish Prob": prob
                    })
                
                st.table(history_data)

        # Main chart
        st.markdown("### Interactive Analysis Chart")

        # Create chart with predictions
        fig = self.viz_engine.create_main_chart(
            data,
            st.session_state.predictions,
            show_predictions=True
        )

        st.plotly_chart(fig, use_container_width=True)

        # Bottom panels - Technical Indicator Options
        st.markdown("### Technical Analysis")
        
        # Initialize indicator selection state
        if 'selected_indicator' not in st.session_state:
            st.session_state.selected_indicator = None
        
        # Option buttons for indicators
        ind_col1, ind_col2, ind_col3, ind_col4 = st.columns(4)
        with ind_col1:
            if st.button("Moving Average", key="btn_ma", use_container_width=True, 
                        type="primary" if st.session_state.selected_indicator == "MA" else "secondary"):
                st.session_state.selected_indicator = "MA" if st.session_state.selected_indicator != "MA" else None
                st.rerun()
        with ind_col2:
            if st.button("RSI", key="btn_rsi", use_container_width=True,
                        type="primary" if st.session_state.selected_indicator == "RSI" else "secondary"):
                st.session_state.selected_indicator = "RSI" if st.session_state.selected_indicator != "RSI" else None
                st.rerun()
        with ind_col3:
            if st.button("MACD", key="btn_macd", use_container_width=True,
                        type="primary" if st.session_state.selected_indicator == "MACD" else "secondary"):
                st.session_state.selected_indicator = "MACD" if st.session_state.selected_indicator != "MACD" else None
                st.rerun()
        with ind_col4:
            if st.button("Bollinger Bands", key="btn_bb", use_container_width=True,
                        type="primary" if st.session_state.selected_indicator == "BB" else "secondary"):
                st.session_state.selected_indicator = "BB" if st.session_state.selected_indicator != "BB" else None
                st.rerun()
        
        # Display selected indicator details
        if st.session_state.selected_indicator == "MA":
            st.markdown("---")
            st.markdown("#### Moving Averages")
            if 'SMA_20' in data.columns and 'SMA_50' in data.columns:
                sma_20 = data['SMA_20'].iloc[-1]
                sma_50 = data['SMA_50'].iloc[-1]
                currency = self.get_currency_symbol()
                
                ma_col1, ma_col2 = st.columns(2)
                with ma_col1:
                    st.metric("SMA 20", f"{currency}{self.convert_value(sma_20):.2f}")
                with ma_col2:
                    st.metric("SMA 50", f"{currency}{self.convert_value(sma_50):.2f}")
                
                # Golden/Death cross
                if len(data) > 1:
                    prev_sma_20 = data['SMA_20'].iloc[-2]
                    prev_sma_50 = data['SMA_50'].iloc[-2]
                    if sma_20 > sma_50 and prev_sma_20 <= prev_sma_50:
                        st.success("🟢 Golden Cross Detected (Bullish Signal)")
                    elif sma_20 < sma_50 and prev_sma_20 >= prev_sma_50:
                        st.error("🔴 Death Cross Detected (Bearish Signal)")
                    elif sma_20 > sma_50:
                        st.info("Uptrend (SMA20 > SMA50)")
                    else:
                        st.info("Downtrend (SMA20 < SMA50)")
            else:
                st.info("Moving Average data not available. Try a longer time period.")
        
        elif st.session_state.selected_indicator == "RSI":
            st.markdown("---")
            st.markdown("#### Relative Strength Index (RSI)")
            if 'RSI' in data.columns:
                rsi = data['RSI'].iloc[-1]
                st.metric("Current RSI", f"{rsi:.1f}")
                
                if rsi > 70:
                    st.error(f"RSI: {rsi:.1f} — Overbought zone. Consider taking profits.")
                elif rsi < 30:
                    st.success(f"RSI: {rsi:.1f} — Oversold zone. Potential buying opportunity.")
                else:
                    st.info(f"RSI: {rsi:.1f} — Neutral range.")
                
                # RSI chart
                rsi_fig = go.Figure()
                rsi_fig.add_trace(go.Scatter(x=data.index, y=data['RSI'], name='RSI', line={"color": "#1976D2", "width": 2}))
                rsi_fig.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="Overbought (70)")
                rsi_fig.add_hline(y=30, line_dash="dash", line_color="green", annotation_text="Oversold (30)")
                rsi_fig.update_layout(height=300, margin=dict(l=0, r=0, t=30, b=0), template='plotly_white', title='RSI Over Time')
                st.plotly_chart(rsi_fig, use_container_width=True)
            else:
                st.info("RSI data not available. Try a longer time period.")
        
        elif st.session_state.selected_indicator == "MACD":
            st.markdown("---")
            st.markdown("#### MACD (Moving Average Convergence Divergence)")
            if 'MACD' in data.columns and 'MACD_Signal' in data.columns:
                macd = data['MACD'].iloc[-1]
                signal = data['MACD_Signal'].iloc[-1]
                
                macd_col1, macd_col2 = st.columns(2)
                with macd_col1:
                    st.metric("MACD Line", f"{macd:.4f}")
                with macd_col2:
                    st.metric("Signal Line", f"{signal:.4f}")
                
                if macd > signal:
                    st.success("MACD above signal line — Bullish momentum")
                else:
                    st.warning("MACD below signal line — Bearish momentum")
                
                # MACD chart
                macd_fig = go.Figure()
                macd_fig.add_trace(go.Scatter(x=data.index, y=data['MACD'], name='MACD', line={"color": "#1976D2", "width": 2}))
                macd_fig.add_trace(go.Scatter(x=data.index, y=data['MACD_Signal'], name='Signal', line={"color": "#FF6B6B", "width": 2}))
                if 'MACD_Hist' in data.columns:
                    colors = ['#2ED573' if v >= 0 else '#FF4757' for v in data['MACD_Hist']]
                    macd_fig.add_trace(go.Bar(x=data.index, y=data['MACD_Hist'], name='Histogram', marker_color=colors, opacity=0.5))
                macd_fig.update_layout(height=300, margin=dict(l=0, r=0, t=30, b=0), template='plotly_white', title='MACD Chart')
                st.plotly_chart(macd_fig, use_container_width=True)
            else:
                st.info("MACD data not available. Try a longer time period.")
        
        elif st.session_state.selected_indicator == "BB":
            st.markdown("---")
            st.markdown("#### Bollinger Bands")
            if 'BB_High' in data.columns and 'BB_Low' in data.columns:
                bb_high = data['BB_High'].iloc[-1]
                bb_low = data['BB_Low'].iloc[-1]
                current_price = data['Close'].iloc[-1]
                bb_position = (current_price - bb_low) / (bb_high - bb_low) if bb_high != bb_low else 0.5
                currency = self.get_currency_symbol()
                
                bb_col1, bb_col2, bb_col3 = st.columns(3)
                with bb_col1:
                    st.metric("Upper Band", f"{currency}{self.convert_value(bb_high):.2f}")
                with bb_col2:
                    st.metric("Band Position", f"{bb_position:.1%}")
                with bb_col3:
                    st.metric("Lower Band", f"{currency}{self.convert_value(bb_low):.2f}")
                
                if current_price > bb_high:
                    st.warning("Price above upper band — Overbought")
                elif current_price < bb_low:
                    st.warning("Price below lower band — Oversold")
                else:
                    st.success("Price within normal Bollinger range")
                
                # Bollinger Bands chart
                bb_fig = go.Figure()
                bb_fig.add_trace(go.Scatter(x=data.index, y=data['Close'], name='Close', line={"color": "#1976D2", "width": 2}))
                bb_fig.add_trace(go.Scatter(x=data.index, y=data['BB_High'], name='Upper Band', line={"color": "#FF6B6B", "width": 1, "dash": "dash"}))
                bb_fig.add_trace(go.Scatter(x=data.index, y=data['BB_Low'], name='Lower Band', line={"color": "#2ED573", "width": 1, "dash": "dash"}, fill='tonexty', fillcolor='rgba(46, 213, 115, 0.08)'))
                bb_fig.update_layout(height=300, margin=dict(l=0, r=0, t=30, b=0), template='plotly_white', title='Bollinger Bands')
                st.plotly_chart(bb_fig, use_container_width=True)
            else:
                st.info("Bollinger Bands data not available. Try a longer time period.")

    def _render_stock_header(self):
        """Render stock header with name and details"""

        stock_info = st.session_state.stock_info

        # Create header container
        st.markdown('<div class="stock-header">', unsafe_allow_html=True)

        # Create columns for logo and info
        col_logo, col_info = st.columns([1, 4])

        with col_logo:
            # Use LogoManager to render the logo
            logo_html = self.logo_manager.get_logo_html(st.session_state.symbol)
            st.markdown(logo_html, unsafe_allow_html=True)

        with col_info:
            c1, c2 = st.columns([3, 1])
            with c1:
                # Company name and symbol
                st.markdown(
                    f'<div class="company-name">{stock_info.get("name", st.session_state.symbol)} ({st.session_state.symbol})</div>',
                    unsafe_allow_html=True)
            with c2:
                user_info = self.auth_manager.get_user_info() or {}
                favs = user_info.get('favorites', [])
                is_fav = any(f.get('id') == st.session_state.symbol and not f.get('is_industry') for f in favs)
                
                if st.button("⭐ Remove Favorite" if is_fav else "☆ Add to Favorites", key="fav_stock_btn"):
                    username = self.auth_manager.get_current_user()
                    if username:
                        self.auth_manager.toggle_favorite(username, st.session_state.symbol, is_industry=False)
                        st.rerun()

            # Company details row
            col_details1, col_details2, col_details3 = st.columns(3)

            with col_details1:
                if stock_info.get('sector') != 'N/A':
                    st.markdown(f'<div class="company-details"><strong>Sector:</strong> {stock_info["sector"]}</div>',
                                unsafe_allow_html=True)
                if stock_info.get('industry') != 'N/A':
                    st.markdown(
                        f'<div class="company-details"><strong>Industry:</strong> {stock_info["industry"]}</div>',
                        unsafe_allow_html=True)

            with col_details2:
                if stock_info.get('exchange') != 'N/A':
                    st.markdown(
                        f'<div class="company-details"><strong>Exchange:</strong> {stock_info["exchange"]}</div>',
                        unsafe_allow_html=True)
                if stock_info.get('currency'):
                    st.markdown(
                        f'<div class="company-details"><strong>Currency:</strong> {stock_info["currency"]}</div>',
                        unsafe_allow_html=True)

            with col_details3:
                # Key metrics
                if stock_info.get('market_cap', 0) > 0:
                    market_cap_formatted = self._format_market_cap(stock_info['market_cap'], st.session_state.symbol)
                    st.markdown(
                        f'<div class="company-details"><strong>Market Cap:</strong> {market_cap_formatted}</div>',
                        unsafe_allow_html=True)

                if stock_info.get('pe_ratio') != 'N/A' and isinstance(stock_info['pe_ratio'], (int, float)):
                    st.markdown(
                        f'<div class="company-details"><strong>P/E Ratio:</strong> {stock_info["pe_ratio"]:.1f}</div>',
                        unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

        # Display company overview in expander
        if stock_info.get('summary') and stock_info['summary'] != 'No description available.':
            with st.expander("Company Overview", expanded=False):
                st.write(stock_info['summary'])

                # Display additional info in columns
                col_info1, col_info2 = st.columns(2)

                with col_info1:
                    if stock_info.get('website') != 'N/A':
                        st.markdown(f"**Website:** [{stock_info['website']}]({stock_info['website']})")

                    if stock_info.get('employees') != 'N/A':
                        st.markdown(f"**Employees:** {stock_info['employees']:,}")

                with col_info2:
                    if stock_info.get('beta') != 'N/A' and isinstance(stock_info['beta'], (int, float)):
                        st.markdown(f"**Beta:** {stock_info['beta']:.2f}")

                    if stock_info.get('dividend_yield', 0) > 0:
                        st.markdown(f"**Dividend Yield:** {stock_info['dividend_yield']:.2f}%")

                # 52-week range
                if stock_info.get('fifty_two_week_low', 0) > 0 and stock_info.get('fifty_two_week_high', 0) > 0:
                    currency_header = self.get_currency_symbol()
                    c_low = self.convert_value(stock_info['fifty_two_week_low'])
                    c_high = self.convert_value(stock_info['fifty_two_week_high'])
                    st.markdown(
                        f"**52-Week Range:** {currency_header}{c_low:.2f} - {currency_header}{c_high:.2f}")

        st.markdown("---")

    def _format_market_cap(self, market_cap, symbol):
        """Format market cap with real-time conversion"""
        if market_cap is None:
            return "N/A"
            
        currency = self.get_currency_symbol()
        # Convert market cap value
        market_cap = self.convert_value(market_cap)
        
        if market_cap >= 1e12:
            return f"{currency}{market_cap / 1e12:.2f}T"
        elif market_cap >= 1e9:
            return f"{currency}{market_cap / 1e9:.2f}B"
        elif market_cap >= 1e6:
            return f"{currency}{market_cap / 1e6:.2f}M"
        elif market_cap >= 1e3:
            return f"{currency}{market_cap / 1e3:.2f}K"
        else:
            return f"{currency}{market_cap:.2f}"

    def _train_models(self, data: pd.DataFrame):
        """Train models on current data (SILENT)"""
        try:
            # Generate features
            X, y = self.feature_engine.generate_features(data)

            if X.empty:
                return

            # Train models (Quietly)
            self.model_engine.train_models(X, y, retrain=False)
            st.session_state.model_trained = True

            # Generate predictions quietly (Last 60 days only for chart)
            subset_X = X.tail(60) if len(X) > 60 else X
            predictions = self.model_engine.predict_batch(subset_X)
            
            # Pre-fill empty slots for older dates to keep chart alignment
            pad_count = len(X) - len(predictions)
            st.session_state.predictions = [{'direction': 'neutral', 'confidence': 0}] * pad_count + predictions

        except Exception as e:
            pass # Silent failure to avoid interrupts

    def _render_ai_insights(self, prediction: Dict):
        """Render AI insights panel"""

        direction = prediction.get('direction', 'neutral')
        confidence = prediction.get('confidence', 0)
        bullish_prob = prediction.get('bullish_prob', 0.5)

        # Determine CSS class
        if direction == 'bullish':
            css_class = 'prediction-bullish'
            icon = "🚀 BULL"
            sentiment = "Strong Buy"
            color = "#1976D2"
        elif direction == 'bearish':
            css_class = 'prediction-bearish'
            icon = "📉 BEAR"
            sentiment = "Strong Sell"
            color = "#546E7A"
        else:
            css_class = 'prediction-neutral'
            icon = "➡️ NEUT"
            sentiment = "Hold"
            color = "#90A4AE"

        st.markdown(f'<div class="{css_class}">', unsafe_allow_html=True)

        col1, col2 = st.columns([1, 3])

        with col1:
            st.markdown(f"### {icon}")

        with col2:
            st.markdown(f"**AI Outlook:** <span style='color:{color}; font-weight:bold;'>{direction.upper()}</span>",
                        unsafe_allow_html=True)
            st.markdown(f"**Confidence:** {confidence:.1%}")
            st.markdown(f"**Bullish Probability:** {bullish_prob:.1%}")
            st.markdown(f"**Sentiment:** {sentiment}")

        st.markdown('</div>', unsafe_allow_html=True)

        # Model-specific predictions
        if 'model_predictions' in prediction:
            st.markdown("**Model Consensus:**")

            model_preds = prediction['model_predictions']
            model_probs = prediction.get('model_probabilities', {})
            model_weights = prediction.get('model_weights', {})

            cols = st.columns(len(model_preds))

            for idx, (model_name, pred) in enumerate(model_preds.items()):
                with cols[idx]:
                    prob = model_probs.get(model_name, 0.5)
                    weight = model_weights.get(model_name, 0.33)

                    pred_text = "Bull" if pred == 1 else "Bear"
                    pred_color = "green" if pred == 1 else "red"

                    st.metric(
                        label=f"{model_name.upper()}",
                        value=pred_text,
                        delta=f"{prob:.1%}",
                        delta_color="normal"
                    )
                    st.caption(f"Weight: {weight:.1%}")

    def _render_technical_indicators(self, data: pd.DataFrame):
        """Render technical indicators panel"""

        if data.empty:
            return

        # Create columns for indicators
        col1, col2 = st.columns(2)

        with col1:
            # Moving averages
            if 'SMA_20' in data.columns and 'SMA_50' in data.columns:
                sma_20 = data['SMA_20'].iloc[-1]
                sma_50 = data['SMA_50'].iloc[-1]
                current_price = data['Close'].iloc[-1]

                st.markdown("**Moving Averages:**")
                currency = self.get_currency_symbol()
                st.write(f"SMA 20: {currency}{self.convert_value(sma_20):.2f}")
                st.write(f"SMA 50: {currency}{self.convert_value(sma_50):.2f}")

                # Golden/Death cross
                if len(data) > 1:
                    prev_sma_20 = data['SMA_20'].iloc[-2] if len(data) > 1 else sma_20
                    prev_sma_50 = data['SMA_50'].iloc[-2] if len(data) > 1 else sma_50

                    if sma_20 > sma_50 and prev_sma_20 <= prev_sma_50:
                        st.success("🟢 Golden Cross Detected (Bullish Signal)")
                    elif sma_20 < sma_50 and prev_sma_20 >= prev_sma_50:
                        st.error("🔴 Death Cross Detected (Bearish Signal)")
                    elif sma_20 > sma_50:
                        st.info("🟡 Uptrend (SMA20 > SMA50)")
                    else:
                        st.info("🟡 Downtrend (SMA20 < SMA50)")

            # MACD
            if 'MACD' in data.columns and 'MACD_Signal' in data.columns:
                macd = data['MACD'].iloc[-1]
                signal = data['MACD_Signal'].iloc[-1]

                st.markdown("**MACD:**")
                st.write(f"MACD: {macd:.4f}")
                st.write(f"Signal: {signal:.4f}")

                if macd > signal:
                    st.success("MACD above signal line (Bullish)")
                else:
                    st.warning("MACD below signal line (Bearish)")

        with col2:
            # RSI
            if 'RSI' in data.columns:
                rsi = data['RSI'].iloc[-1]

                st.markdown("**RSI:**")

                # RSI gauge
                if rsi > 70:
                    st.error(f"RSI: {rsi:.1f} (Overbought - Consider selling)")
                elif rsi < 30:
                    st.success(f"RSI: {rsi:.1f} (Oversold - Consider buying)")
                else:
                    st.info(f"RSI: {rsi:.1f} (Neutral)")

            # Bollinger Bands
            if 'BB_High' in data.columns and 'BB_Low' in data.columns:
                bb_high = data['BB_High'].iloc[-1]
                bb_low = data['BB_Low'].iloc[-1]
                current_price = data['Close'].iloc[-1]
                bb_position = (current_price - bb_low) / (bb_high - bb_low) if bb_high != bb_low else 0.5

                st.markdown("**Bollinger Bands:**")
                st.write(f"Position: {bb_position:.1%}")
                
                c_high = self.convert_value(bb_high)
                c_low = self.convert_value(bb_low)
                st.write(f"Upper: {currency}{c_high:.2f}")
                st.write(f"Lower: {currency}{c_low:.2f}")

                if current_price > bb_high:
                    st.warning("Price above upper band (Overbought)")
                elif current_price < bb_low:
                    st.warning("Price below lower band (Oversold)")
                else:
                    st.success("Price within normal range")

            # Volume analysis
            if 'Volume_Ratio' in data.columns:
                volume_ratio = data['Volume_Ratio'].iloc[-1]

                st.markdown("**Volume Analysis:**")
                st.write(f"Volume Ratio: {volume_ratio:.2f}x")

                if volume_ratio > 1.5:
                    st.info("High volume - Strong interest")
                elif volume_ratio < 0.5:
                    st.info("Low volume - Weak interest")
                else:
                    st.info("Normal volume")

    def _render_predictions_page(self):
        """Dedicated page for Predictions as requested by user"""
        st.markdown(f"## 🔮 AI Prediction Discovery: {st.session_state.symbol}")
        
        if not st.session_state.predictions:
            st.info("No prediction data available. Please analyze an asset first.")
            return

        latest_pred = st.session_state.predictions[-1]
        
        # Premium Prediction Header
        col_side, col_main = st.columns([1, 2.5])
        
        with col_side:
            self._render_ai_insights(latest_pred)
            
        with col_main:
            # Highlight "Prediction Value" prominently
            last_close = st.session_state.data['Close'].iloc[-1]
            bullish_prob = latest_pred.get('bullish_prob', 0.5)
            move_pct = (bullish_prob - 0.5) * 0.1
            pred_price = last_close * (1 + move_pct)
            
            currency = self.get_currency_symbol()
            c_pred = self.convert_value(pred_price)
            c_last = self.convert_value(last_close)
            
            st.markdown(f"""
            <div style="background: white; padding: 2rem; border-radius: 16px; border: 1px solid #E3F2FD; box-shadow: 0 10px 30px rgba(0,0,0,0.05); text-align: center;">
                <h3 style="margin-top: 0; color: #546E7A; font-weight: 500;">TARGET PREDICTION VALUE</h3>
                <h1 style="font-size: 4rem; margin: 10px 0; color: #12263F;">{currency}{c_pred:.2f}</h1>
                <p style="font-size: 1.2rem; color: #95AAC9;">Current Base: {currency}{c_last:.2f} &nbsp;|&nbsp; <strong>{'+' if move_pct >= 0 else ''}{move_pct*100:.2f}% Expected</strong></p>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")
        
        # Detailed Model Explanations
        st.markdown("### 🧬 AI Architecture Breakdown")
        exp_col1, exp_col2, exp_col3 = st.columns(3)
        
    def _render_history_page(self):
        """Render the Stock Analysis History page"""
        st.markdown("## 📜 Analysis History")
        st.write("Keep track of your research and recently analyzed assets.")

        if not st.session_state.analysis_history:
            st.info("Your analysis history is currently empty. Analyze some stocks to see them here!")
            return

        # Clear history button
        if st.button("Clear All History", type="secondary"):
            st.session_state.analysis_history = []
            st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)
        
        currency = self.get_currency_symbol()

        for idx, entry in enumerate(st.session_state.analysis_history):
            symbol = entry.get('symbol', 'N/A')
            name = entry.get('name', symbol)
            timestamp = entry.get('timestamp', 'N/A')
            price = entry.get('price', 0)
            signal = entry.get('signal', 'neutral')
            conf = entry.get('confidence', 0)
            
            # Formatting for display
            c_price = self.convert_value(price)
            panel_color = "#1976D2" if signal == 'bullish' else "#D32F2F" if signal == 'bearish' else "#546E7A"
            icon = "📈" if signal == 'bullish' else "📉" if signal == 'bearish' else "📊"
            
            # Container for each history item
            with st.container():
                col1, col2, col3, col4, col5 = st.columns([1, 2, 1.5, 1.5, 1])
                
                with col1:
                    st.markdown(f"#### {symbol}")
                
                with col2:
                    st.write(f"**{name}**")
                    st.caption(f"Analyzed on: {timestamp}")
                
                with col3:
                    st.markdown(f"<span style='color: #12263F; font-weight: bold;'>{currency}{c_price:.2f}</span>", unsafe_allow_html=True)
                    st.caption("Price at Analysis")
                    
                with col4:
                    st.markdown(f"<span style='color: {panel_color}; font-weight: bold;'>{icon} {signal.upper()}</span>", unsafe_allow_html=True)
                    st.caption(f"Confidence: {conf:.1%}")
                    
                with col5:
                    if st.button("View", key=f"view_hist_{idx}", use_container_width=True):
                        self._trigger_fetch(symbol)
                
                st.markdown("---")

    def _render_market_gallery(self):
        """Render a gallery of all companies with their logos"""
        st.markdown("## Market Assets Gallery")

        st.write("Browse and select assets to analyze. Click 'Analyze' to configure time settings and load the data.")
        
        # --- If a symbol is selected for analysis, show interval/period picker ---
        if st.session_state.gallery_analyze_symbol:
            sym = st.session_state.gallery_analyze_symbol
            name = self.popular_symbols_with_names.get(sym, sym)
            
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #0D47A1, #1976D2); padding: 1.5rem 2rem; border-radius: 16px; color: white; margin-bottom: 1.5rem;">
                <h3 style="color: white; margin: 0;">Configure Analysis for {sym}</h3>
                <p style="opacity: 0.85; margin: 5px 0 0 0;">{name}</p>
            </div>
            """, unsafe_allow_html=True)
            
            sel_col1, sel_col2 = st.columns(2)
            with sel_col1:
                gallery_interval = st.selectbox(
                    "Time Interval",
                    options=list(self.interval_options.keys()),
                    format_func=lambda x: self.interval_options[x],
                    index=3,  # Default to 1 Day
                    key="gallery_interval_select"
                )
            with sel_col2:
                gallery_period = st.selectbox(
                    "Time Period",
                    options=list(self.period_options.keys()),
                    format_func=lambda x: self.period_options[x],
                    index=3,  # Default to 3 Months
                    key="gallery_period_select"
                )
            
            btn_col1, btn_col2 = st.columns(2)
            with btn_col1:
                if st.button("🔍 Start Analysis", type="primary", use_container_width=True, key="gallery_start_analyze"):
                    st.session_state.interval = gallery_interval
                    st.session_state.period = gallery_period
                    st.session_state.gallery_analyze_symbol = None
                    self._trigger_fetch(sym)
            with btn_col2:
                if st.button("Cancel", use_container_width=True, key="gallery_cancel_analyze"):
                    st.session_state.gallery_analyze_symbol = None
                    st.rerun()
            
            st.markdown("---")
        
        # Group symbols by category (Dynamically using centralized industry map)
        categories = self.industry_map
        
        for category, symbols in categories.items():
            st.markdown(f"### {category}")
            
            # Create a grid
            num_cols = 4
            for i in range(0, len(symbols), num_cols):
                cols = st.columns(num_cols)
                for j in range(num_cols):
                    if i + j < len(symbols):
                        sym = symbols[i + j]
                        with cols[j]:
                            # Create a nice card for each company
                            name = self.popular_symbols_with_names.get(sym, sym)
                            logo_html = self.logo_manager.get_logo_html(sym, size=60)
                            
                            st.markdown(f"""<div class="gallery-card">{logo_html}<div style="font-weight:bold;margin-top:10px;color:#2c3e50;">{sym}</div><div style="font-size:0.8rem;color:#7f8c8d;height:35px;overflow:hidden;margin-top:5px;line-height:1.2;">{name}</div></div>""", unsafe_allow_html=True)
                            
                            if st.button(f"Analyze", key=f"gal_btn_{sym}", use_container_width=True, type="primary"):
                                st.session_state.gallery_analyze_symbol = sym
                                st.session_state.symbol = sym
                                st.rerun()
            
            st.markdown("<br>", unsafe_allow_html=True)
        
        st.markdown("---")


def main():
    """Main application entry point"""

    # Initialize dashboard
    dashboard = StockIntelligenceDashboard()

    # Run the dashboard
    dashboard.run()


if __name__ == "__main__":
    main()
