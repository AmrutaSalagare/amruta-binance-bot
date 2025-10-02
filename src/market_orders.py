import sys
import argparse
from src.basic_bot import BasicBot

def main():
    parser = argparse.ArgumentParser(description='Binance Futures Market Order Bot')
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', choices=['BUY', 'SELL'], help='Order side')
    parser.add_argument('quantity', type=float, help='Order quantity')
    
    args = parser.parse_args()
    
    try:
        # Initialize bot
        bot = BasicBot()
        
        # Get current price for reference
        symbol_info = bot.get_symbol_info(args.symbol)
        if symbol_info:
            print(f"Current price for {args.symbol}: {symbol_info['price']}")
        
        # Place market order
        print(f"Placing MARKET {args.side} order for {args.quantity} {args.symbol}")
        order = bot.place_market_order(args.symbol, args.side, args.quantity)
        
        if order:
            print(f"Order placed successfully!")
            print(f"Order ID: {order.get('orderId')}")
            print(f"Status: {order.get('status')}")
            print(f"Executed Quantity: {order.get('executedQty')}")
            if 'fills' in order:
                print("Fills:")
                for fill in order['fills']:
                    print(f"  Price: {fill['price']}, Qty: {fill['qty']}")
        else:
            print("Failed to place order. Check logs for details.")
            
    except KeyboardInterrupt:
        print("\\nOperation cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()