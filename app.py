from flask import Flask, render_template, request
import requests
import matplotlib.pyplot as plt
from datetime import datetime
import pandas as pd
import os

app = Flask(__name__)

API_KEY = "G6S32AHULPHG2KS5"



# Load stock symbols from CSV
def load_stock_symbols():
    df = pd.read_csv("stocks.csv")
    return df["Symbol"].tolist()

STOCK_SYMBOLS = load_stock_symbols()



# Helper: find correct time series key
def get_time_series_key(data):
    return next((k for k in data.keys() if "Time Series" in k), None)



# Create chart image
def create_chart(data, chart_type, stock_symbol, begin_date, end_date):
    key_name = get_time_series_key(data)
    if not key_name:
        return None

    ts = data[key_name]

    dates = []
    closing_prices = []

    for date_str, daily_data in ts.items():
        if begin_date <= date_str <= end_date:
            dates.append(datetime.strptime(date_str, "%Y-%m-%d"))
            closing_prices.append(float(daily_data["4. close"]))

    if not dates:
        return None

    dates, closing_prices = zip(*sorted(zip(dates, closing_prices)))

    # Plot
    plt.figure(figsize=(10, 6))

    if chart_type == "bar":
        plt.bar(dates, closing_prices)
    else:
        plt.plot(dates, closing_prices, marker='o')

    plt.title(f"{stock_symbol.upper()} Closing Prices ({begin_date} → {end_date})")
    plt.xlabel("Date")
    plt.ylabel("Closing Price (USD)")
    plt.grid(True)
    plt.tight_layout()

    # Save to static folder
    chart_path = "static/stock_chart.png"
    plt.savefig(chart_path)
    plt.close()

    return chart_path



# Flask Route
@app.route("/", methods=["GET", "POST"])
def index():
    chart_path = None
    error_message = None

    if request.method == "POST":
        stock_symbol = request.form.get("stock_symbol")
        chart_type = request.form.get("chart_type")
        time_series_choice = request.form.get("time_series")
        begin_date = request.form.get("begin_date")
        end_date = request.form.get("end_date")

        # Time series selection
        time_series_map = {
            "1": "TIME_SERIES_DAILY",
            "2": "TIME_SERIES_WEEKLY",
            "3": "TIME_SERIES_MONTHLY",
        }

        function = time_series_map.get(time_series_choice, "TIME_SERIES_DAILY")

        # Validate date formats
        try:
            datetime.strptime(begin_date, "%Y-%m-%d")
            datetime.strptime(end_date, "%Y-%m-%d")

            if end_date < begin_date:
                error_message = "End date cannot be before the beginning date."
                return render_template(
                    "index.html",
                    symbols=STOCK_SYMBOLS,
                    chart=None,
                    error=error_message
                )
        except:
            error_message = "Invalid date format. Use YYYY-MM-DD."
            return render_template(
                "index.html",
                symbols=STOCK_SYMBOLS,
                chart=None,
                error=error_message
            )

        # API Request
        url = f"https://www.alphavantage.co/query?function={function}&symbol={stock_symbol}&apikey={API_KEY}"
        response = requests.get(url)
        data = response.json()

        if "Error Message" in data:
            error_message = "Invalid stock symbol or API error."
            return render_template(
                "index.html",
                symbols=STOCK_SYMBOLS,
                chart=None,
                error=error_message
            )

        # Create chart
        chart_path = create_chart(data, chart_type, stock_symbol, begin_date, end_date)

        if not chart_path:
            error_message = "No data available for the selected date range."
            return render_template(
                "index.html",
                symbols=STOCK_SYMBOLS,
                chart=None,
                error=error_message
            )

    return render_template("index.html", symbols=STOCK_SYMBOLS, chart=chart_path, error=error_message)


if __name__ == "__main__":
    os.makedirs("static", exist_ok=True)
    app.run(host="0.0.0.0")