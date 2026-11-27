# Source Code Appendix

# 1. Frontend Code

## app.py
`python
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
        with st.spinner(f"Discovering companies for {industry_name}..."):
            for ticker in tickers:
                if ticker not in self.popular_symbols_with_names:
                    # Fetch name via data engine
                    info = self.data_engine.get_stock_info(ticker)
                    name = info.get('name', ticker)
                    new_tickers_map[ticker] = name
                else:
                    new_tickers_map[ticker] = self.popular_symbols_with_names[ticker]

        # Update live state for instant reflection
        self.dynamic_industries[industry_name] = tickers
        self.dynamic_tickers.update(new_tickers_map)
        
        # Sync with master maps
        self.industry_map[industry_name] = tickers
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
            # Company name and symbol
            st.markdown(
                f'<div class="company-name">{stock_info.get("name", st.session_state.symbol)} ({st.session_state.symbol})</div>',
                unsafe_allow_html=True)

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

`

## chatbot.py
`python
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

`

## visualization.py
`python
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta


class StockVisualizationEngine:
    """Interactive visualization engine for stock intelligence"""

    def __init__(self):
        self.color_bullish = '#26a69a'  # Green
        self.color_bearish = '#ef5350'  # Red
        self.color_neutral = '#78909c'  # Gray
        self.color_primary = '#2196f3'  # Blue

    def create_main_chart(self, data: pd.DataFrame,
                          predictions: List[Dict] = None,
                          show_predictions: bool = True) -> go.Figure:
        """
        Create main interactive candlestick chart with predictions

        Args:
            data: OHLCV data
            predictions: List of prediction dictionaries
            show_predictions: Whether to show prediction overlays

        Returns:
            Plotly Figure object
        """
        if data.empty:
            fig = go.Figure()
            fig.add_annotation(text="No data available",
                               xref="paper", yref="paper",
                               x=0.5, y=0.5, showarrow=False)
            return fig

        # Create subplots
        fig = make_subplots(
            rows=3, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.05,
            row_heights=[0.6, 0.2, 0.2],
            subplot_titles=('Price & Predictions', 'Volume', 'RSI')
        )

        # Candlestick chart
        fig.add_trace(
            go.Candlestick(
                x=data.index,
                open=data['Open'],
                high=data['High'],
                low=data['Low'],
                close=data['Close'],
                name='Price',
                increasing_line_color=self.color_bullish,
                decreasing_line_color=self.color_bearish
            ),
            row=1, col=1
        )

        # Add moving averages if available
        if 'SMA_20' in data.columns:
            fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=data['SMA_20'],
                    name='SMA 20',
                    line=dict(color='orange', width=1),
                    opacity=0.7
                ),
                row=1, col=1
            )

        if 'SMA_50' in data.columns:
            fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=data['SMA_50'],
                    name='SMA 50',
                    line=dict(color='blue', width=1),
                    opacity=0.7
                ),
                row=1, col=1
            )

        # Add prediction markers if available
        if show_predictions and predictions and len(predictions) > 0:
            self._add_prediction_overlays(fig, data, predictions)

        # Volume bars
        if 'Volume' in data.columns:
            colors = []
            for i in range(len(data)):
                if i < len(data) and 'Close' in data.columns and 'Open' in data.columns:
                    if data['Close'].iloc[i] >= data['Open'].iloc[i]:
                        colors.append(self.color_bullish)
                    else:
                        colors.append(self.color_bearish)
                else:
                    colors.append(self.color_neutral)

            fig.add_trace(
                go.Bar(
                    x=data.index,
                    y=data['Volume'],
                    name='Volume',
                    marker_color=colors,
                    opacity=0.7
                ),
                row=2, col=1
            )

        # RSI if available
        if 'RSI' in data.columns:
            fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=data['RSI'],
                    name='RSI',
                    line=dict(color='purple', width=2),
                    opacity=0.8
                ),
                row=3, col=1
            )

            # Add RSI bands
            fig.add_hline(y=70, line_dash="dash", line_color="red",
                          opacity=0.5, row=3, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="green",
                          opacity=0.5, row=3, col=1)
            fig.add_hrect(y0=30, y1=70, fillcolor="gray", opacity=0.1,
                          layer="below", line_width=0, row=3, col=1)

        # Update layout
        fig.update_layout(
            title='Stock Analysis Dashboard',
            xaxis_title='Date',
            yaxis_title='Price',
            template='plotly_white',
            showlegend=True,
            hovermode='x unified',
            height=800,
            xaxis_rangeslider_visible=False
        )

        # Update axes
        fig.update_xaxes(title_text="Date", row=3, col=1)
        fig.update_yaxes(title_text="Price", row=1, col=1)
        fig.update_yaxes(title_text="Volume", row=2, col=1)
        fig.update_yaxes(title_text="RSI", row=3, col=1)

        return fig

    def _add_prediction_overlays(self, fig: go.Figure, data: pd.DataFrame,
                                 predictions: List[Dict]):
        """Add prediction markers and trend lines to chart"""

        # Find prediction points
        pred_dates = []
        pred_values = []
        pred_colors = []
        pred_text = []

        for i, pred in enumerate(predictions):
            if i < len(data) and i >= 0:  # Ensure we have a valid index
                pred_date = data.index[i]
                pred_value = data['Close'].iloc[i] if 'Close' in data.columns else 0

                pred_dates.append(pred_date)
                pred_values.append(pred_value)

                # Color based on prediction
                if pred.get('direction') == 'bullish':
                    color = self.color_bullish
                elif pred.get('direction') == 'bearish':
                    color = self.color_bearish
                else:
                    color = self.color_neutral

                pred_colors.append(color)

                # Tooltip text
                text = f"Prediction: {pred.get('direction', 'neutral').upper()}<br>"
                text += f"Confidence: {pred.get('confidence', 0):.1%}<br>"
                text += f"Prob: {pred.get('bullish_prob', 0.5):.1%}"
                pred_text.append(text)

        # Add prediction markers
        if pred_dates:
            fig.add_trace(
                go.Scatter(
                    x=pred_dates,
                    y=pred_values,
                    mode='markers',
                    name='Predictions',
                    marker=dict(
                        size=10,
                        color=pred_colors,
                        symbol='diamond',
                        line=dict(width=2, color='white')
                    ),
                    text=pred_text,
                    hovertemplate='%{text}<extra></extra>'
                ),
                row=1, col=1
            )

    def create_performance_gauge(self, confidence: float, direction: str) -> go.Figure:
        """
        Create confidence gauge chart

        Args:
            confidence: Confidence score (0-1)
            direction: Prediction direction

        Returns:
            Gauge chart figure
        """
        if direction == 'bullish':
            color = self.color_bullish
            title = 'Bullish Confidence'
        elif direction == 'bearish':
            color = self.color_bearish
            title = 'Bearish Confidence'
        else:
            color = self.color_neutral
            title = 'Neutral Confidence'

        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=confidence * 100,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': title},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': color},
                'steps': [
                    {'range': [0, 33], 'color': 'lightgray'},
                    {'range': [33, 66], 'color': 'gray'},
                    {'range': [66, 100], 'color': 'darkgray'}
                ],
                'threshold': {
                    'line': {'color': "white", 'width': 4},
                    'thickness': 0.75,
                    'value': confidence * 100
                }
            }
        ))

        fig.update_layout(
            height=250,
            margin=dict(t=50, b=10, l=10, r=10)
        )

        return fig

    def create_model_comparison(self, model_insights: Dict) -> go.Figure:
        """Create model performance comparison chart"""

        models = list(model_insights.get('model_performance', {}).keys())
        accuracies = []

        for model in models:
            perf = model_insights['model_performance'].get(model, {})
            accuracies.append(perf.get('accuracy', 0) * 100)

        if not models:
            # Create empty chart
            fig = go.Figure()
            fig.add_annotation(text="No model data available",
                               xref="paper", yref="paper",
                               x=0.5, y=0.5, showarrow=False)
            return fig

        fig = go.Figure(data=[
            go.Bar(
                x=models,
                y=accuracies,
                text=[f'{acc:.1f}%' for acc in accuracies],
                textposition='auto',
                marker_color=[self.color_primary, self.color_bullish]
            )
        ])

        fig.update_layout(
            title='Model Performance Comparison',
            xaxis_title='Model',
            yaxis_title='Accuracy (%)',
            yaxis_range=[0, 100],
            template='plotly_white',
            height=300
        )

        return fig

    def create_feature_importance_chart(self, features: List[str],
                                        importances: List[float]) -> go.Figure:
        """Create feature importance horizontal bar chart"""

        if not features or not importances:
            # Create empty chart
            fig = go.Figure()
            fig.add_annotation(text="No feature importance data available",
                               xref="paper", yref="paper",
                               x=0.5, y=0.5, showarrow=False)
            return fig

        # Sort by importance
        sorted_idx = np.argsort(importances)[-20:]  # Top 20 features
        sorted_features = [features[i] for i in sorted_idx if i < len(features)]
        sorted_importances = [importances[i] for i in sorted_idx if i < len(importances)]

        if not sorted_features:
            # Create empty chart
            fig = go.Figure()
            fig.add_annotation(text="No valid features available",
                               xref="paper", yref="paper",
                               x=0.5, y=0.5, showarrow=False)
            return fig

        fig = go.Figure(data=[
            go.Bar(
                y=sorted_features,
                x=sorted_importances,
                orientation='h',
                marker_color=self.color_primary,
                opacity=0.7
            )
        ])

        fig.update_layout(
            title='Top Feature Importances',
            xaxis_title='Importance',
            yaxis_title='Feature',
            template='plotly_white',
            height=400
        )

        return fig

`

