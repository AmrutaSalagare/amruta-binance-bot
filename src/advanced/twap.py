import sys
import argparse
import time
import threading
from datetime import datetime, timedelta
from src.basic_bot import BasicBot

class TWAPOrderBot(BasicBot):
    """Bot for TWAP (Time-Weighted Average Price) orders"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.active_twap_orders = {}
        self.stop_twap = False
    
    def place_twap_order(self, symbol, side, total_quantity, duration_minutes, interval_seconds=60):
        """
        Place a TWAP order - splits large order into smaller chunks over time
        
        Args:
            symbol: Trading symbol
            side: BUY or SELL
            total_quantity: Total quantity to trade
            duration_minutes: Duration over which to spread the order
            interval_seconds: Time between each sub-order
        """
        # Validate inputs
        if not all([
            self.validator.validate_symbol(symbol),
            self.validator.validate_side(side),
            self.validator.validate_quantity(str(total_quantity))
        ]):
            return None
        
        if duration_minutes <= 0 or interval_seconds <= 0:
            self.logger.log_error("ValidationError", "Duration and interval must be positive")
            return None
        
        # Calculate order parameters
        total_intervals = int(duration_minutes * 60 / interval_seconds)
        quantity_per_order = total_quantity / total_intervals
        
        if quantity_per_order < 0.001:  # Minimum order size check
            self.logger.log_error("ValidationError", f"Order size too small: {quantity_per_order}")
            return None
        
        self.logger.info(f"Starting TWAP order: {total_quantity} {symbol} over {duration_minutes} minutes")
        self.logger.info(f"Will place {total_intervals} orders of {quantity_per_order:.6f} each")
        
        # Start TWAP execution in separate thread
        twap_id = f"{symbol}_{side}_{int(time.time())}"
        self.active_twap_orders[twap_id] = {
            'symbol': symbol,
            'side': side,
            'total_quantity': total_quantity,
            'quantity_per_order': quantity_per_order,
            'total_intervals': total_intervals,
            'interval_seconds': interval_seconds,
            'orders_placed': [],
            'start_time': datetime.now(),
            'status': 'RUNNING'
        }
        
        thread = threading.Thread(
            target=self._execute_twap, 
            args=(twap_id,)
        )
        thread.daemon = True
        thread.start()
        
        return {
            'twap_id': twap_id,
            'total_intervals': total_intervals,
            'quantity_per_order': quantity_per_order,
            'status': 'STARTED'
        }
    
    def _execute_twap(self, twap_id):
        """Execute TWAP order in background"""
        twap_data = self.active_twap_orders[twap_id]
        
        for i in range(twap_data['total_intervals']):
            if self.stop_twap:
                break
            
            try:
                # Place market order for this interval
                order = self.place_market_order(
                    twap_data['symbol'],
                    twap_data['side'],
                    twap_data['quantity_per_order']
                )
                
                if order:
                    twap_data['orders_placed'].append(order)
                    executed_qty = float(order.get('executedQty', 0))
                    
                    self.logger.info(
                        f"TWAP {twap_id} - Order {i+1}/{twap_data['total_intervals']} executed: "
                        f"{executed_qty} at avg price {order.get('avgPrice', 'N/A')}"
                    )
                else:
                    self.logger.error(f"TWAP {twap_id} - Failed to place order {i+1}")
                
                # Wait for next interval (except for last order)
                if i < twap_data['total_intervals'] - 1:
                    time.sleep(twap_data['interval_seconds'])
                    
            except Exception as e:
                self.logger.log_error("TWAPError", f"Error in TWAP execution: {str(e)}")
        
        # Mark TWAP as completed
        twap_data['status'] = 'COMPLETED'
        twap_data['end_time'] = datetime.now()
        
        # Calculate statistics
        total_executed = sum(float(order.get('executedQty', 0)) for order in twap_data['orders_placed'])
        total_cost = 0
        total_qty = 0
        
        for order in twap_data['orders_placed']:
            if 'fills' in order:
                for fill in order['fills']:
                    fill_qty = float(fill['qty'])
                    fill_price = float(fill['price'])
                    total_cost += fill_qty * fill_price
                    total_qty += fill_qty
        
        avg_price = total_cost / total_qty if total_qty > 0 else 0
        
        self.logger.info(
            f"TWAP {twap_id} completed - "
            f"Executed: {total_executed}/{twap_data['total_quantity']}, "
            f"Avg Price: {avg_price:.6f}"
        )
    
    def get_twap_status(self, twap_id):
        """Get status of a TWAP order"""
        return self.active_twap_orders.get(twap_id)
    
    def stop_twap_order(self, twap_id):
        """Stop a running TWAP order"""
        if twap_id in self.active_twap_orders:
            self.active_twap_orders[twap_id]['status'] = 'STOPPED'
            self.logger.info(f"TWAP {twap_id} stopped by user")
            return True
        return False

def main():
    parser = argparse.ArgumentParser(description='Binance Futures TWAP Order Bot')
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', choices=['BUY', 'SELL'], help='Order side')
    parser.add_argument('quantity', type=float, help='Total order quantity')
    parser.add_argument('duration', type=int, help='Duration in minutes')
    parser.add_argument('--interval', type=int, default=60, help='Interval between orders in seconds (default: 60)')
    
    args = parser.parse_args()
    
    try:
        # Initialize bot
        bot = TWAPOrderBot()
        
        # Get current price for reference
        symbol_info = bot.get_symbol_info(args.symbol)
        if symbol_info:
            print(f"Current price for {args.symbol}: {symbol_info['price']}")
        
        # Calculate TWAP parameters
        total_orders = int(args.duration * 60 / args.interval)
        qty_per_order = args.quantity / total_orders
        
        print(f"TWAP Order Summary:")
        print(f"Total Quantity: {args.quantity} {args.symbol}")
        print(f"Duration: {args.duration} minutes")
        print(f"Interval: {args.interval} seconds")
        print(f"Number of orders: {total_orders}")
        print(f"Quantity per order: {qty_per_order:.6f}")
        print()
        
        confirm = input("Proceed with TWAP order? (y/N): ")
        if confirm.lower() != 'y':
            print("TWAP order cancelled")
            return
        
        # Start TWAP order
        result = bot.place_twap_order(args.symbol, args.side, args.quantity, args.duration, args.interval)
        
        if result:
            print(f"TWAP order started successfully!")
            print(f"TWAP ID: {result['twap_id']}")
            print("Monitor the logs for execution details...")
            
            # Keep the main thread alive to monitor progress
            try:
                while True:
                    status = bot.get_twap_status(result['twap_id'])
                    if status and status['status'] in ['COMPLETED', 'STOPPED']:
                        break
                    time.sleep(10)  # Check every 10 seconds
                
                print(f"TWAP order {status['status'].lower()}")
                print(f"Orders placed: {len(status['orders_placed'])}")
                
            except KeyboardInterrupt:
                print("\\nStopping TWAP order...")
                bot.stop_twap_order(result['twap_id'])
                bot.stop_twap = True
        else:
            print("Failed to start TWAP order. Check logs for details.")
            
    except KeyboardInterrupt:
        print("\\nOperation cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()