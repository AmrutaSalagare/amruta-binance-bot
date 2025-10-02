import sys
import argparse
from src.basic_bot import BasicBot
from binance.exceptions import BinanceAPIException

class StopLimitOrderBot(BasicBot):
    """Bot for Stop-Limit orders"""
    
    def place_stop_limit_order(self, symbol, side, quantity, stop_price, limit_price):
        """
        Place a stop-limit order
        When the stop price is reached, a limit order is triggered at the limit price
        """
        # Validate inputs
        if not all([
            self.validator.validate_symbol(symbol),
            self.validator.validate_side(side),
            self.validator.validate_quantity(quantity),
            self.validator.validate_price(stop_price),
            self.validator.validate_price(limit_price)
        ]):
            return None
        
        try:
            self.logger.log_api_request("POST", "/fapi/v1/order", {
                "symbol": symbol,
                "side": side,
                "type": "STOP",
                "quantity": quantity,
                "price": limit_price,
                "stopPrice": stop_price,
                "timeInForce": "GTC"
            })
            
            order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type='STOP',
                quantity=quantity,
                price=limit_price,
                stopPrice=stop_price,
                timeInForce='GTC'
            )
            
            self.logger.log_api_response(200, f"Stop-limit order placed successfully")
            self.logger.log_order_execution(
                "STOP_LIMIT", symbol, side, quantity, limit_price,
                order_id=order.get('orderId'), 
                status=order.get('status'),
                additional_info=f"Stop Price: {stop_price}"
            )
            
            return order
            
        except BinanceAPIException as e:
            self.logger.log_error("APIError", f"Failed to place stop-limit order: {e.message}")
            return None
        except Exception as e:
            self.logger.log_error("UnexpectedError", f"Unexpected error placing stop-limit order: {str(e)}")
            return None

def main():
    parser = argparse.ArgumentParser(description='Binance Futures Stop-Limit Order Bot')
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', choices=['BUY', 'SELL'], help='Order side')
    parser.add_argument('quantity', type=float, help='Order quantity')
    parser.add_argument('stop_price', type=float, help='Stop price (trigger price)')
    parser.add_argument('limit_price', type=float, help='Limit price (execution price)')
    
    args = parser.parse_args()
    
    try:
        # Initialize bot
        bot = StopLimitOrderBot()
        
        # Get current price for reference
        symbol_info = bot.get_symbol_info(args.symbol)
        if symbol_info:
            current_price = float(symbol_info['price'])
            print(f"Current price for {args.symbol}: {current_price}")
            
            # Validate stop-limit logic
            if args.side.upper() == 'BUY':
                if args.stop_price <= current_price:
                    print("❌ For BUY stop-limit: stop_price should be above current price")
                    return
                print(f"✅ BUY stop-limit: Will trigger when price rises to {args.stop_price}")
                print(f"   Then place limit order at {args.limit_price}")
            else:  # SELL
                if args.stop_price >= current_price:
                    print("❌ For SELL stop-limit: stop_price should be below current price")
                    return
                print(f"✅ SELL stop-limit: Will trigger when price falls to {args.stop_price}")
                print(f"   Then place limit order at {args.limit_price}")
        
        # Place stop-limit order
        print(f"Placing STOP-LIMIT {args.side} order for {args.quantity} {args.symbol}")
        print(f"Stop Price: {args.stop_price}")
        print(f"Limit Price: {args.limit_price}")
        
        order = bot.place_stop_limit_order(
            args.symbol, 
            args.side, 
            args.quantity, 
            args.stop_price, 
            args.limit_price
        )
        
        if order:
            print(f"Stop-limit order placed successfully!")
            print(f"Order ID: {order.get('orderId')}")
            print(f"Status: {order.get('status')}")
            print(f"Symbol: {order.get('symbol')}")
            print(f"Side: {order.get('side')}")
            print(f"Type: {order.get('type')}")
            print(f"Quantity: {order.get('origQty')}")
            print(f"Stop Price: {order.get('stopPrice')}")
            print(f"Limit Price: {order.get('price')}")
            print(f"Time in Force: {order.get('timeInForce')}")
            print()
            print("ℹ️  This order will remain pending until the stop price is reached.")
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