import re
from decimal import Decimal, InvalidOperation
from src.logger import BotLogger

class InputValidator:
    """Validates user inputs for trading operations"""
    
    def __init__(self, logger: BotLogger):
        self.logger = logger
        
        # Common trading pairs for validation
        self.valid_symbols = [
            'BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'ADAUSDT', 'SOLUSDT',
            'XRPUSDT', 'DOTUSDT', 'DOGEUSDT', 'AVAXUSDT', 'LUNAUSDT',
            'LTCUSDT', 'BCHUSDT', 'LINKUSDT', 'UNIUSDT', 'MATICUSDT'
        ]
    
    def validate_symbol(self, symbol: str) -> bool:
        """Validate trading symbol format"""
        if not symbol or not isinstance(symbol, str):
            self.logger.log_error("ValidationError", "Symbol must be a non-empty string")
            return False
        
        symbol = symbol.upper().strip()
        
        # Check if it matches typical crypto pair pattern
        if not re.match(r'^[A-Z0-9]{3,10}USDT$', symbol):
            self.logger.log_error("ValidationError", f"Invalid symbol format: {symbol}")
            return False
        
        return True
    
    def validate_side(self, side: str) -> bool:
        """Validate order side (BUY/SELL)"""
        if not side or not isinstance(side, str):
            self.logger.log_error("ValidationError", "Side must be a non-empty string")
            return False
        
        side = side.upper().strip()
        if side not in ['BUY', 'SELL']:
            self.logger.log_error("ValidationError", f"Invalid side: {side}. Must be BUY or SELL")
            return False
        
        return True
    
    def validate_quantity(self, quantity: str) -> bool:
        """Validate order quantity"""
        if not quantity:
            self.logger.log_error("ValidationError", "Quantity cannot be empty")
            return False
        
        try:
            qty = Decimal(str(quantity))
            if qty <= 0:
                self.logger.log_error("ValidationError", "Quantity must be greater than 0")
                return False
            
            # Check for reasonable bounds (not too small, not too large)
            if qty < Decimal('0.001'):
                self.logger.log_error("ValidationError", "Quantity too small (minimum 0.001)")
                return False
            
            if qty > Decimal('1000000'):
                self.logger.log_error("ValidationError", "Quantity too large (maximum 1,000,000)")
                return False
            
            return True
            
        except (InvalidOperation, ValueError):
            self.logger.log_error("ValidationError", f"Invalid quantity format: {quantity}")
            return False
    
    def validate_price(self, price: str) -> bool:
        """Validate order price"""
        if not price:
            self.logger.log_error("ValidationError", "Price cannot be empty")
            return False
        
        try:
            price_val = Decimal(str(price))
            if price_val <= 0:
                self.logger.log_error("ValidationError", "Price must be greater than 0")
                return False
            
            return True
            
        except (InvalidOperation, ValueError):
            self.logger.log_error("ValidationError", f"Invalid price format: {price}")
            return False
    
    def validate_order_type(self, order_type: str) -> bool:
        """Validate order type"""
        if not order_type or not isinstance(order_type, str):
            self.logger.log_error("ValidationError", "Order type must be a non-empty string")
            return False
        
        order_type = order_type.upper().strip()
        valid_types = ['MARKET', 'LIMIT', 'STOP_MARKET', 'STOP', 'TAKE_PROFIT_MARKET', 'TAKE_PROFIT']
        
        if order_type not in valid_types:
            self.logger.log_error("ValidationError", f"Invalid order type: {order_type}")
            return False
        
        return True
    
    def validate_percentage(self, percentage: str) -> bool:
        """Validate percentage values (0-100)"""
        if not percentage:
            self.logger.log_error("ValidationError", "Percentage cannot be empty")
            return False
        
        try:
            pct = float(percentage)
            if pct < 0 or pct > 100:
                self.logger.log_error("ValidationError", "Percentage must be between 0 and 100")
                return False
            
            return True
            
        except ValueError:
            self.logger.log_error("ValidationError", f"Invalid percentage format: {percentage}")
            return False