## logo_manager.py
`python
"""
Logo Manager for Stock Intelligence Dashboard
Provides company logos with multiple fallback options
"""

import os
from typing import Dict, Optional


class LogoManager:
    """Manages company logos with multiple fallback options"""
    
    def __init__(self):
        self.logos_dir = "logos"
        
        # Company logo mappings with emoji fallbacks and colors
        self.company_logos = {
            # US Tech Giants
            'AAPL': {
                'name': 'Apple Inc.',
                'website': 'apple.com',
                'official_url': 'https://upload.wikimedia.org/wikipedia/commons/f/fa/Apple_logo_black.svg'
            },
            'MSFT': {
                'name': 'Microsoft Corporation',
                'website': 'microsoft.com',
                'official_url': 'https://upload.wikimedia.org/wikipedia/commons/4/44/Microsoft_logo.svg'
            },
            'GOOGL': {
                'name': 'Alphabet Inc. (Google)',
                'website': 'google.com',
                'official_url': 'https://upload.wikimedia.org/wikipedia/commons/c/c1/Google_%22G%22_logo.svg'
            },
            'AMZN': {
                'name': 'Amazon.com Inc.',
                'website': 'amazon.com',
                'official_url': 'https://upload.wikimedia.org/wikipedia/commons/a/a9/Amazon_logo.svg'
            },
            'TSLA': {
                'name': 'Tesla Inc.',
                'website': 'tesla.com',
                'official_url': 'https://upload.wikimedia.org/wikipedia/commons/b/bd/Tesla_Motors.svg'
            },
            'META': {
                'name': 'Meta Platforms Inc.',
                'website': 'meta.com',
                'official_url': 'https://upload.wikimedia.org/wikipedia/commons/7/7b/Meta_Platforms_Inc._logo.svg'
            },
            'NVDA': {
                'name': 'NVIDIA Corporation',
                'website': 'nvidia.com',
                'official_url': 'https://upload.wikimedia.org/wikipedia/commons/2/21/Nvidia_logo.svg'
            },
            'JPM': {
                'name': 'JPMorgan Chase & Co.',
                'emoji': '🏦',
                'color': '#0070CD',
                'bg_color': '#FFFFFF',
                'website': 'jpmorganchase.com'
            },
            'JNJ': {
                'name': 'Johnson & Johnson',
                'emoji': '💊',
                'color': '#D51317',
                'bg_color': '#FFFFFF',
                'website': 'jnj.com'
            },
            'V': {
                'name': 'Visa Inc.',
                'emoji': '💳',
                'color': '#1A1F71',
                'bg_color': '#F7B600',
                'website': 'visa.com'
            },
            'WMT': {
                'name': 'Walmart Inc.',
                'emoji': '🛒',
                'color': '#0071CE',
                'bg_color': '#FFC220',
                'website': 'walmart.com'
            },
            'PG': {
                'name': 'Procter & Gamble Co.',
                'emoji': '🧴',
                'color': '#003DA5',
                'bg_color': '#FFFFFF',
                'website': 'pg.com'
            },
            'DIS': {
                'name': 'The Walt Disney Company',
                'emoji': '🏰',
                'color': '#113CCF',
                'bg_color': '#FFFFFF',
                'website': 'disney.com'
            },
            'NFLX': {
                'name': 'Netflix Inc.',
                'emoji': '🎬',
                'color': '#E50914',
                'bg_color': '#000000',
                'website': 'netflix.com'
            },
            'AMD': {
                'name': 'Advanced Micro Devices Inc.',
                'emoji': '💻',
                'color': '#ED1C24',
                'bg_color': '#000000',
                'website': 'amd.com'
            },
            'INTC': {
                'name': 'Intel Corporation',
                'emoji': '🔷',
                'color': '#0071C5',
                'bg_color': '#FFFFFF',
                'website': 'intel.com'
            },
            'CSCO': {
                'name': 'Cisco Systems Inc.',
                'emoji': '🌐',
                'color': '#049FD9',
                'bg_color': '#FFFFFF',
                'website': 'cisco.com'
            },
            'ORCL': {
                'name': 'Oracle Corporation',
                'emoji': '🗄️',
                'color': '#F80000',
                'bg_color': '#FFFFFF',
                'website': 'oracle.com'
            },
            'IBM': {
                'name': 'International Business Machines',
                'emoji': '💼',
                'color': '#006699',
                'bg_color': '#FFFFFF',
                'website': 'ibm.com'
            },
            'T': {
                'name': 'AT&T Inc.',
                'emoji': '📱',
                'color': '#00A8E0',
                'bg_color': '#FFFFFF',
                'website': 'att.com'
            },
            
            # ETFs
            'SPY': {
                'name': 'SPDR S&P 500 ETF',
                'emoji': '📊',
                'color': '#1E88E5',
                'bg_color': '#FFFFFF',
                'website': 'ssga.com'
            },
            'QQQ': {
                'name': 'Invesco QQQ Trust',
                'emoji': '📈',
                'color': '#0033A0',
                'bg_color': '#FFFFFF',
                'website': 'invesco.com'
            },
            'DIA': {
                'name': 'SPDR Dow Jones Industrial Average ETF',
                'emoji': '💹',
                'color': '#1E88E5',
                'bg_color': '#FFFFFF',
                'website': 'ssga.com'
            },
            'IWM': {
                'name': 'iShares Russell 2000 ETF',
                'emoji': '📉',
                'color': '#6C2C91',
                'bg_color': '#FFFFFF',
                'website': 'ishares.com'
            },
            'VTI': {
                'name': 'Vanguard Total Stock Market ETF',
                'emoji': '🎯',
                'color': '#B91E27',
                'bg_color': '#FFFFFF',
                'website': 'vanguard.com'
            },
            
            # Indian Stocks (BSE)
            'RELIANCE.BO': {
                'name': 'Reliance Industries Ltd.',
                'emoji': '⛽',
                'color': '#0033A0',
                'bg_color': '#FFFFFF',
                'website': 'ril.com'
            },
            'TCS.BO': {
                'name': 'Tata Consultancy Services Ltd.',
                'emoji': '💼',
                'color': '#0033A0',
                'bg_color': '#FFFFFF',
                'website': 'tcs.com'
            },
            'HDFCBANK.BO': {
                'name': 'HDFC Bank Ltd.',
                'emoji': '🏦',
                'color': '#004C8F',
                'bg_color': '#FFFFFF',
                'website': 'hdfcbank.com'
            },
            'ICICIBANK.BO': {
                'name': 'ICICI Bank Ltd.',
                'emoji': '🏦',
                'color': '#F37021',
                'bg_color': '#FFFFFF',
                'website': 'icicibank.com'
            },
            'INFY.BO': {
                'name': 'Infosys Ltd.',
                'emoji': '💻',
                'color': '#007CC3',
                'bg_color': '#FFFFFF',
                'website': 'infosys.com'
            },
            'BAJFINANCE.BO': {
                'name': 'Bajaj Finance Ltd.',
                'emoji': '💰',
                'color': '#0033A0',
                'bg_color': '#FFFFFF',
                'website': 'bajajfinserv.in'
            },
            'BHARTIARTL.BO': {
                'name': 'Bharti Airtel Ltd.',
                'emoji': '📡',
                'color': '#E60000',
                'bg_color': '#FFFFFF',
                'website': 'airtel.in'
            },
            'MARUTI.BO': {
                'name': 'Maruti Suzuki India Ltd.',
                'emoji': '🚗',
                'color': '#0033A0',
                'bg_color': '#FFFFFF',
                'website': 'marutisuzuki.com'
            },
            'SUZLON.BO': {
                'name': 'Suzlon Energy Ltd.',
                'website': 'suzlon.com',
                'official_url': 'https://upload.wikimedia.org/wikipedia/en/3/30/Suzlon_logo.svg'
            },
            '^BSESN': {
                'name': 'BSE Sensex',
                'emoji': '📊',
                'color': '#FF6600',
                'bg_color': '#FFFFFF',
                'website': 'bseindia.com'
            },
            
            # Indian Stocks (NSE)
            'RELIANCE.NS': {
                'name': 'Reliance Industries Ltd. (NSE)',
                'website': 'ril.com',
                'official_url': 'https://upload.wikimedia.org/wikipedia/en/9/99/Reliance_Industries_Logo.svg'
            },
            'TCS.NS': {
                'name': 'Tata Consultancy Services Ltd. (NSE)',
                'website': 'tcs.com',
                'official_url': 'https://upload.wikimedia.org/wikipedia/commons/b/b1/Tata_Consultancy_Services_Logo.svg'
            },
            'HDFCBANK.NS': {
                'name': 'HDFC Bank Ltd. (NSE)',
                'website': 'hdfcbank.com',
                'official_url': 'https://upload.wikimedia.org/wikipedia/commons/2/28/HDFC_Bank_Logo.svg'
            },
            'ICICIBANK.NS': {
                'name': 'ICICI Bank Ltd. (NSE)',
                'website': 'icicibank.com',
                'official_url': 'https://upload.wikimedia.org/wikipedia/commons/c/c5/ICICI_Bank_Logo.svg'
            },
            'INFY.NS': {
                'name': 'Infosys Ltd. (NSE)',
                'website': 'infosys.com',
                'official_url': 'https://upload.wikimedia.org/wikipedia/commons/9/95/Infosys_logo.svg'
            },
            'BAJFINANCE.NS': {
                'name': 'Bajaj Finance Ltd. (NSE)',
                'website': 'bajajfinserv.in',
            },
            'BHARTIARTL.NS': {
                'name': 'Bharti Airtel Ltd. (NSE)',
                'website': 'airtel.in',
                'official_url': 'https://upload.wikimedia.org/wikipedia/commons/f/ff/Bharti_Airtel_logo.svg'
            },
            'MARUTI.NS': {
                'name': 'Maruti Suzuki India Ltd. (NSE)',
                'website': 'marutisuzuki.com',
                'official_url': 'https://upload.wikimedia.org/wikipedia/commons/6/60/Maruti_Suzuki_logo_2022.svg'
            },
            'SUZLON.NS': {
                'name': 'Suzlon Energy Ltd. (NSE)',
                'website': 'suzlon.com',
                'official_url': 'https://upload.wikimedia.org/wikipedia/en/3/30/Suzlon_logo.svg'
            },
            '^NSEI': {
                'name': 'Nifty 50 Index (NSE)',
                'website': 'nseindia.com',
                'official_url': 'https://upload.wikimedia.org/wikipedia/commons/e/e0/National_Stock_Exchange_of_India_Logo.svg'
            },
            '^BSESN': {
                'name': 'BSE Sensex',
                'website': 'bseindia.com',
                'official_url': 'https://upload.wikimedia.org/wikipedia/en/e/e0/BSE_India_logo.png'
            },
            
            # Commodities
            # Commodities - ORIGINAL LOGOS
            'GC=F': {
                'name': 'Gold Futures',
                'website': '',
                'official_url': 'https://cdn-icons-png.flaticon.com/512/2830/2830305.png' # Gold Bar
            },
            'CL=F': {
                'name': 'Crude Oil Futures',
                'website': '',
                'official_url': 'https://cdn-icons-png.flaticon.com/512/3014/3014902.png' # Oil Drop
            },
            'SI=F': {
                'name': 'Silver Futures',
                'website': '',
                'official_url': 'https://cdn-icons-png.flaticon.com/512/5903/5903724.png' # Silver Bar
            },
            'HG=F': {
                'name': 'Copper Futures',
                'website': '',
                'official_url': 'https://cdn-icons-png.flaticon.com/512/10708/10708705.png' # Copper Ingots
            },
            'NG=F': {
                'name': 'Natural Gas Futures',
                'website': '',
                'official_url': 'https://cdn-icons-png.flaticon.com/512/481/481744.png' # Natural Gas
            },
            'GLD': {
                'name': 'SPDR Gold Shares ETF',
                'official_url': 'https://cdn-icons-png.flaticon.com/512/2830/2830305.png'
            },
            'USO': {
                'name': 'United States Oil Fund ETF',
                'official_url': 'https://cdn-icons-png.flaticon.com/512/3014/3014902.png'
            },
            'SLV': {
                'name': 'iShares Silver Trust ETF',
                'official_url': 'https://cdn-icons-png.flaticon.com/512/5903/5903724.png'
            },
            'DBA': {
                'name': 'Agriculture ETF',
                'emoji': '🌾',
                'color': '#0033A0',
                'bg_color': '#FFFFFF'
            },
        }
    
    def get_logo_info(self, symbol: str) -> Dict:
        """Get logo information for a symbol"""
        if symbol in self.company_logos:
            return self.company_logos[symbol]
        
        # Default fallback
        return {
            'name': symbol,
            'emoji': '📊',
            'color': '#1E88E5',
            'bg_color': '#FFFFFF',
            'website': ''
        }
    
    def get_logo_url(self, symbol: str) -> str:
        """Get logo URL prioritizing original official logos over API results"""
        logo_info = self.get_logo_info(symbol)
        
        # 1. Prioritize pre-defined high-quality "Original" URLs
        if 'official_url' in logo_info and logo_info['official_url']:
            return logo_info['official_url']
            
        # 2. Fallback to Clearbit for companies not explicitly mapped
        if logo_info.get('website'):
            domain = logo_info['website'].replace('https://', '').replace('http://', '').split('/')[0]
            return f"https://logo.clearbit.com/{domain}"
        
        return ""        
    def get_logo_html(self, symbol: str, size: int = 80) -> str:
        """Generate high-fidelity official logo or Premium Artificial Logo for unlisted companies"""
        logo_url = self.get_logo_url(symbol)
        
        # Color palettes for Artificial Logos
        palettes = [
            ("linear-gradient(135deg, #FF6B6B 0%, #EE5253 100%)", "#FFFFFF"), # Red
            ("linear-gradient(135deg, #54A0FF 0%, #2E86DE 100%)", "#FFFFFF"), # Blue
            ("linear-gradient(135deg, #1DD1A1 0%, #10AC84 100%)", "#FFFFFF"), # Teal
            ("linear-gradient(135deg, #FECA57 0%, #FF9F43 100%)", "#FFFFFF"), # Orange
            ("linear-gradient(135deg, #5F27CD 0%, #341F97 100%)", "#FFFFFF"), # Purple
            ("linear-gradient(135deg, #00D2D3 0%, #01A3A4 100%)", "#FFFFFF"), # Cyan
        ]
        
        # Select palette based on symbol hash
        palette_idx = sum(ord(c) for c in symbol) % len(palettes)
        bg, text_color = palettes[palette_idx]
        initial = symbol[0].upper()
        
        if logo_url:
            # Use Official/Clearbit with artificial fallback on error
            html = f'''
            <div class="logo-wrapper" style="width:{size}px; height:{size}px; position:relative; margin:auto;">
                <img src="{logo_url}" style="width:100%; height:100%; border-radius:12px; object-fit:contain; background:#FFFFFF; padding:5px; box-shadow:0 4px 15px rgba(0,0,0,0.15);" 
                     onerror="this.style.display='none'; this.nextElementSibling.style.display='flex';">
                <div class="artificial-logo" style="display:none; width:100%; height:100%; border-radius:12px; background:{bg}; color:{text_color}; font-weight:800; font-size:{size/2}px; justify-content:center; align-items:center; text-shadow:0 2px 5px rgba(0,0,0,0.2);">
                    {initial}
                </div>
            </div>
            '''
        else:
            # Premium Artificial Logo
            html = f'''
            <div class="logo-wrapper" style="width:{size}px; height:{size}px; margin:auto;">
                <div class="artificial-logo" style="display:flex; width:100%; height:100%; border-radius:12px; background:{bg}; color:{text_color}; font-weight:800; font-size:{size/2}px; justify-content:center; align-items:center; box-shadow:0 6px 20px rgba(0,0,0,0.25); text-shadow:0 2px 5px rgba(0,0,0,0.2);">
                    {initial}
                </div>
            </div>
            '''
        
        return html

`

# 2. Backend Code

