from binance import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
import os
from dotenv import load_dotenv
from src.logger import BotLogger
from src.validator import InputValidator

# Load environment variables
load_dotenv()

class BasicBot:
    """Core trading bot with basic order functionality"""
    
    def __init__(self, api_key=None, api_secret=None, testnet=True):
        self.logger = BotLogger()
        self.validator = InputValidator(self.logger)
        
        # Use environment variables if not provided
        if not api_key:
            api_key = os.getenv('BINANCE_API_KEY')
        if not api_secret:
            api_secret = os.getenv('BINANCE_API_SECRET')
        
        if not api_key or not api_secret:
            self.logger.log_error("ConfigError", "API credentials not found. Please set BINANCE_API_KEY and BINANCE_API_SECRET environment variables")
            raise ValueError("API credentials required")
        
        try:
            self.client = Client(api_key, api_secret, testnet=testnet)
            self.testnet = testnet
            
            # Test connection
            self.client.ping()
            self.logger.info(f"Successfully connected to Binance {'Testnet' if testnet else 'Mainnet'}")
            
        except Exception as e:
            self.logger.log_error("ConnectionError", f"Failed to connect to Binance: {str(e)}")
            raise
    
    def get_account_info(self):
        """Get account information"""
        try:
            self.logger.log_api_request("GET", "/fapi/v2/account")
            account_info = self.client.futures_account()
            self.logger.log_api_response(200, "Account info retrieved successfully")
            return account_info
        except BinanceAPIException as e:
            self.logger.log_error("APIError", f"Failed to get account info: {e.message}")
            return None
        except Exception as e:
            self.logger.log_error("UnexpectedError", f"Unexpected error getting account info: {str(e)}")
            return None
    
    def get_symbol_info(self, symbol):
        """Get symbol information and price"""
        try:
            self.logger.log_api_request("GET", "/fapi/v1/ticker/price", {"symbol": symbol})
            price_info = self.client.futures_symbol_ticker(symbol=symbol)
            
            self.logger.log_api_request("GET", "/fapi/v1/exchangeInfo", {"symbol": symbol})
            exchange_info = self.client.futures_exchange_info()
            
            symbol_info = None
            for s in exchange_info['symbols']:
                if s['symbol'] == symbol:
                    symbol_info = s
                    break
            
            result = {
                'price': price_info['price'],
                'symbol_info': symbol_info
            }
            
            self.logger.log_api_response(200, f"Symbol info retrieved for {symbol}")
            return result
            
        except BinanceAPIException as e:
            self.logger.log_error("APIError", f"Failed to get symbol info for {symbol}: {e.message}")
            return None
        except Exception as e:
            self.logger.log_error("UnexpectedError", f"Unexpected error getting symbol info: {str(e)}")
            return None
    
    def place_market_order(self, symbol, side, quantity):
        """Place a market order"""
        # Validate inputs
        if not all([
            self.validator.validate_symbol(symbol),
            self.validator.validate_side(side),
            self.validator.validate_quantity(quantity)
        ]):
            return None
        
        try:
            self.logger.log_api_request("POST", "/fapi/v1/order", {
                "symbol": symbol,
                "side": side,
                "type": "MARKET",
                "quantity": quantity
            })
            
            order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type='MARKET',
                quantity=quantity
            )
            
            self.logger.log_api_response(200, f"Market order placed successfully")
            self.logger.log_order_execution(
                "MARKET", symbol, side, quantity, 
                order_id=order.get('orderId'), 
                status=order.get('status')
            )
            
            return order
            
        except BinanceAPIException as e:
            self.logger.log_error("APIError", f"Failed to place market order: {e.message}")
            return None
        except Exception as e:
            self.logger.log_error("UnexpectedError", f"Unexpected error placing market order: {str(e)}")
            return None
    
    def place_limit_order(self, symbol, side, quantity, price):
        """Place a limit order"""
        # Validate inputs
        if not all([
            self.validator.validate_symbol(symbol),
            self.validator.validate_side(side),
            self.validator.validate_quantity(quantity),
            self.validator.validate_price(price)
        ]):
            return None
        
        try:
            self.logger.log_api_request("POST", "/fapi/v1/order", {
                "symbol": symbol,
                "side": side,
                "type": "LIMIT",
                "quantity": quantity,
                "price": price,
                "timeInForce": "GTC"
            })
            
            order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type='LIMIT',
                quantity=quantity,
                price=price,
                timeInForce='GTC'
            )
            
            self.logger.log_api_response(200, f"Limit order placed successfully")
            self.logger.log_order_execution(
                "LIMIT", symbol, side, quantity, price,
                order_id=order.get('orderId'), 
                status=order.get('status')
            )
            
            return order
            
        except BinanceAPIException as e:
            self.logger.log_error("APIError", f"Failed to place limit order: {e.message}")
            return None
        except Exception as e:
            self.logger.log_error("UnexpectedError", f"Unexpected error placing limit order: {str(e)}")
            return None
    
    def get_order_status(self, symbol, order_id):
        """Get order status"""
        try:
            self.logger.log_api_request("GET", "/fapi/v1/order", {
                "symbol": symbol,
                "orderId": order_id
            })
            
            order = self.client.futures_get_order(symbol=symbol, orderId=order_id)
            self.logger.log_api_response(200, f"Order status retrieved for {order_id}")
            return order
            
        except BinanceAPIException as e:
            self.logger.log_error("APIError", f"Failed to get order status: {e.message}")
            return None
        except Exception as e:
            self.logger.log_error("UnexpectedError", f"Unexpected error getting order status: {str(e)}")
            return None
    
    def cancel_order(self, symbol, order_id):
        """Cancel an order"""
        try:
            self.logger.log_api_request("DELETE", "/fapi/v1/order", {
                "symbol": symbol,
                "orderId": order_id
            })
            
            result = self.client.futures_cancel_order(symbol=symbol, orderId=order_id)
            self.logger.log_api_response(200, f"Order {order_id} cancelled successfully")
            return result
            
        except BinanceAPIException as e:
            self.logger.log_error("APIError", f"Failed to cancel order: {e.message}")
            return None
        except Exception as e:
            self.logger.log_error("UnexpectedError", f"Unexpected error cancelling order: {str(e)}")
            return None