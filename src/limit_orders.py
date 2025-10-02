import sys
import argparse
from src.basic_bot import BasicBot

def main():
    parser = argparse.ArgumentParser(description='Binance Futures Limit Order Bot')
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', choices=['BUY', 'SELL'], help='Order side')
    parser.add_argument('quantity', type=float, help='Order quantity')
    parser.add_argument('price', type=float, help='Limit price')
    
    args = parser.parse_args()
    
    try:
        # Initialize bot
        bot = BasicBot()
        
        # Get current price for reference
        symbol_info = bot.get_symbol_info(args.symbol)
        if symbol_info:
            current_price = float(symbol_info['price'])
            print(f"Current price for {args.symbol}: {current_price}")
            
            # Provide feedback on limit price
            if args.side.upper() == 'BUY':
                if args.price >= current_price:
                    print("⚠️  BUY limit price is at or above current market price - will execute immediately")
                else:
                    print(f"✅ BUY limit price is {((current_price - args.price) / current_price * 100):.2f}% below market")
            else:  # SELL
                if args.price <= current_price:
                    print("⚠️  SELL limit price is at or below current market price - will execute immediately")
                else:
                    print(f"✅ SELL limit price is {((args.price - current_price) / current_price * 100):.2f}% above market")
        
        # Place limit order
        print(f"Placing LIMIT {args.side} order for {args.quantity} {args.symbol} at {args.price}")
        order = bot.place_limit_order(args.symbol, args.side, args.quantity, args.price)
        
        if order:
            print(f"Order placed successfully!")
            print(f"Order ID: {order.get('orderId')}")
            print(f"Status: {order.get('status')}")
            print(f"Symbol: {order.get('symbol')}")
            print(f"Side: {order.get('side')}")
            print(f"Type: {order.get('type')}")
            print(f"Quantity: {order.get('origQty')}")
            print(f"Price: {order.get('price')}")
            print(f"Time in Force: {order.get('timeInForce')}")
            
            # Check if partially or fully filled
            executed_qty = float(order.get('executedQty', 0))
            if executed_qty > 0:
                print(f"Executed Quantity: {executed_qty}")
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