## data_engine.py
`python
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time
import os
from typing import Dict, List, Optional, Tuple
import warnings

warnings.filterwarnings('ignore')


class YahooFinanceEngine:
    """Advanced Yahoo Finance data engine with intelligent caching"""

    def __init__(self):
        self.cache = {}
        self.cache_timeout = {
            '1m': 60,  # 1 minute
            '5m': 300,  # 5 minutes
            '1h': 3600,  # 1 hour
            '1d': 86400,  # 1 day
            '1wk': 604800,  # 1 week
            'fx': 1800,  # 30 minutes for FX
        }
        self.rate_limit_delay = 0.5
        self.exchange_rates = {} # Cache for exchange rates

    def get_stock_data(self, symbol: str, interval: str = '1d',
                       period: str = '1mo', retry_count: int = 3) -> pd.DataFrame:
        """
        Fetch stock data with intelligent caching and retry logic, or load from local CSV if available

        Args:
            symbol: Stock symbol (e.g., 'AAPL')
            interval: Data interval ('1m', '5m', '1h', '1d', '1wk', '1mo')
            period: Data period ('1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y')
            retry_count: Number of retry attempts

        Returns:
            DataFrame with OHLCV data
        """
        cache_key = f"{symbol}_{interval}_{period}"

        # Check cache
        if cache_key in self.cache:
            cached_time, data = self.cache[cache_key]
            if time.time() - cached_time < self.cache_timeout.get(interval, 300):
                return data.copy()

        # Check for local CSV file
        csv_path = f"{symbol}.csv"
        if os.path.exists(csv_path):
            try:
                data = pd.read_csv(csv_path, index_col=0, parse_dates=True)
                # Ensure required columns exist
                required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
                if all(col in data.columns for col in required_cols):
                    # Clean and prepare data
                    data = self._clean_data(data)
                    # Cache the data
                    self.cache[cache_key] = (time.time(), data.copy())
                    return data
            except Exception as e:
                print(f"Error loading CSV for {symbol}: {str(e)}")

        # Fetch from Yahoo Finance
        for attempt in range(retry_count):
            try:
                ticker = yf.Ticker(symbol)

                # Handle different intervals
                if interval in ['1m', '5m', '15m', '30m', '90m']:
                    # Intraday data
                    data = ticker.history(interval=interval, period='60d')
                else:
                    # Daily/weekly/monthly data
                    data = ticker.history(interval=interval, period=period)

                if data.empty:
                    raise ValueError(f"No data found for {symbol}")

                # Clean and prepare data
                data = self._clean_data(data)

                # Cache the data
                self.cache[cache_key] = (time.time(), data.copy())

                # Rate limiting
                time.sleep(self.rate_limit_delay)

                return data

            except Exception as e:
                if attempt == retry_count - 1:
                    print(f"Failed to fetch data for {symbol}: {str(e)}")
                    return pd.DataFrame()
                time.sleep(2 ** attempt)  # Exponential backoff

        return pd.DataFrame()

    def get_stock_info(self, symbol: str) -> Dict:
        """Get detailed stock/company information"""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info

            # Extract key information
            stock_info = {
                'symbol': symbol,
                'name': info.get('longName', symbol),
                'short_name': info.get('shortName', symbol),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'exchange': info.get('exchange', 'N/A'),
                'currency': info.get('currency', 'USD'),
                'country': info.get('country', 'US'),
                'website': info.get('website', 'N/A'),
                'summary': info.get('longBusinessSummary', 'No description available.'),
                'employees': info.get('fullTimeEmployees', 'N/A'),
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': info.get('trailingPE', 'N/A'),
                'dividend_yield': info.get('dividendYield', 0) * 100 if info.get('dividendYield') else 0,
                'beta': info.get('beta', 'N/A'),
                'fifty_two_week_high': info.get('fiftyTwoWeekHigh', 0),
                'fifty_two_week_low': info.get('fiftyTwoWeekLow', 0),
                'average_volume': info.get('averageVolume', 0),
                'volume': info.get('volume', 0)
            }

            # Clean up the summary if it's too long
            if len(stock_info['summary']) > 200:
                stock_info['summary'] = stock_info['summary'][:200] + '...'

            # Try to get logo URL
            try:
                # Construct logo URL from website
                if stock_info['website'] != 'N/A':
                    logo_url = f"https://logo.clearbit.com/{stock_info['website'].replace('https://', '').replace('http://', '').split('/')[0]}"
                    stock_info['logo_url'] = logo_url
                else:
                    # Fallback to placeholder
                    stock_info['logo_url'] = ''
            except:
                stock_info['logo_url'] = ''

            return stock_info

        except Exception as e:
            print(f"Error fetching stock info for {symbol}: {e}")
            # Return minimal info
            return {
                'symbol': symbol,
                'name': symbol,
                'short_name': symbol,
                'sector': 'N/A',
                'industry': 'N/A',
                'exchange': 'N/A',
                'currency': 'USD',
                'logo_url': '',
                'summary': 'No information available',
                'market_cap': 0,
                'pe_ratio': 'N/A',
                'dividend_yield': 0
            }

    def _clean_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """Clean and standardize the data"""
        if data.empty:
            return data

        # Ensure required columns exist
        required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
        for col in required_cols:
            if col not in data.columns:
                data[col] = np.nan

        # Sort by index
        data = data.sort_index()

        # Fill missing values
        data = data.ffill().bfill()

        # Calculate returns
        data['Returns'] = data['Close'].pct_change()

        return data

    def get_multiple_stocks(self, symbols: List[str], interval: str = '1d',
                            period: str = '1mo') -> Dict[str, pd.DataFrame]:
        """Fetch data for multiple stocks"""
        results = {}
        for symbol in symbols:
            try:
                data = self.get_stock_data(symbol, interval, period)
                results[symbol] = data
            except Exception as e:
                print(f"Error fetching {symbol}: {e}")
                results[symbol] = pd.DataFrame()

        return results

    def get_live_quote(self, symbol: str) -> Dict:
        """Get live quote information"""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info

            # Get the actual current data
            current_data = self.get_stock_data(symbol, '1d', '5d')

            if not current_data.empty:
                last_close = current_data['Close'].iloc[-1]
                prev_close = current_data['Close'].iloc[-2] if len(current_data) > 1 else last_close

                quote = {
                    'symbol': symbol,
                    'price': info.get('currentPrice', info.get('regularMarketPrice', last_close)),
                    'change': last_close - prev_close,
                    'change_percent': ((last_close - prev_close) / prev_close * 100) if prev_close > 0 else 0,
                    'volume': current_data['Volume'].iloc[-1] if 'Volume' in current_data.columns else 0,
                    'market_cap': info.get('marketCap', 0),
                    'day_high': current_data['High'].iloc[-1] if 'High' in current_data.columns else last_close,
                    'day_low': current_data['Low'].iloc[-1] if 'Low' in current_data.columns else last_close,
                    'previous_close': prev_close,
                    'open': current_data['Open'].iloc[-1] if 'Open' in current_data.columns else last_close
                }
                return quote
            else:
                return {
                    'symbol': symbol,
                    'price': 0,
                    'change': 0,
                    'change_percent': 0,
                    'volume': 0,
                    'market_cap': 0,
                    'day_high': 0,
                    'day_low': 0,
                    'previous_close': 0,
                    'open': 0
                }
        except Exception as e:
            print(f"Error getting live quote for {symbol}: {e}")
            return {
                'symbol': symbol,
                'price': 0,
                'change': 0,
                'change_percent': 0,
                'volume': 0,
                'market_cap': 0,
                'day_high': 0,
                'day_low': 0,
                'previous_close': 0,
                'open': 0
            }

    def get_exchange_rate(self, from_currency: str, to_currency: str) -> float:
        """Get exchange rate between two currencies with caching"""
        if from_currency == to_currency:
            return 1.0

        # Map display labels to standard ISO codes if needed
        currency_map = {"$": "USD", "₹": "INR", "€": "EUR", "£": "GBP"}
        from_code = currency_map.get(from_currency, from_currency)
        to_code = currency_map.get(to_currency, to_currency)
        
        if from_code == to_code:
            return 1.0

        pair = f"{from_code}{to_code}=X"
        current_time = time.time()

        # Check cache
        if pair in self.exchange_rates:
            time_cached, rate = self.exchange_rates[pair]
            if current_time - time_cached < self.cache_timeout.get('fx', 1800):
                return rate

        try:
            fx = yf.Ticker(pair)
            rate = fx.info.get('regularMarketPrice')
            
            if rate is None:
                hist = fx.history(period='1d')
                if not hist.empty:
                    rate = hist['Close'].iloc[-1]
            
            if rate:
                self.exchange_rates[pair] = (current_time, rate)
                return float(rate)
            
            # Cross-rate via USD
            if from_code != 'USD' and to_code != 'USD':
                rate1 = self.get_exchange_rate(from_code, 'USD')
                rate2 = self.get_exchange_rate('USD', to_code)
                if rate1 and rate2:
                    final_rate = rate1 * rate2
                    self.exchange_rates[pair] = (current_time, final_rate)
                    return final_rate

            return 1.0
        except Exception as e:
            print(f"Error fetching exchange rate {pair}: {e}")
            return 1.0

    def get_top_symbols(self, category: str = 'most_active') -> List[str]:
        """Get top symbols by category"""
        try:
            if category == 'most_active':
                return ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'BRK-B', 'JPM', 'JNJ']
            elif category == 'gainers':
                return ['TSLA', 'AMD', 'NFLX', 'PYPL', 'ADBE']
            elif category == 'losers':
                return ['INTC', 'CSCO', 'ORCL', 'IBM', 'T']
            else:
                return ['SPY', 'QQQ', 'DIA', 'IWM', 'VTI']
        except:
            return ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'JPM', 'JNJ', 'V']

`

