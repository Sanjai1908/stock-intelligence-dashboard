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
