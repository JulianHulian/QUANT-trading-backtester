import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

# Function called to gather data from yfinance
def get_stock_data(stock, start_date, end_date):
    try:
        data = yf.download(stock, start_date, end_date)
        return data
    except:
        return None

# Functionality for the Buy and Hold strategy
def buy_and_hold_strat(data, start_money):
    prices = data['Close']

    # Grabs how much a stock was worth at the start date
    start_stock_value = prices.iloc[0]
    stocks_bought = start_money / start_stock_value

    # Holds that amount of stocks and calculates how much thats worth per day into a portfolio
    portfolio = stocks_bought * prices

    return portfolio

# Functionality for the Moving Averages Crossover strategy
def mac_strat(data, short_window,long_window,start_money):
    prices = data['Close']

    # Gather the short and long rolling averages
    short_avg = prices.rolling(window = short_window).mean()
    long_avg = prices.rolling(window = long_window).mean()
    
    # Creates a list of 0s and 1s to decide when to buy or sell
    signals = (short_avg > long_avg).astype(int)

    # Creates a list of percentage change each day
    returns_daily = prices.pct_change()

    # Creates a list of percentage change if only in the market when needed to be
    strategy_returns = signals.shift(1) * returns_daily

    # Calculates how much the portfolio is worth each day
    portfolio = start_money * (1 + strategy_returns.fillna(0)).cumprod()

    return portfolio

# Functionality for the Relative Strength Index Strategy
def rsi_strat(data, start_money, rsi_period, rsi_oversold, rsi_overbought):
    prices = data['Close']

    # Calculates how much the price changes each day
    price_changes = prices.diff()

    # Creates lists of gains and losses throughout the period
    gains = price_changes.where(price_changes > 0, 0)
    losses = -price_changes.where(price_changes < 0, 0)

    # Calculates the average gains and losses during the period
    avg_gains = gains.rolling(window = rsi_period).mean()
    avg_losses = losses.rolling(window = rsi_period).mean()

    # Calculates the RS and RSI
    rs = avg_gains/avg_losses.replace(0,0.00001)
    rsi = 100 - (100 / (1 + rs))

    # Creates a dataframe in pandas to hold signals to decide when to buy and sell
    signals = pd.DataFrame(0.0, index=rsi.index, columns=rsi.columns)

    # Fills out that dataframe
    signals[rsi < rsi_oversold] = 1
    signals[rsi > rsi_overbought] = 0

    # Fills following/empty spots
    signals = signals.ffill()
    signals = signals.fillna(0)

    # Calculates the daily returns
    returns_daily = prices.pct_change()

    # Calculates how much the strategy returns each day by multiplying the current signal
    strategy_returns = signals.shift(1) * returns_daily

    # Calculates how much the portfolio is worth each day
    portfolio = start_money * (1 + strategy_returns.fillna(0)).cumprod()

    return portfolio


# Functionality for showing a simple Streamlit graph showcasing the portfolio
def visuals(portfolio, stock):
    st.subheader(f" 📈 {stock} Portfolio Performance 📈 ")
    st.line_chart(portfolio)

# Functionality for calling each performance metric
def performance_metrics(portfolio, annual_return):
    
    #Calculate Sharpe Ratio
    returns_daily = portfolio.pct_change()
    volatility = returns_daily.std()
    annual_volatility = float(volatility * (252 ** 0.5))

    sharpe_ratio = float(((annual_return/100) - 0.02) / annual_volatility)

    #Calculating Max Drawdown
    current_max = portfolio.expanding().max()
    drawdowns = (portfolio - current_max) / current_max

    max_drawdown = float(drawdowns.min())*100

    #Calculating Calmar Ratio
    calmar_ratio = float((annual_return) / abs(max_drawdown))


    return sharpe_ratio, max_drawdown, (annual_volatility*100),calmar_ratio



# Title
st.title("Quant Backtester")
st.write("By Julian Causby!")

# Sidebar
st.sidebar.header("Customize your backtest!")

# Allows user to choose stock
stock = st.sidebar.text_input("Stock Selection", value = "AAPL", help = "Examples include AAPL (Apple), MSFT (Microsoft), GOOGL (Google)")
st.sidebar.write(f"You entered: {stock}")

# Allow user to set a start and end time
default_start = datetime.now() - timedelta(days=3650)
default_end = datetime.now()

start_date = st.sidebar.date_input("Start Date", value = default_start, help = "Backtest start date - more history gives better strategy validation")
end_date = st.sidebar.date_input("End Date", value = default_end, help = "Backtest end date - typically set to today")

# Allow user to give a startin amount of money
start_money = st.sidebar.number_input("Starting Cash Value", value = 10000, help = "Enter how much cash value the tested method starts with")

# Allow user to choose a Strategy
strategy = st.sidebar.selectbox("Choose trading strategy", ["Buy & Hold", "Moving Average Crossover","Relative Strength Index"])

# Extra user inputs if the Moving Average Crossover strategy is chosen
if strategy == "Moving Average Crossover":
    st.sidebar.subheader("Please choose parameters!")
    short_window = st.sidebar.slider("Short MA Period",5, 50, 20)
    long_window = st.sidebar.slider("Long MA Period", 20, 200, 50)
    st.sidebar.caption(f"Buys when the last {short_window} days average, rises above the last {long_window} days average")
    st.sidebar.caption(f"Sells when the last {short_window} days average, dips below the last {long_window} days average")

