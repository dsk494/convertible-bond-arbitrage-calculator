from flask import Flask, render_template, request, jsonify
from datetime import datetime
import math
import os

# Get the parent directory (project root)
basedir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

app = Flask(__name__, 
            template_folder=os.path.join(basedir, 'templates'),
            static_folder=os.path.join(basedir, 'static'))

def calculate_arbitrage_metrics(bond_price, face_value, conversion_ratio, stock_price, 
                                coupon_rate=0, dividend_yield=0, years_to_maturity=0,
                                risk_free_rate=0):
    """
    Calculate convertible bond arbitrage metrics
    """
    # Basic calculations
    conversion_value = stock_price * conversion_ratio
    conversion_premium = ((bond_price - conversion_value) / conversion_value * 100) if conversion_value > 0 else 0
    parity = (conversion_value / bond_price * 100) if bond_price > 0 else 0
    investment_premium = ((bond_price - face_value) / face_value * 100) if face_value > 0 else 0
    
    # Arbitrage opportunity
    arbitrage_profit = conversion_value - bond_price
    arbitrage_opportunity = arbitrage_profit > 0
    
    # Breakeven stock price (where bond price = conversion value)
    breakeven_stock_price = bond_price / conversion_ratio if conversion_ratio > 0 else 0
    
    # Yield calculations
    annual_coupon = face_value * (coupon_rate / 100) if coupon_rate else 0
    current_yield = (annual_coupon / bond_price * 100) if bond_price > 0 else 0
    yield_advantage = current_yield - dividend_yield
    
    # Delta approximation (sensitivity to stock price changes)
    # Simplified: delta increases as stock price approaches conversion value
    if conversion_value > 0:
        delta = min(1.0, (stock_price / breakeven_stock_price) * 0.8) if breakeven_stock_price > 0 else 0.5
    else:
        delta = 0.1
    
    # Time value (if years to maturity provided)
    time_value = 0
    if years_to_maturity > 0 and risk_free_rate > 0:
        # Simplified time value calculation
        time_value = annual_coupon * years_to_maturity if annual_coupon else 0
    
    # Payback period (years to recover conversion premium through yield advantage)
    payback_period = None
    if yield_advantage > 0 and conversion_premium > 0:
        payback_period = conversion_premium / yield_advantage if yield_advantage > 0 else None
    
    return {
        "conversion_value": round(conversion_value, 2),
        "conversion_premium": round(conversion_premium, 2),
        "parity": round(parity, 2),
        "investment_premium": round(investment_premium, 2),
        "arbitrage_profit": round(arbitrage_profit, 2),
        "arbitrage_opportunity": arbitrage_opportunity,
        "breakeven_stock_price": round(breakeven_stock_price, 2),
        "current_yield": round(current_yield, 2),
        "yield_advantage": round(yield_advantage, 2),
        "delta": round(delta, 3),
        "payback_period": round(payback_period, 2) if payback_period else None,
        "time_value": round(time_value, 2)
    }

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/calculate', methods=['POST'])
def calculate():
    try:
        data = request.get_json()
        
        bond_price = float(data.get('bond_price', 0))
        face_value = float(data.get('face_value', 0))
        conversion_ratio = float(data.get('conversion_ratio', 0))
        stock_price = float(data.get('stock_price', 0))
        coupon_rate = float(data.get('coupon_rate', 0))
        dividend_yield = float(data.get('dividend_yield', 0))
        years_to_maturity = float(data.get('years_to_maturity', 0))
        risk_free_rate = float(data.get('risk_free_rate', 0))
        
        if bond_price <= 0 or face_value <= 0 or conversion_ratio <= 0 or stock_price <= 0:
            return jsonify({"error": "Please provide valid positive values for bond price, face value, conversion ratio, and stock price"}), 400
        
        metrics = calculate_arbitrage_metrics(
            bond_price, face_value, conversion_ratio, stock_price,
            coupon_rate, dividend_yield, years_to_maturity, risk_free_rate
        )
        
        return jsonify(metrics)
    except Exception as e:
        return jsonify({"error": str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True, port=5001)