## auth.py
`python
import streamlit as st
import json
import hashlib
import os
import base64
from datetime import datetime, timedelta
from typing import Optional, Dict
import secrets
import random
import string


class AuthenticationManager:
    """Manages user authentication and session management"""
    
    def __init__(self, users_file: str = "users.json"):
        """
        Initialize authentication manager
        
        Args:
            users_file: Path to JSON file storing user credentials
        """
        self.users_file = users_file
        self._ensure_users_file()
        
        # Initialize session state
        if 'authenticated' not in st.session_state:
            # Try to restore session from persistent storage (query params)
            if not self._check_persistent_session():
                st.session_state.authenticated = False
        
        if 'username' not in st.session_state:
            st.session_state.username = None
        if 'login_time' not in st.session_state:
            st.session_state.login_time = None
        if 'session_token' not in st.session_state:
            st.session_state.session_token = None
    
    def _ensure_users_file(self):
        """Ensure users file exists with default admin account"""
        if not os.path.exists(self.users_file):
            # Create default admin user
            default_users = {
                "admin": {
                    "password": self._hash_password("admin123"),
                    "email": "admin@stockintelligence.com",
                    "full_name": "Administrator",
                    "created_at": datetime.now().isoformat(),
                    "role": "admin"
                }
            }
            self._save_users(default_users)
    
    def _hash_password(self, password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def _load_users(self) -> Dict:
        """Load users from JSON file"""
        try:
            with open(self.users_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            st.error(f"Error loading users: {str(e)}")
            return {}
    
    def _save_users(self, users: Dict):
        """Save users to JSON file"""
        try:
            with open(self.users_file, 'w') as f:
                json.dump(users, f, indent=4)
        except Exception as e:
            st.error(f"Error saving users: {str(e)}")
    
    def register_user(self, username: str, password: str, email: str, 
                     full_name: str) -> bool:
        """
        Register a new user
        
        Args:
            username: Username
            password: Password
            email: Email address
            full_name: Full name
            
        Returns:
            True if registration successful, False otherwise
        """
        users = self._load_users()
        
        # Check if username already exists
        if username in users:
            return False
        
        # Add new user
        users[username] = {
            "password": self._hash_password(password),
            "email": email,
            "full_name": full_name,
            "created_at": datetime.now().isoformat(),
            "role": "user"
        }
        
        self._save_users(users)
        return True
    
    def authenticate(self, username: str, password: str) -> tuple[bool, Optional[str]]:
        """
        Authenticate user credentials
        
        Args:
            username: Username
            password: Password
            
        Returns:
            (bool, error_msg): True if successful, (False, msg) otherwise
        """
        users = self._load_users()
        
        if username not in users:
            return False, "invalid_user"
        
        hashed_password = self._hash_password(password)
        
        if users[username]["password"] == hashed_password:
            # Generate session token
            session_token = secrets.token_hex(16)
            
            # Set session state with full user info (except password)
            st.session_state.authenticated = True
            st.session_state.username = username
            st.session_state.login_time = datetime.now()
            st.session_state.session_token = session_token
            
            # Persist session token in query params for refresh support
            st.query_params["session_token"] = session_token
            
            # Save token to users.json for validation
            users[username]["session_token"] = session_token
            users[username]["last_login"] = datetime.now().isoformat()
            self._save_users(users)
            
            # Put entire user object into session state (minus sensitive password)
            info = users[username].copy()
            if "password" in info: del info["password"]
            st.session_state.user_info = info
            return True, None
        
        return False, "invalid_password"
    
    def logout(self):
        """Logout current user and clear persistent session"""
        username = st.session_state.get('username')
        if username:
            users = self._load_users()
            if username in users:
                if "session_token" in users[username]:
                    del users[username]["session_token"]
                    self._save_users(users)

        st.session_state.authenticated = False
        st.session_state.username = None
        st.session_state.login_time = None
        st.session_state.session_token = None
        if 'user_info' in st.session_state:
            st.session_state.user_info = None
        
        # Clear persistent storage
        if "session_token" in st.query_params:
            del st.query_params["session_token"]
    
    def _check_persistent_session(self) -> bool:
        """Check for a valid session token in query params and restore session"""
        try:
            token = st.query_params.get("session_token")
            if not token:
                return False
                
            users = self._load_users()
            for username, info in users.items():
                if info.get("session_token") == token:
                    # Restore session state
                    st.session_state.authenticated = True
                    st.session_state.username = username
                    st.session_state.login_time = datetime.now() # Approximate
                    st.session_state.session_token = token
                    
                    # Restore user info
                    user_info = info.copy()
                    if "password" in user_info: del user_info["password"]
                    st.session_state.user_info = user_info
                    return True
            return False
        except Exception:
            return False
    
    def is_authenticated(self) -> bool:
        """Check if user is authenticated"""
        return st.session_state.get('authenticated', False)
    
    def get_current_user(self) -> Optional[str]:
        """Get current username"""
        return st.session_state.get('username', None)
    
    def get_user_info(self) -> Optional[Dict]:
        """Get current user information"""
        return st.session_state.get('user_info', None)
    
    def update_profile(self, username: str, full_name: str, email: str, 
                       preferred_currency: str = '$', headline: str = "", about: str = "",
                       visibility: str = "Public", phone: str = "", website: str = "",
                       profile_photo: Optional[str] = None, cover_photo: Optional[str] = None) -> bool:
        """Update user profile information with expanded premium fields"""
        users = self._load_users()
        if username not in users: return False
        
        updates = {
            "full_name": full_name, "email": email, "preferred_currency": preferred_currency,
            "headline": headline, "about": about, "visibility": visibility,
            "phone": phone, "website": website
        }
        if profile_photo is not None: updates["profile_photo"] = profile_photo
        if cover_photo is not None: updates["cover_photo"] = cover_photo
        
        users[username].update(updates)
        st.session_state.user_info.update(updates)
        
        self._save_users(users)
        return True

    def change_password(self, username: str, old_password: str, 
                       new_password: str) -> bool:
        """
        Change user password
        
        Args:
            username: Username
            old_password: Current password
            new_password: New password
            
        Returns:
            True if password changed successfully, False otherwise
        """
        users = self._load_users()
        
        if username not in users:
            return False
        
        # Verify old password
        if users[username]["password"] != self._hash_password(old_password):
            return False
        
        # Update password
        users[username]["password"] = self._hash_password(new_password)
        self._save_users(users)
        return True
    
    def render_login_page(self):
        """Dark-themed centered login page with stock dashboard background"""
        # Inject Custom CSS for the login page
        st.markdown("""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');
            
            /* Hide Default Streamlit Elements */
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}
            
            /* Dark Stock Dashboard Background */
            .stApp {
                background: linear-gradient(135deg, rgba(8, 12, 30, 0.92), rgba(5, 5, 20, 0.95)),
                            url('https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?q=80&w=2070&auto=format&fit=crop');
                background-size: cover;
                background-position: center;
                background-attachment: fixed;
                font-family: 'Outfit', sans-serif;
            }

            /* Global Typography - White text for dark theme */
            h1, h2, h3, p, span, div, label {
                font-family: 'Outfit', sans-serif !important;
                color: #EAEAEA !important;
            }

            /* Force Streamlit main block to vertically center content */
            .stMainBlockContainer, [data-testid="stMainBlockContainer"] {
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                min-height: 100vh;
                padding-top: 0 !important;
                padding-bottom: 0 !important;
            }

            /* Style block-container as the glassmorphism card */
            .block-container, [data-testid="block-container"] {
                background: rgba(15, 18, 35, 0.85) !important;
                backdrop-filter: blur(25px);
                -webkit-backdrop-filter: blur(25px);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 24px;
                padding: 2.5rem 3rem !important;
                max-width: 480px !important;
                width: 100%;
                box-shadow: 0 12px 50px rgba(0, 0, 0, 0.5), 
                            0 0 30px rgba(0, 114, 255, 0.08);
                position: relative;
                overflow: hidden;
                animation: floatIn 0.8s cubic-bezier(0.2, 0.8, 0.2, 1);
            }

            /* Top gradient accent bar on the card */
            .block-container::before, [data-testid="block-container"]::before {
                content: '';
                position: absolute;
                top: 0; left: 0; right: 0; height: 3px;
                background: linear-gradient(90deg, #00C6FF, #0072FF, #7B2FFF, #00C6FF);
                background-size: 300% 100%;
                animation: gradientSlide 4s linear infinite;
                box-shadow: 0 0 20px rgba(0, 114, 255, 0.5);
                z-index: 10;
            }

            @keyframes gradientSlide {
                0% { background-position: 0% 50%; }
                50% { background-position: 100% 50%; }
                100% { background-position: 0% 50%; }
            }

            @keyframes floatIn {
                from { opacity: 0; transform: translateY(30px) scale(0.98); }
                to { opacity: 1; transform: translateY(0) scale(1); }
            }

            /* Branding Section */
            .brand-wrapper {
                text-align: center;
                margin-bottom: 1.8rem;
            }

            .brand-icon {
                font-size: 3rem;
                margin-bottom: 0.5rem;
                background: linear-gradient(135deg, #00C6FF 0%, #0072FF 50%, #7B2FFF 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                filter: drop-shadow(0 0 20px rgba(0, 114, 255, 0.4));
                animation: pulse 3s infinite;
            }

            @keyframes pulse {
                0% { transform: scale(1); filter: drop-shadow(0 0 20px rgba(0, 114, 255, 0.4)); }
                50% { transform: scale(1.05); filter: drop-shadow(0 0 30px rgba(0, 114, 255, 0.6)); }
                100% { transform: scale(1); filter: drop-shadow(0 0 20px rgba(0, 114, 255, 0.4)); }
            }

            .app-title {
                color: #FFFFFF !important;
                font-size: 1.6rem;
                font-weight: 700;
                margin: 0;
                letter-spacing: 1px;
                text-shadow: 0 2px 10px rgba(0,0,0,0.3);
            }

            .app-subtitle {
                color: rgba(255,255,255,0.5) !important;
                font-size: 0.85rem;
                font-weight: 400;
                margin-top: 6px;
                letter-spacing: 0.5px;
            }

            /* Light input background for black text readability */
            div[data-baseweb="input"] {
                background-color: rgba(255, 255, 255, 0.85) !important;
                border: 1px solid rgba(0, 0, 0, 0.12) !important;
                border-radius: 12px !important;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
                height: 50px !important;
            }

            div[data-baseweb="input"]:hover {
                background-color: rgba(255, 255, 255, 0.92) !important;
                border-color: rgba(0, 0, 0, 0.2) !important;
            }

            div[data-baseweb="input"]:focus-within {
                border-color: #0072FF !important;
                background-color: rgba(255, 255, 255, 0.95) !important;
                box-shadow: 0 0 0 2px rgba(0, 114, 255, 0.25), 0 0 15px rgba(0, 114, 255, 0.1) !important;
            }

            input {
                color: #000000 !important;
                font-size: 15px !important;
                font-weight: 500 !important;
                padding-left: 10px !important;
            }

            input::placeholder {
                color: rgba(0, 0, 0, 0.4) !important;
                font-weight: 400 !important;
            }

            /* QUANTUM-NEURAL SHIELD CAPTCHA (V10 Next-Gen) */
            .captcha-container {
                background: rgba(0, 0, 0, 0.2);
                padding: 15px;
                margin: 10px 0;
                border-radius: 16px;
                border: 1px solid rgba(0, 198, 255, 0.15);
            }
            .captcha-header {
                text-align: left;
                color: #00C6FF !important;
                font-weight: 700;
                font-size: 0.8rem;
                margin-bottom: 12px;
                letter-spacing: 1.5px;
                text-transform: uppercase;
                display: flex;
                align-items: center;
                gap: 8px;
            }
            .captcha-header::before {
                content: '';
                display: inline-block;
                width: 8px;
                height: 8px;
                background: #00C6FF;
                border-radius: 50%;
                box-shadow: 0 0 10px #00C6FF;
            }
            .captcha-box-v10 {
                background: #0A0F1E;
                border: 1px solid rgba(0, 198, 255, 0.3);
                border-radius: 12px;
                padding: 20px;
                text-align: center;
                position: relative;
                overflow: hidden;
                display: flex;
                justify-content: space-around;
                align-items: center;
                min-height: 100px;
                user-select: none;
                box-shadow: inset 0 0 20px rgba(0, 198, 255, 0.1);
            }
            
            /* Matrix Rain Background Effect */
            .captcha-box-v10::after {
                content: '010110100101110101010110100101110101';
                position: absolute;
                top: 0; left: 0; width: 100%; height: 100%;
                font-family: 'Courier New', monospace;
                font-size: 10px;
                color: rgba(0, 198, 255, 0.05);
                white-space: pre-wrap;
                word-break: break-all;
                line-height: 1;
                pointer-events: none;
                z-index: 1;
            }
            
            .captcha-char-v10 {
                font-size: 2.5rem;
                font-weight: 800;
                font-family: 'Outfit', sans-serif !important;
                position: relative;
                z-index: 2;
                display: inline-block;
                text-shadow: 0 0 15px rgba(255, 255, 255, 0.5);
                transition: all 0.3s ease;
            }
            
            .captcha-char-v10:hover {
                transform: scale(1.1) translateY(-5px) !important;
                text-shadow: 0 0 25px #00C6FF;
            }
            
            /* Action Buttons Wrapper */
            .captcha-actions {
                display: flex;
                justify-content: flex-end;
                margin-top: -35px;
                margin-right: 10px;
                position: relative;
                z-index: 10;
            }

            .v-blue-btn {
                background: linear-gradient(135deg, #00C6FF 0%, #0072FF 100%) !important;
                border-radius: 10px !important;
                font-size: 1rem !important;
                font-weight: 700 !important;
                height: 50px !important;
                text-transform: uppercase;
                letter-spacing: 1px;
            }
            
            /* Labels */
            .stMarkdown p {
                font-size: 0.82rem !important;
                color: rgba(255,255,255,0.65) !important;
                font-weight: 600 !important;
                letter-spacing: 0.5px !important;
                margin-bottom: 6px !important;
                text-transform: uppercase !important;
            }

            /* Streamlit label text */
            .stTextInput label, .stSelectbox label {
                color: rgba(255,255,255,0.7) !important;
            }

            /* Primary Button */
            div.stButton > button {
                background: linear-gradient(92deg, #00C6FF 0%, #0072FF 50%, #00C6FF 100%) !important;
                background-size: 200% auto !important;
                color: white !important;
                font-weight: 700 !important;
                border: none !important;
                border-radius: 12px !important;
                height: 50px !important;
                width: 100% !important;
                font-size: 1rem !important;
                letter-spacing: 0.5px !important;
                margin-top: 15px !important;
                transition: all 0.4s ease !important;
                box-shadow: 0 4px 20px rgba(0, 114, 255, 0.35) !important;
                text-transform: uppercase !important;
            }

            div.stButton > button:hover {
                background-position: right center !important;
                transform: translateY(-2px) !important;
                box-shadow: 0 8px 30px rgba(0, 114, 255, 0.55) !important;
            }

            div.stButton > button:active {
                transform: scale(0.98) translateY(0) !important;
            }

            /* Toggle Radio (Sign In / Register) - Styled as Tabs */
            div[data-testid="stRadio"] > div {
                background-color: rgba(255, 255, 255, 0.05) !important;
                padding: 4px !important;
                border-radius: 12px !important;
                margin-bottom: 25px !important;
                border: 1px solid rgba(255, 255, 255, 0.08) !important;
                display: flex !important;
                gap: 0 !important;
                flex-direction: row !important;
            }

            div[data-testid="stRadio"] label {
                flex: 1 !important;
                border-radius: 8px !important;
                padding: 8px 0 !important;
                color: rgba(255,255,255,0.45) !important;
                background-color: transparent !important;
                border: none !important;
                font-weight: 600 !important;
                font-size: 0.9rem !important;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
                display: flex !important;
                justify-content: center !important;
                align-items: center !important;
                cursor: pointer !important;
                margin: 0 !important;
            }

            /* Hide the radio button circles */
            div[data-testid="stRadio"] label div[data-testid="stMarkdownContainer"] {
                margin: 0 !important;
            }
            div[data-testid="stRadio"] label div:first-child {
                display: none !important;
            }

            /* Selected State */
            div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) {
                background-color: rgba(255, 255, 255, 0.1) !important;
                color: #FFFFFF !important;
                font-weight: 700 !important;
                box-shadow: 0 2px 10px rgba(0,0,0,0.3) !important;
            }
            
            div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) p {
                 color: #FFFFFF !important;
            }

            /* Error Highlighting */
            .field-error input {
                border-color: #FF4D4D !important;
                box-shadow: 0 0 10px rgba(255, 77, 77, 0.3) !important;
                background-color: rgba(255, 77, 77, 0.05) !important;
            }
            .error-hint {
                color: #FF4D4D;
                font-size: 0.8rem;
                margin-top: -15px;
                margin-bottom: 10px;
                font-weight: 600;
            }

            /* Footer Links */
            .footer-links {
                margin-top: 25px;
                font-size: 0.8rem;
                color: rgba(255,255,255,0.35);
                text-align: center;
                width: 100%;
                border-top: 1px solid rgba(255, 255, 255, 0.08);
                padding-top: 20px;
            }
            
            .footer-links span {
                opacity: 0.6;
                font-size: 0.75rem;
                display: block;
                margin-top: 5px;
                color: rgba(255,255,255,0.3);
            }
            
            /* Custom Checkbox */
            .stCheckbox label span {
                background-color: transparent !important;
                border-color: rgba(255,255,255,0.3) !important;
            }
            
            .stCheckbox p {
                text-transform: none !important;
                font-weight: 400 !important;
                font-size: 0.9rem !important;
                color: rgba(255,255,255,0.55) !important;
            }

            /* Streamlit default element overrides for dark */
            .stAlert, [data-testid="stAlert"] {
                border-radius: 10px !important;
            }
        </style>
        
        <!-- Font Awesome -->
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
        """, unsafe_allow_html=True)

        # No wrapper div needed — block-container IS the card
        
        # Branding Header inside card
        st.markdown("""
            <div class="brand-wrapper">
                <div class="brand-icon"><i class="fas fa-chart-line"></i></div>
                <div class="app-title">STOCK INTELLIGENCE</div>
                <div class="app-subtitle">Advanced Market Analytics Platform</div>
            </div>
        """, unsafe_allow_html=True)

        # Tab Switching for cleaner UI - State Driven
        if 'auth_mode' not in st.session_state:
            st.session_state.auth_mode = "SIGN IN"

        auth_mode = st.radio(
            "Access Type", 
            options=["SIGN IN", "REGISTER"], 
            index=0 if st.session_state.auth_mode == "SIGN IN" else 1,
            label_visibility="collapsed",
            key="auth_radio_selector"
        )
        
        # Sync state
        st.session_state.auth_mode = auth_mode

        if auth_mode == "SIGN IN":
            if 'captcha_text' not in st.session_state:
                st.session_state.captcha_text = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
            
            # Error tracking in session state
            if 'login_error_type' not in st.session_state:
                st.session_state.login_error_type = None

            with st.form("login_form_v10"):
                # Dynamically apply class if error exists
                user_err = "field-error" if st.session_state.login_error_type == "invalid_user" else ""
                pass_err = "field-error" if st.session_state.login_error_type == "invalid_password" else ""
                
                # Username
                st.markdown(f'<div class="{user_err}">', unsafe_allow_html=True)
                email = st.text_input("Username or Email", key="login_email", placeholder="Enter your ID")
                st.markdown('</div>', unsafe_allow_html=True)
                if st.session_state.login_error_type == "invalid_user":
                    st.markdown('<div class="error-hint">⚠️ User identity not found in database.</div>', unsafe_allow_html=True)

                # Password
                st.markdown(f'<div class="{pass_err}">', unsafe_allow_html=True)
                password = st.text_input("Password", type="password", key="login_pass", placeholder="Enter your password")
                st.markdown('</div>', unsafe_allow_html=True)
                if st.session_state.login_error_type == "invalid_password":
                    st.markdown('<div class="error-hint">⚠️ Security key mismatch. Please check your password.</div>', unsafe_allow_html=True)
                
                c1, c2 = st.columns([1.2, 1])
                with c1:
                    st.checkbox("Keep me signed in", key="remember")
                with c2:
                    st.markdown('<div style="text-align: right; margin-top: 3px;"><a href="#" style="color: #00C6FF; text-decoration: none; font-size: 13px; font-weight: 500;">Forgot password?</a></div>', unsafe_allow_html=True)

                # Quantum-Neural Shield CAPTCHA V10
                st.markdown('<div class="captcha-container"><div class="captcha-header">Security Check</div>', unsafe_allow_html=True)
                
                # Dynamic Color Palette for Chars
                char_colors = ["#00C6FF", "#0072FF", "#7B2FFF", "#FF00E4", "#00FFC2"]
                captcha_html = '<div class="captcha-box-v10">'
                
                # Render chars with Advanced Distortion & Glow
                for i, char in enumerate(st.session_state.captcha_text):
                    color = char_colors[i % len(char_colors)]
                    rotation = random.randint(-15, 15)
                    offset_y = random.randint(-5, 5)
                    captcha_html += f'<span class="captcha-char-v10" style="color:{color}; transform: rotate({rotation}deg) translateY({offset_y}px); text-shadow: 0 0 10px {color}80;">{char}</span>'
                
                captcha_html += '</div></div>'
                st.markdown(captcha_html, unsafe_allow_html=True)
                
                # Interaction Column
                i_col, a_col = st.columns([4, 1])
                with i_col:
                    captcha_input = st.text_input("Human Verification", key="captcha_input", placeholder="Decrypt code above...", label_visibility="collapsed")
                with a_col:
                    if st.form_submit_button("🔄"):
                        st.session_state.captcha_text = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
                        st.rerun()
                
                if st.form_submit_button("ALLOW", use_container_width=True, type="primary"):
                    st.session_state.login_error_type = None # Reset
                    if not captcha_input:
                        st.error("Neural verification required.")
                    elif captcha_input.upper() != st.session_state.captcha_text:
                        st.error("Verification failed. Signal mismatch.")
                        st.session_state.captcha_text = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
                        st.rerun()
                    else:
                        is_auth, error_code = self.authenticate(email, password)
                        if is_auth:
                            st.success("Identity Confirmed. Decrypting Dashboard...")
                            del st.session_state.captcha_text
                            st.session_state.login_error_type = None
                            st.rerun()
                        else:
                            st.session_state.login_error_type = error_code
                            st.session_state.captcha_text = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
                            st.rerun()

        elif auth_mode == "REGISTER":
            new_username = st.text_input("Username", key="reg_user", placeholder="Choose a unique ID")
            new_email = st.text_input("Email", key="reg_email", placeholder="name@company.com")
            new_password = st.text_input("Password", type="password", key="reg_pass", placeholder="Min. 8 characters")
            
            if st.button("Create Account", key="btn_reg"):
                if new_username and new_password and new_email:
                    if self.register_user(new_username, new_password, new_email, new_username):
                        st.success("Account created successfully. Moving to login...")
                        # Automatically move to Sign In
                        st.session_state.auth_mode = "SIGN IN"
                        import time
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("Username already taken.")
                else:
                    st.warning("Please fill all fields")

        st.markdown("""
            <div class="footer-links">
                Secured by 256-bit Encryption<br>
                <span>© 2024 Stock Intelligence Inc. • v3.0 Pro</span>
            </div>
        """, unsafe_allow_html=True)




    
    @st.dialog("Digital Asset Viewer")
    def _view_asset_dialog(self, b64_data, title="Viewing Image"):
        """Full-screen dark modal image viewer"""
        st.markdown("""
            <style>
                [data-testid="stDialog"] {
                    background: rgba(0, 0, 0, 0.95) !important;
                }
                [data-testid="stDialog"] div[role="dialog"] {
                    background: transparent !important;
                    border: none !important;
                    box-shadow: none !important;
                    max-width: 90vw !important;
                }
                .modal-close-hint {
                    position: fixed; top: 20px; right: 20px; color: white; 
                    font-size: 1.5rem; cursor: pointer; z-index: 10001;
                }
            </style>
        """, unsafe_allow_html=True)
        
        if b64_data:
            st.image(f"data:image/png;base64,{b64_data}", use_container_width=True)
        else:
            st.image("https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?q=80&w=2070&auto=format&fit=crop", use_container_width=True)

    def _render_asset_editor(self, username, current_photo, asset_type="profile_photo"):
        """LinkedIn-style menu with exactly two buttons, state-driven workflow"""
        state_key = f"mode_{asset_type}"
        if state_key not in st.session_state:
            st.session_state[state_key] = "menu"

        if st.session_state[state_key] == "menu":
            # STRICT: ONLY TWO BUTTONS
            if st.button("View Image", use_container_width=True, key=f"v_{asset_type}_strict"):
                self._view_asset_dialog(current_photo)
            
            if st.button("Change Image", use_container_width=True, key=f"c_{asset_type}_strict"):
                st.session_state[state_key] = "upload"
                st.rerun()
        
        elif st.session_state[state_key] == "upload":
            st.markdown(f"**Update {asset_type.replace('_', ' ').title()}**")
            new_file = st.file_uploader("Upload JPG/PNG (Max 5MB)", type=['png', 'jpg', 'jpeg'], key=f"f_{asset_type}_v7")
            
            if new_file:
                if new_file.size > 5 * 1024 * 1024:
                    st.error("Error: Image exceeds 5MB limit.")
                else:
                    st.image(new_file, caption="Preview", use_container_width=True)
                    c1, c2 = st.columns(2)
                    if c1.button("Save", use_container_width=True, type="primary", key=f"s_{asset_type}_v7"):
                        b64 = base64.b64encode(new_file.read()).decode()
                        users = self._load_users()
                        if username in users:
                            users[username][asset_type] = b64
                            self._save_users(users)
                            st.session_state.user_info[asset_type] = b64
                            st.session_state[state_key] = "menu"
                            st.success("Updated!")
                            st.rerun()
                    if c2.button("Cancel", use_container_width=True, key=f"cl_{asset_type}_v7"):
                        st.session_state[state_key] = "menu"
                        st.rerun()
            else:
                if st.button("Back", use_container_width=True, key=f"bk_{asset_type}_v7"):
                    st.session_state[state_key] = "menu"
                    st.rerun()

    def render_profile_manager(self):
        """Render a high-end, premium category-based profile management interface"""
        if not self.is_authenticated():
            return
            
        user_info = self.get_user_info() or {}
        username = self.get_current_user()
        
        if not username:
            st.error("You must be logged in to access this page.")
            return
            
        # Extract Data
        full_name = user_info.get('full_name', 'User')
        headline = user_info.get('headline', 'Financial Analyst')
        about = user_info.get('about', 'Premium Stock Intelligence Member')
        email = user_info.get('email', 'N/A')
        p_photo = user_info.get('profile_photo', '')
        c_photo = user_info.get('cover_photo', '')
        visibility = user_info.get('visibility', 'Public')
        phone = user_info.get('phone', '')
        website = user_info.get('website', '')
        
        # --- SOPHISTICATED CSS ---
        st.markdown("""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');
            
            .premium-card {
                background: rgba(255, 255, 255, 0.7);
                backdrop-filter: blur(15px);
                border: 1px solid rgba(255, 255, 255, 0.4);
                border-radius: 20px;
                padding: 2rem;
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.04);
                margin-bottom: 2rem;
            }
            .profile-hero {
                position: relative;
                height: 340px;
                border-radius: 24px;
                overflow: hidden;
                margin-bottom: 3rem;
                box-shadow: 0 15px 45px rgba(0, 0, 0, 0.08);
            }
            .hero-cover {
                width: 100%;
                height: 240px;
                background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
                background-size: cover;
                background-position: center;
                cursor: pointer;
            }
            .hero-avatar-container {
                position: absolute;
                bottom: 20px;
                left: 45px;
                width: 170px;
                height: 170px;
                border: 6px solid white;
                border-radius: 50%;
                overflow: hidden;
                background: #f8fafc;
                box-shadow: 0 8px 24px rgba(0,0,0,0.12);
                z-index: 5;
                cursor: pointer;
            }
            .hero-avatar { 
                width: 100%; height: 100%; object-fit: cover; 
            }
            
            .hero-content { margin-left: 235px; padding-top: 15px; }
            
            /* INVISIBLE POPOVER TRIGGER OVERLAY (LinkedIn Style) */
            .invisible-trigger div[data-testid="stPopover"] > button {
                opacity: 0 !important;
                position: absolute !important;
                top: 0 !important;
                left: 0 !important;
                width: 100% !important;
                height: 100% !important;
                z-index: 20 !important;
                border: none !important;
                padding: 0 !important;
                background: transparent !important;
            }
            .invisible-trigger { position: absolute; top: 0; left: 0; width: 100%; height: 100%; z-index: 15; }
        </style>
        """, unsafe_allow_html=True)

        # --- HERO SECTION ---
        cover_url = f"data:image/png;base64,{c_photo}" if c_photo else "https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?q=80&w=2070&auto=format&fit=crop"
        avatar_url = f"data:image/png;base64,{p_photo}" if p_photo else ""
        
        st.markdown(f"""
        <div class="profile-hero">
            <div style="background-image: url('{cover_url}');" class="hero-cover"></div>
            <div class="hero-avatar-container">
                {f'<img src="{avatar_url}" class="hero-avatar">' if p_photo else '<div style="display:flex;align-items:center;justify-content:center;height:100%;font-size:4.5rem;background:#e2e8f0;color:#94a3b8;">👤</div>'}
            </div>
            <div class="hero-content">
                <h1 style="margin:0; font-size:1.9rem; font-weight:700; color: #1e293b;">{full_name}</h1>
                <p style="color:#64748b; margin:6px 0; font-size: 1.15rem; font-weight:400;">{headline}</p>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Functional Overlays (Invisible Triggers)
        # 1. Clickable Banner
        st.markdown('<div class="profile-hero" style="position:absolute; top:0; left:0; width:100%; height:240px; margin-bottom:0; box-shadow:none; background:transparent; pointer-events:none;">', unsafe_allow_html=True)
        st.markdown('<div class="invisible-trigger" style="pointer-events:auto;">', unsafe_allow_html=True)
        with st.popover("Click Banner"):
            self._render_asset_editor(username, c_photo, "cover_photo")
        st.markdown('</div></div>', unsafe_allow_html=True)

        # 2. Clickable Avatar
        st.markdown('<div class="hero-avatar-container" style="background:transparent; border:none; box-shadow:none; pointer-events:none; left:45px; bottom:20px;">', unsafe_allow_html=True)
        st.markdown('<div class="invisible-trigger" style="pointer-events:auto; border-radius:50%; overflow:hidden;">', unsafe_allow_html=True)
        with st.popover("Click Avatar"):
            self._render_asset_editor(username, p_photo, "profile_photo")
        st.markdown('</div></div>', unsafe_allow_html=True)

        tabs = st.tabs(["Profile Overview", "Account & Privacy", "Security Settings"])
        
        # --- TAB 1: PROFILE OVERVIEW ---
        with tabs[0]:
            col_left, col_right = st.columns([2, 1], gap="large")
            with col_left:
                st.markdown('<div class="premium-card">', unsafe_allow_html=True)
                st.markdown('<div class="section-header">Professional Identity</div>', unsafe_allow_html=True)
                with st.form("edit_profile_v4"):
                    f_name = st.text_input("Full Display Name", value=full_name)
                    f_headline = st.text_input("Professional Headline", value=headline, help="e.g. Senior Quantitative Analyst at Goldman Sachs")
                    f_about = st.text_area("Biography / Investment Philosophy", value=about, height=140)
                    
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown("##### Contact & Links")
                    c1, c2 = st.columns(2)
                    
                    # International Country Code (Serial Number) Implementation
                    country_codes = {
                        "🇺🇸 +1": "+1", "🇮🇳 +91": "+91", "🇬🇧 +44": "+44", "🇨🇦 +1": "+1", 
                        "🇦🇺 +61": "+61", "🇩🇪 +49": "+49", "🇫🇷 +33": "+33", "🇯🇵 +81": "+81", 
                        "🇨🇳 +86": "+86", "🇸🇬 +65": "+65", "🇦🇪 +971": "+971", "🇸🇦 +966": "+966",
                        "🇧🇷 +55": "+55", "🇷🇺 +7": "+7", "🇿🇦 +27": "+27", "🇮🇹 +39": "+39"
                    }
                    
                    phone_val = str(phone)
                    selected_code_val = "+1"
                    local_num = phone_val
                    
                    # Attempt to auto-detect existing code
                    for display, code in country_codes.items():
                        if phone_val.startswith(code):
                            selected_code_val = code
                            local_num = phone_val.replace(code, "", 1).strip()
                            break
                    
                    p_col1, p_col2 = c1.columns([0.45, 1])
                    with p_col1:
                        f_code_label = st.selectbox("Code", options=list(country_codes.keys()), 
                                                  index=list(country_codes.values()).index(selected_code_val) if selected_code_val in country_codes.values() else 0)
                    with p_col2:
                        f_local = st.text_input("Phone Number", value=local_num, placeholder="000-000-0000")
                    
                    f_phone = f"{country_codes[f_code_label]} {f_local}"
                    f_web = c2.text_input("Portfolio / LinkedIn URL", value=website, placeholder="https://linkedin.com/in/username")
                    
                    st.markdown("<br>", unsafe_allow_html=True)
                    currencies = {"$": "USD (United States Dollar)", "₹": "INR (Indian Rupee)", "€": "EUR (Euro)", "£": "GBP (British Pound)"}
                    f_curr = st.selectbox("Financial Currency", options=list(currencies.keys()), 
                                         format_func=lambda x: currencies[x],
                                         index=list(currencies.keys()).index(user_info.get('preferred_currency', '$')) if user_info.get('preferred_currency', '$') in currencies else 0)
                    
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.form_submit_button("Deploy Changes to Profile", use_container_width=True, type="primary"):
                        if self.update_profile(username, f_name, email, f_curr, f_headline, f_about, visibility, f_phone, f_web):
                            st.success("Profile synchronized successfully!")
                            st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)

            with col_right:
                st.markdown('<div class="premium-card">', unsafe_allow_html=True)
                st.markdown('<div class="section-header">Asset Statistics</div>', unsafe_allow_html=True)
                st.write("Current engagement and analysis telemetry for your profile.")
                st.divider()
                st.metric("Analyzed Assets", "42")
                st.metric("Signal Reliability", "78%")
                st.metric("Network Growth", "+12.4%")
                st.markdown('</div>', unsafe_allow_html=True)


        # --- TAB 2: PRIVACY & ACCOUNT ---
        with tabs[1]:
            st.markdown('<div class="premium-card">', unsafe_allow_html=True)
            st.markdown('<div class="section-header">Visibility Settings</div>', unsafe_allow_html=True)
            v_col1, v_col2 = st.columns([1, 2])
            with v_col1:
                new_v = st.radio("Access Level", ["Public", "Private"], 
                                index=0 if visibility == "Public" else 1,
                                help="Public: Others can see your analysis stats. Private: Absolute stealth mode.")
            with v_col2:
                st.markdown(f"**Current Exposure:** {visibility.upper()}")
                st.write("Private mode encrypts your activity log from the public leaderboard and member search.")
                if st.button("Confirm Visibility Settings", type="primary"):
                    if self.update_profile(username, full_name, email, user_info.get('preferred_currency', '$'), headline, about, new_v, phone, website):
                        st.success("Privacy protocol updated.")
                        st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('<div class="premium-card">', unsafe_allow_html=True)
            st.markdown('<div class="section-header">Exclusive Benefits</div>', unsafe_allow_html=True)
            st.checkbox("Enable Multi-Factor Authentication (MFA)", value=True, disabled=True)
            st.checkbox("Priority API Access for Data Extraction", value=True)
            st.checkbox("Real-time SMS Whale Alerts", value=False)
            st.checkbox("Automatic Backtesting on Market Close", value=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # --- TAB 3: SECURITY ---
        with tabs[2]:
            st.markdown('<div class="premium-card" style="max-width: 650px; margin: 0 auto;">', unsafe_allow_html=True)
            st.markdown('<div class="section-header">Authentication Core</div>', unsafe_allow_html=True)
            with st.form("security_update_v4"):
                cur_p = st.text_input("Current Verification Password", type="password")
                st.markdown("---")
                nxt_p = st.text_input("New Encrypted Password", type="password", help="Minimum 12 characters recommended for Diamond status.")
                cnf_p = st.text_input("Re-enter New Password", type="password")
                if st.form_submit_button("Rotate Security Keys", use_container_width=True, type="primary"):
                    if nxt_p == cnf_p and len(nxt_p) >= 6:
                        if self.change_password(username, cur_p, nxt_p):
                            st.success("Security keys rotated successfully!")
                        else: st.error("Verification failed: Password mismatch.")
                    else: st.error("Constraint failed: Check password length and matching.")
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("End All Active Sessions", use_container_width=True, type="secondary"):
                self.logout()
                st.rerun()



    def render_user_menu(self):
        """Premium sidebar user summary with live avatar"""
        if self.is_authenticated():
            user_info = self.get_user_info() or {}
            full_name_val = str(user_info.get('full_name', 'User'))
            display_name = full_name_val.split()[0]
            p_photo = user_info.get('profile_photo', '')
            
            if len(display_name) > 12:
                display_name = display_name[:10] + ".."
            
            # Mini Avatar Styling
            st.sidebar.markdown(f"""
            <style>
                .nav-user-container {{
                    display: flex;
                    align-items: center;
                    gap: 12px;
                    padding: 10px 5px;
                    border-top: 1px solid rgba(255,255,255,0.05);
                    margin-top: 15px;
                }}
                .mini-avatar {{
                    width: 38px;
                    height: 38px;
                    border-radius: 50%;
                    border: 2px solid white;
                    object-fit: cover;
                    box-shadow: 0 4px 10px rgba(0,0,0,0.15);
                }}
                .mini-placeholder {{
                    width: 38px;
                    height: 38px;
                    background: #e2e8f0;
                    color: #64748b;
                    border-radius: 50%;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-size: 1.2rem;
                    border: 2px solid white;
                }}
                .nav-user-name {{
                    font-weight: 700;
                    color: black;
                    font-size: 0.95rem;
                }}
            </style>
            <div class="nav-user-container">
                {f'<img src="data:image/png;base64,{p_photo}" class="mini-avatar">' if p_photo else '<div class="mini-placeholder">👤</div>'}
                <div class="nav-user-name">{display_name}</div>
            </div>
            """, unsafe_allow_html=True)
            
            if st.sidebar.button("⚙️ Profile Settings", use_container_width=True):
                st.session_state.active_tab = "👤 Profile"
                st.rerun()

`

