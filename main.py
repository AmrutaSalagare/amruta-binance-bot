#!/usr/bin/env python3
"""
Binance Futures Trading Bot - Main CLI Interface
A comprehensive trading bot for Binance USDT-M Futures with advanced order types
"""

import sys
import argparse
import os
from src.basic_bot import BasicBot
from src.advanced.oco import OCOOrderBot
from src.advanced.twap import TWAPOrderBot
from src.advanced.grid_strategy import GridOrderBot
from src.advanced.stop_limit import StopLimitOrderBot

def main():
    parser = argparse.ArgumentParser(
        description='Binance Futures Trading Bot - Advanced Order Management',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Market Orders
  python main.py market BTCUSDT BUY 0.01
  
  # Limit Orders
  python main.py limit BTCUSDT SELL 0.01 45000.0
  
  # Stop-Limit Orders
  python main.py stop-limit BTCUSDT SELL 0.01 44000.0 43500.0
  
  # OCO Orders (One-Cancels-the-Other)
  python main.py oco BTCUSDT SELL 0.01 46000.0 44000.0
  
  # TWAP Orders (Time-Weighted Average Price)
  python main.py twap BTCUSDT BUY 0.1 30 --interval 60
  
  # Grid Trading Strategy
  python main.py grid BTCUSDT 45000.0 5 2.0 0.01 --side BOTH
  
Environment Variables Required:
  BINANCE_API_KEY: Your Binance API key
  BINANCE_API_SECRET: Your Binance API secret
        """
    )
    
    # Create subparsers for different order types
    subparsers = parser.add_subparsers(dest='command', help='Order types')
    
    # Market Order
    market_parser = subparsers.add_parser('market', help='Place market order')
    market_parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    market_parser.add_argument('side', choices=['BUY', 'SELL'], help='Order side')
    market_parser.add_argument('quantity', type=float, help='Order quantity')
    
    # Limit Order
    limit_parser = subparsers.add_parser('limit', help='Place limit order')
    limit_parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    limit_parser.add_argument('side', choices=['BUY', 'SELL'], help='Order side')
    limit_parser.add_argument('quantity', type=float, help='Order quantity')
    limit_parser.add_argument('price', type=float, help='Limit price')
    
    # Stop-Limit Order
    stop_parser = subparsers.add_parser('stop-limit', help='Place stop-limit order')
    stop_parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    stop_parser.add_argument('side', choices=['BUY', 'SELL'], help='Order side')
    stop_parser.add_argument('quantity', type=float, help='Order quantity')
    stop_parser.add_argument('stop_price', type=float, help='Stop price (trigger)')
    stop_parser.add_argument('limit_price', type=float, help='Limit price (execution)')
    
    # OCO Order
    oco_parser = subparsers.add_parser('oco', help='Place OCO (One-Cancels-the-Other) order')
    oco_parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    oco_parser.add_argument('side', choices=['BUY', 'SELL'], help='Order side')
    oco_parser.add_argument('quantity', type=float, help='Order quantity')
    oco_parser.add_argument('limit_price', type=float, help='Limit price (take profit)')
    oco_parser.add_argument('stop_price', type=float, help='Stop price (stop loss)')
    oco_parser.add_argument('--stop_limit_price', type=float, help='Stop limit price (optional)')
    
    # TWAP Order
    twap_parser = subparsers.add_parser('twap', help='Place TWAP (Time-Weighted Average Price) order')
    twap_parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    twap_parser.add_argument('side', choices=['BUY', 'SELL'], help='Order side')
    twap_parser.add_argument('quantity', type=float, help='Total order quantity')
    twap_parser.add_argument('duration', type=int, help='Duration in minutes')
    twap_parser.add_argument('--interval', type=int, default=60, help='Interval between orders in seconds')
    
    # Grid Strategy
    grid_parser = subparsers.add_parser('grid', help='Deploy grid trading strategy')
    grid_parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    grid_parser.add_argument('base_price', type=float, help='Base price for grid center')
    grid_parser.add_argument('levels', type=int, help='Number of grid levels (each side)')
    grid_parser.add_argument('spacing', type=float, help='Grid spacing percentage')
    grid_parser.add_argument('quantity', type=float, help='Quantity per grid level')
    grid_parser.add_argument('--side', choices=['BUY', 'SELL', 'BOTH'], default='BOTH', help='Grid side')
    
    # Account Info
    account_parser = subparsers.add_parser('account', help='Get account information')
    
    # Order Status
    status_parser = subparsers.add_parser('status', help='Get order status')
    status_parser.add_argument('symbol', help='Trading symbol')
    status_parser.add_argument('order_id', help='Order ID')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    try:
        # Check for environment variables
        if not os.getenv('BINANCE_API_KEY') or not os.getenv('BINANCE_API_SECRET'):
            print("❌ Error: Please set BINANCE_API_KEY and BINANCE_API_SECRET environment variables")
            print("   You can create a .env file with:")
            print("   BINANCE_API_KEY=your_api_key_here")
            print("   BINANCE_API_SECRET=your_api_secret_here")
            return
        
        # Execute commands
        if args.command == 'market':
            bot = BasicBot()
            _handle_market_order(bot, args)
            
        elif args.command == 'limit':
            bot = BasicBot()
            _handle_limit_order(bot, args)
            
        elif args.command == 'stop-limit':
            bot = StopLimitOrderBot()
            _handle_stop_limit_order(bot, args)
            
        elif args.command == 'oco':
            bot = OCOOrderBot()
            _handle_oco_order(bot, args)
            
        elif args.command == 'twap':
            bot = TWAPOrderBot()
            _handle_twap_order(bot, args)
            
        elif args.command == 'grid':
            bot = GridOrderBot()
            _handle_grid_strategy(bot, args)
            
        elif args.command == 'account':
            bot = BasicBot()
            _handle_account_info(bot)
            
        elif args.command == 'status':
            bot = BasicBot()
            _handle_order_status(bot, args)
            
    except KeyboardInterrupt:
        print("\\n❌ Operation cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        sys.exit(1)

def _handle_market_order(bot, args):
    """Handle market order execution"""
    print(f"📊 Placing MARKET {args.side} order for {args.quantity} {args.symbol}")
    
    # Get current price
    symbol_info = bot.get_symbol_info(args.symbol)
    if symbol_info:
        print(f"💰 Current price: {symbol_info['price']}")
    
    order = bot.place_market_order(args.symbol, args.side, args.quantity)
    if order:
        print("✅ Market order executed successfully!")
        _print_order_details(order)
    else:
        print("❌ Failed to place market order")

def _handle_limit_order(bot, args):
    """Handle limit order execution"""
    print(f"📊 Placing LIMIT {args.side} order for {args.quantity} {args.symbol} at {args.price}")
    
    order = bot.place_limit_order(args.symbol, args.side, args.quantity, args.price)
    if order:
        print("✅ Limit order placed successfully!")
        _print_order_details(order)
    else:
        print("❌ Failed to place limit order")

def _handle_stop_limit_order(bot, args):
    """Handle stop-limit order execution"""
    print(f"📊 Placing STOP-LIMIT {args.side} order")
    print(f"   Quantity: {args.quantity} {args.symbol}")
    print(f"   Stop Price: {args.stop_price}")
    print(f"   Limit Price: {args.limit_price}")
    
    order = bot.place_stop_limit_order(args.symbol, args.side, args.quantity, args.stop_price, args.limit_price)
    if order:
        print("✅ Stop-limit order placed successfully!")
        _print_order_details(order)
    else:
        print("❌ Failed to place stop-limit order")

def _handle_oco_order(bot, args):
    """Handle OCO order execution"""
    print(f"📊 Placing OCO {args.side} order for {args.quantity} {args.symbol}")
    print(f"   Limit Price (Take Profit): {args.limit_price}")
    print(f"   Stop Price (Stop Loss): {args.stop_price}")
    
    result = bot.place_oco_order(args.symbol, args.side, args.quantity, args.limit_price, args.stop_price, args.stop_limit_price)
    if result:
        print("✅ OCO orders placed successfully!")
        print(f"   Limit Order ID: {result['limit_order'].get('orderId')}")
        print(f"   Stop Order ID: {result['stop_order'].get('orderId')}")
    else:
        print("❌ Failed to place OCO orders")

def _handle_twap_order(bot, args):
    """Handle TWAP order execution"""
    print(f"📊 Starting TWAP {args.side} order for {args.quantity} {args.symbol}")
    print(f"   Duration: {args.duration} minutes")
    print(f"   Interval: {args.interval} seconds")
    
    result = bot.place_twap_order(args.symbol, args.side, args.quantity, args.duration, args.interval)
    if result:
        print("✅ TWAP order started successfully!")
        print(f"   TWAP ID: {result['twap_id']}")
        print(f"   Orders to place: {result['total_intervals']}")
        print("   Monitor logs for execution progress...")
    else:
        print("❌ Failed to start TWAP order")

def _handle_grid_strategy(bot, args):
    """Handle grid strategy deployment"""
    print(f"📊 Creating grid strategy for {args.symbol}")
    print(f"   Base Price: {args.base_price}")
    print(f"   Levels: {args.levels}")
    print(f"   Spacing: {args.spacing}%")
    print(f"   Quantity per level: {args.quantity}")
    
    result = bot.create_grid_strategy(args.symbol, args.base_price, args.levels, args.spacing, args.quantity, args.side)
    if result:
        print("✅ Grid strategy created successfully!")
        print(f"   Grid ID: {result['grid_id']}")
        print(f"   Total orders: {result['total_orders']}")
        
        if bot.deploy_grid_strategy(result['grid_id']):
            print("✅ Grid strategy deployed!")
        else:
            print("❌ Failed to deploy grid strategy")
    else:
        print("❌ Failed to create grid strategy")

def _handle_account_info(bot):
    """Handle account information request"""
    print("📊 Fetching account information...")
    account = bot.get_account_info()
    if account:
        print("✅ Account Information:")
        print(f"   Total Wallet Balance: {account.get('totalWalletBalance', 'N/A')} USDT")
        print(f"   Available Balance: {account.get('availableBalance', 'N/A')} USDT")
        print(f"   Total Unrealized PnL: {account.get('totalUnrealizedProfit', 'N/A')} USDT")
        
        positions = account.get('positions', [])
        active_positions = [p for p in positions if float(p.get('positionAmt', 0)) != 0]
        
        if active_positions:
            print("   Active Positions:")
            for pos in active_positions:
                print(f"     {pos['symbol']}: {pos['positionAmt']} @ {pos['entryPrice']}")
    else:
        print("❌ Failed to get account information")

def _handle_order_status(bot, args):
    """Handle order status request"""
    print(f"📊 Checking order status for {args.symbol} - Order ID: {args.order_id}")
    order = bot.get_order_status(args.symbol, args.order_id)
    if order:
        print("✅ Order Status:")
        _print_order_details(order)
    else:
        print("❌ Failed to get order status")

def _print_order_details(order):
    """Print formatted order details"""
    print(f"   Order ID: {order.get('orderId')}")
    print(f"   Symbol: {order.get('symbol')}")
    print(f"   Status: {order.get('status')}")
    print(f"   Side: {order.get('side')}")
    print(f"   Type: {order.get('type')}")
    print(f"   Quantity: {order.get('origQty')}")
    
    if order.get('price'):
        print(f"   Price: {order.get('price')}")
    if order.get('stopPrice'):
        print(f"   Stop Price: {order.get('stopPrice')}")
    if order.get('executedQty'):
        print(f"   Executed Qty: {order.get('executedQty')}")
    if order.get('avgPrice'):
        print(f"   Average Price: {order.get('avgPrice')}")

if __name__ == "__main__":
    main()