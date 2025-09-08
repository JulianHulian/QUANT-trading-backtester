# QUANT-trading-backtester
Developed a backtesting tool that enables users to evaluate two distinct trading strategies on historical stock data, delivering detailed performance metrics that help analysts identify effective approaches and pinpoint areas for improvement.

# Demo
Try the app here!
https://quant-trading-backtester-jlmc4x9hc3yctx6y7wsvng.streamlit.app/

# Features
- **Test Three Trading Strategies**
  - Buy and Hold: Purchase as much stock as possible at the start and hold till the end of the period.
  - Moving Averages Crossover: Trend-following strategy using short and long-term moving averages.
  - Relative Strength Index: Momentum-following strategy that uses overbought and oversold thresholds to decide when to buy and sell.
  
- **Visualize the performance**
  - Each test provides a visual represnetation in a line chart.
  - Allows the user to understand when stocks were bought and sold easily.
    
- **Calculates Performance Metrics**
  - Sharpe Ratio: Measures how much return you get per unit of risk taken.
  - Max Drawdown: Shows the worst peak-to-trough loss you'd experience during the investment period.
  - Volatility: It measures how much your portfolio bounces around day-to-day, expressed annually.
  - Calmar Ratio: The annual return divided by maximum drawdown - shows return per unit of worst-case risk.

# Technologies/Languages used
- **Python:** Main programming language
- **Streamlit**: Used to deploy and showcase the tool
- **Pandas:** Holds dataframes and helps with data
- **yfinance:** Historical data of stock markets

# Installation

1. Clone the repository
```bash
git clone https://github.com/juliancausby/quant-trading-backtester.git
cd quant-trading-backtester
```

2. Install dependencies from requirements.txt
```bash
pip install -r requirements.txt
```

3. Run the application
```bash
streamlit run app.py
```

# How to Use this tool
1. Choose a stock on the sidebar (e.g. AAPL)
2. Select a start and end date for the period
3. Input a starting sum of money
4. Choose a trading strategy (Add extra parameters if needed)
5. Press "Run backtest!"

# Output after usage
1. **General results** - Final portfolio value, total return, years invested, average annual return
2. **Visual Line Graph** - Line chart showcasing the portfolio value against time within the time period
3. **Performance Metrics** - Sharpe Ratio, Max Drawdown, Volatility, Calmar Ratio
4. **Raw Data** - If prompted for by the user, the last and first 5 days stock values is shown.

# Trading Strategies Explained

**Buy & Hold:**
Simply purchases as many stock as the starting sum of money can afford. Stays in the market all the way till the end of the time period.

**Moving Average Crossover:**
Generates buy signals for when the short-term averages crosses above the long-term averages. Users have extra parameters if they want to customize the short and long periods.

**RSI Strategy:**
Calculates the RSI (Relative Strength Index) to let the program understood when the stocks are overbought or oversold. The strategy buys when oversold and sells when overbought. Users have extra parameters if they want to customize the overbought and oversold variables.

# Contribuitions 
This is a personal learning project, but feedback and suggestions are welcome!