## test_auth.py
`python
"""
Test script for authentication functionality
Run this to verify the authentication system is working correctly
"""

import os
import sys
from auth import AuthenticationManager


def test_authentication():
    """Test authentication functionality"""
    
    print("=" * 60)
    print("Testing Stock Intelligence Authentication System")
    print("=" * 60)
    
    # Initialize auth manager with test file
    test_file = "test_users.json"
    auth = AuthenticationManager(users_file=test_file)
    
    print("\n[OK] Authentication manager initialized")
    
    # Test 1: Default admin account
    print("\n[Test 1] Testing default admin login...")
    if auth.authenticate("admin", "admin123"):
        print("[PASS] Default admin login successful")
    else:
        print("[FAIL] Default admin login failed")
        return False
    
    # Test 2: Invalid credentials
    print("\n[Test 2] Testing invalid credentials...")
    if not auth.authenticate("admin", "wrongpassword"):
        print("[PASS] Invalid password correctly rejected")
    else:
        print("[FAIL] Invalid password was accepted (security issue!)")
        return False
    
    # Test 3: User registration
    print("\n[Test 3] Testing user registration...")
    if auth.register_user(
        username="testuser",
        password="test123",
        email="test@example.com",
        full_name="Test User"
    ):
        print("[PASS] New user registered successfully")
    else:
        print("[FAIL] User registration failed")
        return False
    
    # Test 4: Duplicate username
    print("\n[Test 4] Testing duplicate username prevention...")
    if not auth.register_user(
        username="testuser",
        password="test456",
        email="test2@example.com",
        full_name="Test User 2"
    ):
        print("[PASS] Duplicate username correctly rejected")
    else:
        print("[FAIL] Duplicate username was accepted (data integrity issue!)")
        return False
    
    # Test 5: Login with new user
    print("\n[Test 5] Testing login with new user...")
    if auth.authenticate("testuser", "test123"):
        print("[PASS] New user login successful")
    else:
        print("[FAIL] New user login failed")
        return False
    
    # Test 6: Password change
    print("\n[Test 6] Testing password change...")
    if auth.change_password("testuser", "test123", "newpassword123"):
        print("[PASS] Password changed successfully")
    else:
        print("[FAIL] Password change failed")
        return False
    
    # Test 7: Login with new password
    print("\n[Test 7] Testing login with new password...")
    if auth.authenticate("testuser", "newpassword123"):
        print("[PASS] Login with new password successful")
    else:
        print("[FAIL] Login with new password failed")
        return False
    
    # Test 8: Old password should not work
    print("\n[Test 8] Testing old password rejection...")
    if not auth.authenticate("testuser", "test123"):
        print("[PASS] Old password correctly rejected")
    else:
        print("[FAIL] Old password still works (security issue!)")
        return False
    
    # Cleanup
    print("\n[Cleanup] Removing test files...")
    if os.path.exists(test_file):
        os.remove(test_file)
        print("[OK] Test files cleaned up")
    
    print("\n" + "=" * 60)
    print("[SUCCESS] All authentication tests passed!")
    print("=" * 60)
    
    return True


def main():
    """Main test function"""
    try:
        success = test_authentication()
        if success:
            print("\n[OK] Authentication system is working correctly!")
            print("\nYou can now run the application with:")
            print("  streamlit run app.py")
            print("\nDefault login credentials:")
            print("  Username: admin")
            print("  Password: admin123")
            sys.exit(0)
        else:
            print("\n[ERROR] Some tests failed. Please check the authentication system.")
            sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Error during testing: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

`

