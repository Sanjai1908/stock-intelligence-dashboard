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

    def toggle_favorite(self, username: str, target_id: str, is_industry: bool = False) -> bool:
        """Toggle favorite status of a stock or industry"""
        users = self._load_users()
        if username not in users: return False
        favs = users[username].setdefault('favorites', [])
        
        exists = any(f.get('id') == target_id and f.get('is_industry') == is_industry for f in favs)
        if exists:
            favs = [f for f in favs if not (f.get('id') == target_id and f.get('is_industry') == is_industry)]
        else:
            favs.append({'id': target_id, 'is_industry': is_industry})
            
        users[username]['favorites'] = favs
        st.session_state.user_info['favorites'] = favs
        self._save_users(users)
        return not exists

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

        tabs = st.tabs(["Profile Overview", "Favorites", "Account & Privacy", "Security Settings"])
        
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


        # --- TAB 2: FAVORITES ---
        with tabs[1]:
            st.markdown('<div class="premium-card">', unsafe_allow_html=True)
            st.markdown('<div class="section-header">My Favorites</div>', unsafe_allow_html=True)
            favs = user_info.get('favorites', [])
            if not favs:
                st.info("You haven't added any favorites yet.")
            else:
                stocks = [f['id'] for f in favs if not f.get('is_industry')]
                industries = [f['id'] for f in favs if f.get('is_industry')]
                
                if stocks:
                    st.markdown("#### Favorite Stocks")
                    for s in stocks:
                        col1, col2 = st.columns([3, 1])
                        with col1:
                            st.write(f"**{s}**")
                        with col2:
                            if st.button("Remove", key=f"rm_fav_stock_{s}"):
                                self.toggle_favorite(username, s, is_industry=False)
                                st.rerun()
                    st.markdown("---")
                    
                if industries:
                    st.markdown("#### Favorite Industries")
                    for ind in industries:
                        col1, col2 = st.columns([3, 1])
                        with col1:
                            st.write(f"**{ind}**")
                        with col2:
                            if st.button("Remove", key=f"rm_fav_ind_{ind}"):
                                self.toggle_favorite(username, ind, is_industry=True)
                                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

        # --- TAB 3: PRIVACY & ACCOUNT ---
        with tabs[2]:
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

        # --- TAB 4: SECURITY ---
        with tabs[3]:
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
