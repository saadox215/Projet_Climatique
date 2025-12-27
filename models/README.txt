LSTM Weather Forecasting Model (t+1h)

INPUT:
- Shape: (batch, 23, 7)
- Data must be normalized using scaler_weather.pkl

OUTPUT:
- Shape: (batch, 7)
- Predictions are normalized → apply inverse_transform

FEATURE ORDER:
1. Temperature
2. Apparent Temperature
3. Humidity
4. Wind Speed
5. Wind Bearing
6. Visibility
7. Pressure