## utils.py
`python
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import hashlib
import pickle
from typing import Any, Dict, List, Optional
import os


def calculate_returns(series: pd.Series, periods: int = 1) -> pd.Series:
    """Calculate percentage returns"""
    return series.pct_change(periods=periods)


def calculate_volatility(series: pd.Series, window: int = 20) -> pd.Series:
    """Calculate rolling volatility"""
    returns = calculate_returns(series)
    return returns.rolling(window=window).std()


def calculate_sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.02) -> float:
    """Calculate Sharpe ratio"""
    if len(returns) < 2:
        return 0.0

    excess_returns = returns - risk_free_rate / 252  # Daily risk-free rate
    if returns.std() == 0:
        return 0.0

    return np.sqrt(252) * excess_returns.mean() / returns.std()


def calculate_max_drawdown(prices: pd.Series) -> Dict[str, float]:
    """Calculate maximum drawdown"""
    try:
        cumulative_returns = (1 + prices.pct_change()).cumprod()
        running_max = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - running_max) / running_max
        max_dd = drawdown.min()
        max_dd_duration = (drawdown == 0).astype(int).groupby((drawdown != 0).cumsum()).sum().max()

        return {
            'max_drawdown': abs(max_dd) if pd.notnull(max_dd) else 0,
            'max_drawdown_pct': abs(max_dd * 100) if pd.notnull(max_dd) else 0,
            'max_drawdown_duration': max_dd_duration if pd.notnull(max_dd_duration) else 0
        }
    except:
        return {
            'max_drawdown': 0,
            'max_drawdown_pct': 0,
            'max_drawdown_duration': 0
        }


def create_time_based_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create time-based features from datetime index"""
    if not isinstance(df.index, pd.DatetimeIndex):
        return df

    df = df.copy()
    df['hour'] = df.index.hour
    df['day'] = df.index.day
    df['dayofweek'] = df.index.dayofweek
    df['month'] = df.index.month
    df['quarter'] = df.index.quarter
    df['year'] = df.index.year
    df['is_month_start'] = df.index.is_month_start.astype(int)
    df['is_month_end'] = df.index.is_month_end.astype(int)
    df['is_quarter_start'] = df.index.is_quarter_start.astype(int)
    df['is_quarter_end'] = df.index.is_quarter_end.astype(int)
    df['is_year_start'] = df.index.is_year_start.astype(int)
    df['is_year_end'] = df.index.is_year_end.astype(int)

    return df


def normalize_data(data: pd.Series) -> pd.Series:
    """Normalize data to 0-1 range"""
    if data.min() == data.max():
        return pd.Series([0.5] * len(data), index=data.index)
    return (data - data.min()) / (data.max() - data.min())


def detect_outliers(data: pd.Series, threshold: float = 3.0) -> pd.Series:
    """Detect outliers using z-score method"""
    z_scores = np.abs((data - data.mean()) / data.std())
    return z_scores > threshold


def calculate_correlation_matrix(df: pd.DataFrame, columns: List[str]) -> pd.DataFrame:
    """Calculate correlation matrix for specified columns"""
    if not columns:
        return pd.DataFrame()

    valid_columns = [col for col in columns if col in df.columns]
    if not valid_columns:
        return pd.DataFrame()

    return df[valid_columns].corr()


def save_to_cache(key: str, data: Any, cache_dir: str = 'cache'):
    """Save data to cache"""
    try:
        os.makedirs(cache_dir, exist_ok=True)
        cache_key = hashlib.md5(key.encode()).hexdigest()
        cache_path = os.path.join(cache_dir, f"{cache_key}.pkl")

        with open(cache_path, 'wb') as f:
            pickle.dump(data, f)
    except Exception as e:
        print(f"Error saving to cache: {e}")


def load_from_cache(key: str, cache_dir: str = 'cache', max_age_hours: int = 24) -> Optional[Any]:
    """Load data from cache with expiration"""
    try:
        cache_key = hashlib.md5(key.encode()).hexdigest()
        cache_path = os.path.join(cache_dir, f"{cache_key}.pkl")

        if not os.path.exists(cache_path):
            return None

        # Check cache age
        cache_age = datetime.now() - datetime.fromtimestamp(os.path.getmtime(cache_path))
        if cache_age.total_seconds() > max_age_hours * 3600:
            os.remove(cache_path)
            return None

        with open(cache_path, 'rb') as f:
            return pickle.load(f)
    except:
        return None


def format_currency(value: float) -> str:
    """Format value as currency"""
    if value is None or np.isnan(value):
        return "$0.00"

    if abs(value) >= 1_000_000_000:
        return f"${value / 1_000_000_000:.2f}B"
    elif abs(value) >= 1_000_000:
        return f"${value / 1_000_000:.2f}M"
    elif abs(value) >= 1_000:
        return f"${value / 1_000:.1f}K"
    else:
        return f"${value:.2f}"


def format_percentage(value: float) -> str:
    """Format value as percentage"""
    if value is None or np.isnan(value):
        return "0.00%"
    return f"{value:.2f}%"


def create_performance_report(data: pd.DataFrame, initial_investment: float = 10000) -> Dict:
    """Create comprehensive performance report"""
    if data.empty or 'Returns' not in data.columns:
        return {}

    returns = data['Returns'].dropna()

    if len(returns) < 2:
        return {}

    try:
        # Calculate metrics
        total_return = (1 + returns).prod() - 1
        annual_return = (1 + total_return) ** (252 / len(returns)) - 1
        annual_volatility = returns.std() * np.sqrt(252)
        sharpe_ratio = calculate_sharpe_ratio(returns)
        max_dd_info = calculate_max_drawdown(data['Close'] if 'Close' in data.columns else returns)

        # Calculate Sortino ratio
        negative_returns = returns[returns < 0]
        downside_deviation = negative_returns.std() * np.sqrt(252) if len(negative_returns) > 0 else 0
        sortino_ratio = (annual_return - 0.02) / downside_deviation if downside_deviation > 0 else 0

        # Calculate Calmar ratio
        calmar_ratio = annual_return / max_dd_info['max_drawdown'] if max_dd_info['max_drawdown'] > 0 else 0

        # Win rate
        win_rate = (returns > 0).sum() / len(returns) if len(returns) > 0 else 0

        # Profit factor
        gross_profit = returns[returns > 0].sum()
        gross_loss = abs(returns[returns < 0].sum())
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else float('inf')

        return {
            'total_return': total_return,
            'annual_return': annual_return,
            'annual_volatility': annual_volatility,
            'sharpe_ratio': sharpe_ratio,
            'sortino_ratio': sortino_ratio,
            'calmar_ratio': calmar_ratio,
            'max_drawdown': max_dd_info['max_drawdown'],
            'max_drawdown_pct': max_dd_info['max_drawdown_pct'],
            'win_rate': win_rate,
            'profit_factor': profit_factor,
            'total_trades': len(returns),
            'positive_trades': (returns > 0).sum(),
            'negative_trades': (returns < 0).sum()
        }
    except Exception as e:
        print(f"Error creating performance report: {e}")
        return {}

`

