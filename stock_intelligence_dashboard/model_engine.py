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
