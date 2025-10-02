import logging
import sys
from datetime import datetime
import os

class BotLogger:
    """Centralized logging system for the trading bot"""
    
    def __init__(self, log_file="bot.log", level=logging.INFO):
        self.log_file = log_file
        self.logger = logging.getLogger("TradingBot")
        self.logger.setLevel(level)
        
        # Clear existing handlers
        if self.logger.handlers:
            self.logger.handlers.clear()
        
        # Create formatters
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_formatter = logging.Formatter(
            '%(levelname)s - %(message)s'
        )
        
        # File handler
        file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
        file_handler.setLevel(level)
        file_handler.setFormatter(file_formatter)
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(console_formatter)
        
        # Add handlers
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def info(self, message):
        self.logger.info(message)
    
    def error(self, message):
        self.logger.error(message)
    
    def warning(self, message):
        self.logger.warning(message)
    
    def debug(self, message):
        self.logger.debug(message)
    
    def log_api_request(self, method, endpoint, params=None):
        """Log API request details"""
        msg = f"API Request - Method: {method}, Endpoint: {endpoint}"
        if params:
            msg += f", Params: {params}"
        self.info(msg)
    
    def log_api_response(self, status_code, response_data):
        """Log API response details"""
        msg = f"API Response - Status: {status_code}, Data: {str(response_data)[:200]}..."
        self.info(msg)
    
    def log_error(self, error_type, error_message, additional_info=None):
        """Log structured error information"""
        msg = f"ERROR - {error_type}: {error_message}"
        if additional_info:
            msg += f" | Additional Info: {additional_info}"
        self.error(msg)
    
    def log_order_execution(self, order_type, symbol, side, quantity, price=None, order_id=None, status=None):
        """Log order execution details"""
        msg = f"ORDER EXECUTION - Type: {order_type}, Symbol: {symbol}, Side: {side}, Quantity: {quantity}"
        if price:
            msg += f", Price: {price}"
        if order_id:
            msg += f", Order ID: {order_id}"
        if status:
            msg += f", Status: {status}"
        self.info(msg)