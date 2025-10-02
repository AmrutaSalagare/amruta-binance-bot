import sys
import argparse
from src.basic_bot import BasicBot
from binance.exceptions import BinanceAPIException

class OCOOrderBot(BasicBot):
    """Bot for OCO (One-Cancels-the-Other) orders"""
    
    def place_oco_order(self, symbol, side, quantity, price, stop_price, stop_limit_price=None):
        """
        Place an OCO order (One-Cancels-the-Other)
        This combines a limit order with a stop-loss order
        """
        # Validate inputs
        if not all([
            self.validator.validate_symbol(symbol),
            self.validator.validate_side(side),
            self.validator.validate_quantity(quantity),
            self.validator.validate_price(price),
            self.validator.validate_price(stop_price)
        ]):
            return None
        
        if stop_limit_price and not self.validator.validate_price(stop_limit_price):
            return None
        
        try:
            # For futures, we need to create two separate orders and manage them
            # This is a simplified OCO implementation
            
            # First, place the limit order (take profit)
            self.logger.log_api_request("POST", "/fapi/v1/order", {
                "symbol": symbol,
                "side": side,
                "type": "LIMIT",
                "quantity": quantity,
                "price": price,
                "timeInForce": "GTC"
            })
            
            limit_order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type='LIMIT',
                quantity=quantity,
                price=price,
                timeInForce='GTC'
            )
            
            # Then place the stop order (stop loss)
            stop_order_type = 'STOP_MARKET'
            stop_params = {
                "symbol": symbol.upper(),
                "side": side.upper(),
                "type": stop_order_type,
                "quantity": quantity,
                "stopPrice": stop_price
            }
            
            if stop_limit_price:
                stop_order_type = 'STOP'
                stop_params.update({
                    "type": stop_order_type,
                    "price": stop_limit_price,
                    "timeInForce": 'GTC'
                })
            
            self.logger.log_api_request("POST", "/fapi/v1/order", stop_params)
            
            stop_order = self.client.futures_create_order(**stop_params)
            
            self.logger.log_api_response(200, "OCO orders placed successfully")
            self.logger.log_order_execution(
                "OCO", symbol, side, quantity, price,
                additional_info=f"Limit Order ID: {limit_order.get('orderId')}, Stop Order ID: {stop_order.get('orderId')}"
            )
            
            return {
                'limit_order': limit_order,
                'stop_order': stop_order,
                'type': 'OCO'
            }
            
        except BinanceAPIException as e:
            self.logger.log_error("APIError", f"Failed to place OCO order: {e.message}")
            return None
        except Exception as e:
            self.logger.log_error("UnexpectedError", f"Unexpected error placing OCO order: {str(e)}")
            return None

def main():
    parser = argparse.ArgumentParser(description='Binance Futures OCO Order Bot')
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', choices=['BUY', 'SELL'], help='Order side')
    parser.add_argument('quantity', type=float, help='Order quantity')
    parser.add_argument('limit_price', type=float, help='Limit price (take profit)')
    parser.add_argument('stop_price', type=float, help='Stop price (stop loss trigger)')
    parser.add_argument('--stop_limit_price', type=float, help='Stop limit price (optional)')
    
    args = parser.parse_args()
    
    try:
        # Initialize bot
        bot = OCOOrderBot()
        
        # Get current price for reference
        symbol_info = bot.get_symbol_info(args.symbol)
        if symbol_info:
            current_price = float(symbol_info['price'])
            print(f"Current price for {args.symbol}: {current_price}")
            
            # Validate OCO logic
            if args.side.upper() == 'BUY':
                if args.limit_price <= current_price:
                    print("❌ For BUY OCO: limit_price should be above current price (take profit)")
                    return
                if args.stop_price >= current_price:
                    print("❌ For BUY OCO: stop_price should be below current price (stop loss)")
                    return
            else:  # SELL
                if args.limit_price >= current_price:
                    print("❌ For SELL OCO: limit_price should be below current price (take profit)")
                    return
                if args.stop_price <= current_price:
                    print("❌ For SELL OCO: stop_price should be above current price (stop loss)")
                    return
            
            print("✅ OCO order validation passed")
        
        # Place OCO order
        print(f"Placing OCO {args.side} order for {args.quantity} {args.symbol}")
        print(f"Limit Price (Take Profit): {args.limit_price}")
        print(f"Stop Price (Stop Loss): {args.stop_price}")
        if args.stop_limit_price:
            print(f"Stop Limit Price: {args.stop_limit_price}")
        
        oco_result = bot.place_oco_order(
            args.symbol, 
            args.side, 
            args.quantity, 
            args.limit_price, 
            args.stop_price, 
            args.stop_limit_price
        )
        
        if oco_result:
            print(f"OCO orders placed successfully!")
            print(f"Limit Order ID: {oco_result['limit_order'].get('orderId')}")
            print(f"Stop Order ID: {oco_result['stop_order'].get('orderId')}")
            print("⚠️  Note: This is a simplified OCO implementation.")
            print("   You may need to manually cancel the remaining order when one executes.")
        else:
            print("Failed to place OCO orders. Check logs for details.")
            
    except KeyboardInterrupt:
        print("\\nOperation cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()