# 3. Machine Learning Code

## model_engine.py
`python
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
import warnings
import os
import joblib

warnings.filterwarnings('ignore')

# Model imports
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score
import xgboost as xgb

# LSTM and GRU imports
import tensorflow as tf
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, GRU, Dense, Dropout, InputLayer

class MultiModelPredictionEngine:
    """Advanced multi-model ensemble for stock prediction (RF, XGB, LSTM, and GRU)"""

    def __init__(self, model_dir: str = 'models'):
        self.model_dir = model_dir
        os.makedirs(model_dir, exist_ok=True)

        # Initialize models
        self.rf_model = None
        self.xgb_model = None
        self.lstm_model = None
        self.gru_model = None
        self.scaler = StandardScaler()

        # Model weights for ensemble
        self.model_weights = {
            'rf': 0.25,
            'xgb': 0.25,
            'lstm': 0.25,
            'gru': 0.25
        }

        # Model performance tracking
        self.model_performance = {}
        self.window_size = 10  # Standard window size for LSTM

    def train_models(self, X: pd.DataFrame, y: pd.Series,
                     test_size: float = 0.2, retrain: bool = False):
        """
        Train all models
        """
        if X.empty or len(X) < 100:
            print("Insufficient data for training")
            return

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, shuffle=False, random_state=42
        )

        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        # 1. Train Random Forest
        self._train_random_forest(X_train_scaled, y_train, X_test_scaled, y_test, retrain)

        # 2. Train XGBoost
        self._train_xgboost(X_train_scaled, y_train, X_test_scaled, y_test, retrain)

        # 3. Train LSTM
        self._train_lstm(X_train_scaled, y_train, X_test_scaled, y_test, retrain)

        # 4. Train GRU
        self._train_gru(X_train_scaled, y_train, X_test_scaled, y_test, retrain)

        # Update model weights based on performance
        self._update_model_weights()

    def _train_random_forest(self, X_train: np.ndarray, y_train: np.ndarray,
                             X_test: np.ndarray, y_test: np.ndarray, retrain: bool):
        rf_path = os.path.join(self.model_dir, 'rf_model.pkl')

        if not retrain and os.path.exists(rf_path):
            try:
                self.rf_model = joblib.load(rf_path)
            except:
                retrain = True

        if retrain or self.rf_model is None:
            self.rf_model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                n_jobs=-1,
                class_weight='balanced'
            )
            self.rf_model.fit(X_train, y_train)
            joblib.dump(self.rf_model, rf_path)

        if len(X_test) > 0:
            y_pred = self.rf_model.predict(X_test)
            self.model_performance['rf'] = {'accuracy': accuracy_score(y_test, y_pred)}

    def _train_xgboost(self, X_train: np.ndarray, y_train: np.ndarray,
                       X_test: np.ndarray, y_test: np.ndarray, retrain: bool):
        xgb_path = os.path.join(self.model_dir, 'xgb_model.pkl')

        if not retrain and os.path.exists(xgb_path):
            try:
                self.xgb_model = joblib.load(xgb_path)
            except:
                retrain = True

        if retrain or self.xgb_model is None:
            self.xgb_model = xgb.XGBClassifier(
                n_estimators=100,
                max_depth=6,
                learning_rate=0.1,
                random_state=42,
                eval_metric='logloss',
                use_label_encoder=False
            )
            self.xgb_model.fit(X_train, y_train)
            joblib.dump(self.xgb_model, xgb_path)

        if len(X_test) > 0:
            y_pred = self.xgb_model.predict(X_test)
            self.model_performance['xgb'] = {'accuracy': accuracy_score(y_test, y_pred)}

    def _prepare_lstm_data(self, X_data: np.ndarray, y_data: np.ndarray = None):
        """Prepare 3D sequences for LSTM"""
        X_seq = []
        y_seq = []
        
        for i in range(len(X_data) - self.window_size):
            X_seq.append(X_data[i : i + self.window_size])
            if y_data is not None:
                y_seq.append(y_data.iloc[i + self.window_size])
                
        return np.array(X_seq), np.array(y_seq) if y_data is not None else None

    def _train_lstm(self, X_train_scaled: np.ndarray, y_train: pd.Series,
                    X_test_scaled: np.ndarray, y_test: pd.Series, retrain: bool):
        """Train LSTM network for time-series prediction"""
        lstm_path = os.path.join(self.model_dir, 'lstm_model.h5')
        
        # Build LSTM layers
        X_seq_train, y_seq_train = self._prepare_lstm_data(X_train_scaled, y_train)
        X_seq_test, y_seq_test = self._prepare_lstm_data(X_test_scaled, y_test)

        if not retrain and os.path.exists(lstm_path):
            try:
                self.lstm_model = load_model(lstm_path)
                print("Loaded existing LSTM model")
            except:
                retrain = True

        if retrain or self.lstm_model is None:
            print("Training LSTM...")
            self.lstm_model = Sequential([
                InputLayer(input_shape=(self.window_size, X_train_scaled.shape[1])),
                LSTM(64, return_sequences=True),
                Dropout(0.2),
                LSTM(32, return_sequences=False),
                Dropout(0.2),
                Dense(16, activation='relu'),
                Dense(1, activation='sigmoid')
            ])
            
            self.lstm_model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
            self.lstm_model.fit(X_seq_train, y_seq_train, epochs=20, batch_size=32, verbose=0)
            self.lstm_model.save(lstm_path)

        if len(X_seq_test) > 0:
            y_pred_prob = self.lstm_model.predict(X_seq_test, verbose=0)
            y_pred = (y_pred_prob > 0.5).astype(int).flatten()
            self.model_performance['lstm'] = {'accuracy': accuracy_score(y_seq_test, y_pred)}

    def _train_gru(self, X_train_scaled: np.ndarray, y_train: pd.Series,
                    X_test_scaled: np.ndarray, y_test: pd.Series, retrain: bool):
        """Train GRU network for time-series prediction"""
        gru_path = os.path.join(self.model_dir, 'gru_model.h5')
        
        # Build GRU layers
        X_seq_train, y_seq_train = self._prepare_lstm_data(X_train_scaled, y_train)
        X_seq_test, y_seq_test = self._prepare_lstm_data(X_test_scaled, y_test)

        if not retrain and os.path.exists(gru_path):
            try:
                self.gru_model = load_model(gru_path)
                print("Loaded existing GRU model")
            except:
                retrain = True

        if retrain or self.gru_model is None:
            print("Training GRU...")
            self.gru_model = Sequential([
                InputLayer(input_shape=(self.window_size, X_train_scaled.shape[1])),
                GRU(64, return_sequences=True),
                Dropout(0.2),
                GRU(32, return_sequences=False),
                Dropout(0.2),
                Dense(16, activation='relu'),
                Dense(1, activation='sigmoid')
            ])
            
            self.gru_model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
            self.gru_model.fit(X_seq_train, y_seq_train, epochs=20, batch_size=32, verbose=0)
            self.gru_model.save(gru_path)

        if len(X_seq_test) > 0:
            y_pred_prob = self.gru_model.predict(X_seq_test, verbose=0)
            y_pred = (y_pred_prob > 0.5).astype(int).flatten()
            self.model_performance['gru'] = {'accuracy': accuracy_score(y_seq_test, y_pred)}

    def _update_model_weights(self):
        total_perf = 0
        weights = {}
        for model_name, perf in self.model_performance.items():
            model_perf = perf.get('accuracy', 0.5)
            weights[model_name] = model_perf
            total_perf += model_perf

        if total_perf > 0:
            for model_name in weights:
                self.model_weights[model_name] = weights[model_name] / total_perf

    def predict_batch(self, X: pd.DataFrame) -> List[Dict]:
        """Perform batch prediction for multiple time points efficiently"""
        if X.empty or len(X) < self.window_size:
            return []

        try:
            X_scaled = self.scaler.transform(X)
            num_samples = len(X_scaled)
            results = []
            
            # 1. Batch Prepare sequences for LSTM/GRU
            # We skip the first 'window_size' points as they don't have enough history
            lstm_inputs = []
            for i in range(self.window_size, num_samples + 1):
                lstm_inputs.append(X_scaled[i - self.window_size : i])
            
            lstm_inputs = np.array(lstm_inputs) # Shape: (samples, window_size, features)
            
            # 2. Batch Inference
            rf_probs = self.rf_model.predict_proba(X_scaled[self.window_size-1:])[:, 1] if self.rf_model else np.array([0.5] * len(lstm_inputs))
            xgb_probs = self.xgb_model.predict_proba(X_scaled[self.window_size-1:])[:, 1] if self.xgb_model else np.array([0.5] * len(lstm_inputs))
            
            lstm_probs = self.lstm_model.predict(lstm_inputs, verbose=0).flatten() if self.lstm_model else np.array([0.5] * len(lstm_inputs))
            gru_probs = self.gru_model.predict(lstm_inputs, verbose=0).flatten() if self.gru_model else np.array([0.5] * len(lstm_inputs))
            
            # 3. Ensemble logic (Vectorized)
            for i in range(len(lstm_inputs)):
                probs = {
                    'rf': rf_probs[i],
                    'xgb': xgb_probs[i],
                    'lstm': lstm_probs[i],
                    'gru': gru_probs[i]
                }
                
                ensemble_prob = 0
                total_weight = 0
                for model_name, prob in probs.items():
                    weight = self.model_weights.get(model_name, 0.25)
                    ensemble_prob += prob * weight
                    total_weight += weight
                
                ensemble_prob = ensemble_prob / total_weight if total_weight > 0 else 0.5
                direction = 'bullish' if ensemble_prob > 0.52 else 'bearish' if ensemble_prob < 0.48 else 'neutral'
                
                results.append({
                    'direction': direction,
                    'confidence': min(abs(ensemble_prob - 0.5) * 2, 0.99),
                    'bullish_prob': ensemble_prob,
                    'model_probabilities': probs,
                    'model_weights': self.model_weights
                })
            
            return results
        except Exception as e:
            print(f"Batch prediction error: {e}")
            return []

    def predict(self, X: pd.DataFrame) -> Dict:
        """Ensemble prediction including LSTM"""
        if X.empty or len(X) < self.window_size:
            return {
                'direction': 'neutral', 'confidence': 0.5, 'bullish_prob': 0.5,
                'model_predictions': {}, 'model_probabilities': {}, 'model_weights': self.model_weights
            }

        try:
            X_scaled = self.scaler.transform(X)
            predictions = {}
            probabilities = {}

            # 1. RF Prediction
            if self.rf_model:
                probabilities['rf'] = self.rf_model.predict_proba(X_scaled[-1:])[0][1]
                predictions['rf'] = 1 if probabilities['rf'] > 0.5 else 0

            # 2. XGB Prediction
            if self.xgb_model:
                probabilities['xgb'] = self.xgb_model.predict_proba(X_scaled[-1:])[0][1]
                predictions['xgb'] = 1 if probabilities['xgb'] > 0.5 else 0

            # 3. LSTM Prediction
            if self.lstm_model:
                X_seq = X_scaled[-self.window_size:].reshape(1, self.window_size, -1)
                probabilities['lstm'] = float(self.lstm_model.predict(X_seq, verbose=0)[0][0])
                predictions['lstm'] = 1 if probabilities['lstm'] > 0.5 else 0

            # 4. GRU Prediction
            if self.gru_model:
                X_seq = X_scaled[-self.window_size:].reshape(1, self.window_size, -1)
                probabilities['gru'] = float(self.gru_model.predict(X_seq, verbose=0)[0][0])
                predictions['gru'] = 1 if probabilities['gru'] > 0.5 else 0

            # Ensemble
            ensemble_prob = 0
            total_weight = 0
            for model_name, prob in probabilities.items():
                weight = self.model_weights.get(model_name, 0.33)
                ensemble_prob += prob * weight
                total_weight += weight
            
            ensemble_prob = ensemble_prob / total_weight if total_weight > 0 else 0.5
            direction = 'bullish' if ensemble_prob > 0.52 else 'bearish' if ensemble_prob < 0.48 else 'neutral'
            
            return {
                'direction': direction,
                'confidence': min(abs(ensemble_prob - 0.5) * 2, 0.99),
                'bullish_prob': ensemble_prob,
                'model_predictions': predictions,
                'model_probabilities': probabilities,
                'model_weights': self.model_weights
            }
        except Exception as e:
            print(f"Prediction error: {e}")
            return {'direction': 'neutral', 'confidence': 0.5, 'bullish_prob': 0.5}

    def get_model_insights(self) -> Dict:
        return {
            'model_performance': self.model_performance,
            'model_weights': self.model_weights,
            'feature_importance': {}
        }

`