# Extra user inputs if the Relative Strength Index strategy is chosen
if strategy == "Relative Strength Index":
    st.sidebar.subheader("Please choose parameters!")
    rsi_period = st.sidebar.slider("RSI Period", 7, 21, 14)
    rsi_oversold = st.sidebar.slider("RSI Oversold", 20, 40, 30)
    rsi_overbought = st.sidebar.slider("RSI Overbought", 60, 80, 70)
    st.sidebar.caption(f"Buys when the RSI dips below {rsi_oversold}")
    st.sidebar.caption(f"Sells when the RSI rises above {rsi_overbought}")

# Button to run the backtest
backtestButton = st.sidebar.button("Run Backtest!", type = "primary")

if backtestButton:
    st.write(f" 🔄 Attempting to fetch data from {stock} 🔄")
    data = get_stock_data(stock, start_date, end_date)
    
    # Simplified data table for extra raw results if required by the User
    simplified_data = data[['Close', 'Volume']].copy()
    simplified_data = simplified_data.rename(columns={
        'Close' : 'Stock Price ($)',
        'Volume' : 'Shares Traded'
    })

    # If statement for if the data is found within yfinance
    if data is not None and len(data) > 0:
        st.write(" ✅ Successfully accesed the data! ✅ ")


        amount_of_years = (end_date - start_date).days / 365.25
        

        if strategy == "Buy & Hold":
            st.subheader("Here are your results!")
            portfolio = buy_and_hold_strat(data, start_money)

            final_value = float(portfolio.iloc[-1])

            return_perc = float((final_value - start_money) / start_money * 100)

            col1, col2 = st.columns(2)
    
            with col1:
                st.metric("💰 Final Portfolio Value 💰", f"${final_value:,.2f}", f"${final_value - start_money:,.2f}")
            
            with col2:
                st.metric("Total Return", f"{return_perc:.1f}%")

            annual_return = ((final_value / start_money) ** (1/amount_of_years) - 1) * 100

            col3, col4 = st.columns(2)

            with col3:
                st.metric("Years Invested", f"{amount_of_years:,.1f}")

            with col4:
                st.metric("Average Annual Return", f"{annual_return:,.2f}%")

            visuals(portfolio, stock)
    
        if strategy == "Moving Average Crossover":
            st.subheader("Here are your results!")

            portfolio = mac_strat(data, short_window,long_window, start_money)

            final_value = float(portfolio.iloc[-1])

            return_perc = float((final_value - start_money) / start_money * 100)

            col1, col2 = st.columns(2)
    
            with col1:
                st.metric("💰 Final Portfolio Value 💰", f"${final_value:,.2f}", f"${final_value - start_money:,.2f}")
            
            with col2:
                st.metric("Total Return", f"{return_perc:.1f}%")

            annual_return = ((final_value / start_money) ** (1/amount_of_years) - 1) * 100

            col3, col4 = st.columns(2)

            with col3:
                st.metric("Years Invested", f"{amount_of_years:,.1f}")

            with col4:
                st.metric("Average Annual Return", f"{annual_return:,.2f}%")
            
            visuals(portfolio, stock)

        if strategy == "Relative Strength Index":
            st.subheader("Here are your results!")

            portfolio = rsi_strat(data, start_money, rsi_period, rsi_oversold, rsi_overbought)

            final_value = float(portfolio.iloc[-1])

            return_perc = float((final_value - start_money) / start_money * 100)

            col1, col2 = st.columns(2)
    
            with col1:
                st.metric("💰 Final Portfolio Value 💰", f"${final_value:,.2f}", f"${final_value - start_money:,.2f}")
            
            with col2:
                st.metric("Total Return", f"{return_perc:.1f}%")

            annual_return = ((final_value / start_money) ** (1/amount_of_years) - 1) * 100

            col3, col4 = st.columns(2)

            with col3:
                st.metric("Years Invested", f"{amount_of_years:,.1f}")

            with col4:
                st.metric("Average Annual Return", f"{annual_return:,.2f}%")
            
            visuals(portfolio, stock)


        
        

        sharpe_ratio, max_drawdown, volatility, calmar_ratio = performance_metrics(portfolio, annual_return)

        st.subheader("Here are some performance metrics!")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Sharpe Ratio", f"{sharpe_ratio:,.2f}")
        
        with col2:
            st.metric("Max Drawdown", f"{max_drawdown:,.2f}%")
        
        with col3:
            st.metric("Volatility", f"{volatility:,.2f}%")

        with col4:
            st.metric("Calmar Ratio", f"{calmar_ratio:,.2f}")
        
        col5, col6, col7, col8 = st.columns(4)

        with col5:
            with st.expander("What is Sharpe Ratio?"):
                st.write("It Measures how much return you get per unit of risk taken. Higher numbers are better - above 1.0 is good, above 2.0 is excellent.")

        with col6:
            with st.expander("What is Max Drawdown?"):
                st.write("Shows the worst peak-to-trough loss you'd experience during the investment period. Lower absolute numbers are better - tells you the biggest losing streak you'd need to endure.")
        
        with col7:
            with st.expander("What is Volatility?"):
                st.write("It measures how much your portfolio bounces around day-to-day, expressed annually. Lower volatility means steadier, more predictable returns with less stress.")
        
        with col8:
            with st.expander("What is the Calmar Ratio?"):
                st.write("It is the Annual return divided by maximum drawdown - shows return per unit of worst-case risk. Higher is better, with values above 1.0 being strong performance.")

        with st.expander("Click to see some raw data samples!"):
                st.write("Here is a preview of the first 5 days of data")
                st.dataframe(simplified_data.head())
                st.write("Here is a preview of the last 5 days of data")
                st.dataframe(simplified_data.tail())
                st.divider()
        
    
    else:
        st.write(" ❌ Data could not be found, check the Stock name again ❌ ")