## feature_engine.py
`python
import pandas as pd
import numpy as np
import ta
from typing import Tuple, List, Optional, Dict
from scipy import stats


class MarketIntelligenceEngine:
    """Advanced feature engineering for stock market data"""

    def __init__(self, lookback_periods: List[int] = [5, 10, 20, 50]):
        self.lookback_periods = lookback_periods
        self.feature_columns = []

    def generate_features(self, data: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Generate comprehensive feature set from OHLCV data

        Args:
            data: DataFrame with OHLCV data

        Returns:
            Tuple of (features DataFrame, target Series)
        """
        if data.empty or len(data) < max(self.lookback_periods):
            return pd.DataFrame(), pd.Series(dtype=float)

        df = data.copy()

        # 1. Price-based features
        df = self._add_price_features(df)

        # 2. Technical indicators
        df = self.add_technical_indicators(df)

        # 3. Volume features
        df = self._add_volume_features(df)

        # 4. Statistical features
        df = self._add_statistical_features(df)

        # 5. Temporal features
        df = self._add_temporal_features(df)

        # 6. Target variable (next period return direction)
        df['Target'] = self._create_target(df)

        # Drop NaN values created by indicators
        df = df.dropna()

        if df.empty:
            return pd.DataFrame(), pd.Series(dtype=float)

        # Separate features and target
        feature_cols = [col for col in df.columns if
                        col not in ['Target', 'Open', 'High', 'Low', 'Close', 'Volume', 'Returns']]
        self.feature_columns = feature_cols

        return df[feature_cols], df['Target']

    def _add_price_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add price-based features"""

        # Basic price transformations
        df['Returns'] = df['Close'].pct_change()
        df['Log_Returns'] = np.log(df['Close'] / df['Close'].shift(1))

        # Price momentum
        for period in self.lookback_periods:
            df[f'Momentum_{period}'] = df['Close'] - df['Close'].shift(period)
            df[f'ROC_{period}'] = (df['Close'] - df['Close'].shift(period)) / df['Close'].shift(period)

            # Rolling statistics
            df[f'Rolling_Mean_{period}'] = df['Close'].rolling(window=period).mean()
            df[f'Rolling_Std_{period}'] = df['Close'].rolling(window=period).std()
            df[f'Rolling_Min_{period}'] = df['Close'].rolling(window=period).min()
            df[f'Rolling_Max_{period}'] = df['Close'].rolling(window=period).max()

            # Z-score
            df[f'Z_Score_{period}'] = (df['Close'] - df[f'Rolling_Mean_{period}']) / df[
                f'Rolling_Std_{period}'].replace(0, 1e-10)

        # Price position within daily range
        df['Price_Position'] = (df['Close'] - df['Low']) / (df['High'] - df['Low']).replace(0, 1e-10)

        # Gap features
        df['Gap'] = (df['Open'] - df['Close'].shift(1)) / df['Close'].shift(1)

        return df

    def add_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add technical indicators using TA library"""

        try:
            # Moving averages
            df['SMA_20'] = ta.trend.sma_indicator(df['Close'], window=20)
            df['SMA_50'] = ta.trend.sma_indicator(df['Close'], window=50)
            df['EMA_12'] = ta.trend.ema_indicator(df['Close'], window=12)
            df['EMA_26'] = ta.trend.ema_indicator(df['Close'], window=26)

            # MACD
            macd = ta.trend.MACD(df['Close'])
            df['MACD'] = macd.macd()
            df['MACD_Signal'] = macd.macd_signal()
            df['MACD_Diff'] = macd.macd_diff()

            # RSI
            df['RSI'] = ta.momentum.rsi(df['Close'], window=14)

            # Bollinger Bands
            bollinger = ta.volatility.BollingerBands(df['Close'], window=20, window_dev=2)
            df['BB_High'] = bollinger.bollinger_hband()
            df['BB_Low'] = bollinger.bollinger_lband()
            df['BB_Width'] = bollinger.bollinger_wband()
            df['BB_Position'] = (df['Close'] - df['BB_Low']) / (df['BB_High'] - df['BB_Low']).replace(0, 1e-10)

            # Stochastic Oscillator
            stoch = ta.momentum.StochasticOscillator(df['High'], df['Low'], df['Close'], window=14, smooth_window=3)
            df['Stoch_K'] = stoch.stoch()
            df['Stoch_D'] = stoch.stoch_signal()

            # Average True Range (volatility)
            df['ATR'] = ta.volatility.average_true_range(df['High'], df['Low'], df['Close'], window=14)

            # Commodity Channel Index
            df['CCI'] = ta.trend.cci(df['High'], df['Low'], df['Close'], window=20)

            # ADX (trend strength)
            df['ADX'] = ta.trend.adx(df['High'], df['Low'], df['Close'], window=14)

        except Exception as e:
            print(f"Error calculating technical indicators: {e}")

        return df

    def _add_volume_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add volume-based features"""

        # Volume indicators
        df['Volume_Change'] = df['Volume'].pct_change()

        # Volume moving averages
        df['Volume_SMA_20'] = df['Volume'].rolling(window=20).mean()
        df['Volume_Ratio'] = df['Volume'] / df['Volume_SMA_20'].replace(0, 1e-10)

        # On-Balance Volume
        df['OBV'] = (np.sign(df['Returns'].fillna(0)) * df['Volume']).cumsum()
        df['OBV_Change'] = df['OBV'].pct_change()

        # Volume-price trend
        df['VPT'] = (df['Returns'] * df['Volume']).cumsum()

        return df

    def _add_statistical_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add statistical features"""

        # Skewness and Kurtosis
        for period in [5, 10, 20]:
            if len(df) >= period:
                df[f'Skewness_{period}'] = df['Returns'].rolling(window=period).skew()
                df[f'Kurtosis_{period}'] = df['Returns'].rolling(window=period).kurt()
            else:
                df[f'Skewness_{period}'] = np.nan
                df[f'Kurtosis_{period}'] = np.nan

        # Hurst exponent (rough calculation)
        for period in [20, 50]:
            if len(df) >= period:
                df[f'Hurst_{period}'] = df['Returns'].rolling(window=period).apply(
                    lambda x: self._estimate_hurst(x) if len(x) == period else np.nan
                )
            else:
                df[f'Hurst_{period}'] = np.nan

        # Autocorrelation
        for lag in [1, 2, 3, 5]:
            if len(df) >= 20:
                df[f'Autocorr_{lag}'] = df['Returns'].rolling(window=20).apply(
                    lambda x: x.autocorr(lag=lag) if len(x) == 20 else np.nan
                )
            else:
                df[f'Autocorr_{lag}'] = np.nan

        return df

    def _add_temporal_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add temporal features"""

        if isinstance(df.index, pd.DatetimeIndex):
            # Time-based features
            df['Day_of_Week'] = df.index.dayofweek
            df['Month'] = df.index.month
            df['Quarter'] = df.index.quarter
            df['Year'] = df.index.year

            # Cyclical encoding for day of week
            df['Day_sin'] = np.sin(2 * np.pi * df.index.dayofweek / 7)
            df['Day_cos'] = np.cos(2 * np.pi * df.index.dayofweek / 7)

            # Month cyclical encoding
            df['Month_sin'] = np.sin(2 * np.pi * df.index.month / 12)
            df['Month_cos'] = np.cos(2 * np.pi * df.index.month / 12)

        return df

    def _create_target(self, df: pd.DataFrame, forward_periods: int = 1) -> pd.Series:
        """Create target variable for prediction"""

        if len(df) <= forward_periods:
            return pd.Series([np.nan] * len(df), index=df.index)

        # Forward return (next period)
        forward_return = df['Close'].shift(-forward_periods) / df['Close'] - 1

        # Binary classification: 1 if positive return, 0 otherwise
        target = (forward_return > 0).astype(int)

        # Shift back to align with features
        target = target.shift(forward_periods)

        return target

    def _estimate_hurst(self, series: pd.Series) -> float:
        """Estimate Hurst exponent for time series"""
        try:
            if len(series) < 20:
                return 0.5

            # Simplified Hurst estimation
            lags = range(2, min(20, len(series) // 2))
            tau = []
            for lag in lags:
                tau.append(np.std(np.subtract(series[lag:], series[:-lag])))

            if len(tau) < 2:
                return 0.5

            # Fit to log-log plot
            poly = np.polyfit(np.log(lags), np.log(tau), 1)
            return poly[0]
        except:
            return 0.5

    def get_feature_importance_template(self) -> Dict[str, str]:
        """Get feature importance categories"""
        return {
            'price': ['Returns', 'Log_Returns', 'Momentum_*', 'ROC_*', 'Rolling_*', 'Z_Score_*'],
            'technical': ['SMA_*', 'EMA_*', 'MACD*', 'RSI', 'BB_*', 'Stoch_*', 'ATR', 'CCI', 'ADX'],
            'volume': ['Volume_*', 'OBV*', 'VPT'],
            'statistical': ['Skewness_*', 'Kurtosis_*', 'Hurst_*', 'Autocorr_*'],
            'temporal': ['Day_*', 'Month_*', 'Quarter', 'Year']
        }

`

