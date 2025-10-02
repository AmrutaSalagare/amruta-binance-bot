import sys
import argparse
import time
import threading
from src.basic_bot import BasicBot

class GridOrderBot(BasicBot):
    """Bot for Grid Trading Strategy"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.active_grids = {}
        self.stop_grid = False
    
    def create_grid_strategy(self, symbol, base_price, grid_levels, grid_spacing_percent, 
                           quantity_per_level, side='BOTH'):
        """
        Create a grid trading strategy
        
        Args:
            symbol: Trading symbol
            base_price: Center price for the grid
            grid_levels: Number of levels above and below base price
            grid_spacing_percent: Percentage spacing between grid levels
            quantity_per_level: Quantity for each grid level
            side: 'BUY', 'SELL', or 'BOTH'
        """
        # Validate inputs
        if not all([
            self.validator.validate_symbol(symbol),
            self.validator.validate_price(str(base_price)),
            self.validator.validate_quantity(str(quantity_per_level))
        ]):
            return None
        
        if grid_levels <= 0 or grid_spacing_percent <= 0:
            self.logger.log_error("ValidationError", "Grid levels and spacing must be positive")
            return None
        
        if side not in ['BUY', 'SELL', 'BOTH']:
            self.logger.log_error("ValidationError", "Side must be BUY, SELL, or BOTH")
            return None
        
        # Calculate grid prices
        grid_prices = []
        spacing = grid_spacing_percent / 100
        
        # Create buy levels (below base price)
        if side in ['BUY', 'BOTH']:
            for i in range(1, grid_levels + 1):
                buy_price = base_price * (1 - spacing * i)
                grid_prices.append({
                    'price': buy_price,
                    'side': 'BUY',
                    'level': -i,
                    'quantity': quantity_per_level
                })
        
        # Create sell levels (above base price)
        if side in ['SELL', 'BOTH']:
            for i in range(1, grid_levels + 1):
                sell_price = base_price * (1 + spacing * i)
                grid_prices.append({
                    'price': sell_price,
                    'side': 'SELL',
                    'level': i,
                    'quantity': quantity_per_level
                })
        
        grid_id = f"{symbol}_GRID_{int(time.time())}"
        
        self.active_grids[grid_id] = {
            'symbol': symbol,
            'base_price': base_price,
            'grid_levels': grid_levels,
            'grid_spacing_percent': grid_spacing_percent,
            'quantity_per_level': quantity_per_level,
            'side': side,
            'grid_prices': grid_prices,
            'active_orders': {},
            'executed_orders': [],
            'status': 'CREATED'
        }
        
        self.logger.info(f"Grid strategy created: {grid_id}")
        self.logger.info(f"Base price: {base_price}, Levels: {grid_levels}, Spacing: {grid_spacing_percent}%")
        
        return {
            'grid_id': grid_id,
            'grid_prices': grid_prices,
            'total_orders': len(grid_prices)
        }
    
    def deploy_grid_strategy(self, grid_id):
        """Deploy the grid strategy by placing all limit orders"""
        if grid_id not in self.active_grids:
            self.logger.log_error("GridError", f"Grid {grid_id} not found")
            return False
        
        grid = self.active_grids[grid_id]
        
        self.logger.info(f"Deploying grid strategy {grid_id}")
        
        for grid_level in grid['grid_prices']:
            try:
                order = self.place_limit_order(
                    grid['symbol'],
                    grid_level['side'],
                    grid_level['quantity'],
                    grid_level['price']
                )
                
                if order:
                    order_id = order.get('orderId')
                    grid['active_orders'][order_id] = {
                        'order': order,
                        'grid_level': grid_level,
                        'status': 'PLACED'
                    }
                    
                    self.logger.info(
                        f"Grid order placed - Level {grid_level['level']}: "
                        f"{grid_level['side']} {grid_level['quantity']} at {grid_level['price']}"
                    )
                else:
                    self.logger.error(f"Failed to place grid order at level {grid_level['level']}")
                    
            except Exception as e:
                self.logger.log_error("GridError", f"Error placing grid order: {str(e)}")
        
        grid['status'] = 'DEPLOYED'
        
        # Start monitoring thread
        monitor_thread = threading.Thread(target=self._monitor_grid, args=(grid_id,))
        monitor_thread.daemon = True
        monitor_thread.start()
        
        return True
    
    def _monitor_grid(self, grid_id):
        """Monitor grid orders and replace executed ones"""
        grid = self.active_grids[grid_id]
        
        while not self.stop_grid and grid['status'] == 'DEPLOYED':
            try:
                # Check status of active orders
                orders_to_remove = []
                
                for order_id, order_info in grid['active_orders'].items():
                    order_status = self.get_order_status(grid['symbol'], order_id)
                    
                    if order_status and order_status.get('status') == 'FILLED':
                        # Order was executed
                        executed_order = order_info.copy()
                        executed_order['execution_time'] = time.time()
                        grid['executed_orders'].append(executed_order)
                        orders_to_remove.append(order_id)
                        
                        self.logger.info(
                            f"Grid order executed - Level {executed_order['grid_level']['level']}: "
                            f"{executed_order['grid_level']['side']} at {executed_order['grid_level']['price']}"
                        )
                        
                        # For a full grid strategy, you would place a counter-order here
                        # This is simplified for demonstration
                
                # Remove executed orders from active list
                for order_id in orders_to_remove:
                    del grid['active_orders'][order_id]
                
                time.sleep(30)  # Check every 30 seconds
                
            except Exception as e:
                self.logger.log_error("GridMonitorError", f"Error monitoring grid: {str(e)}")
                time.sleep(60)  # Wait longer on error
    
    def stop_grid_strategy(self, grid_id):
        """Stop grid strategy and cancel all active orders"""
        if grid_id not in self.active_grids:
            return False
        
        grid = self.active_grids[grid_id]
        
        self.logger.info(f"Stopping grid strategy {grid_id}")
        
        # Cancel all active orders
        for order_id in list(grid['active_orders'].keys()):
            try:
                result = self.cancel_order(grid['symbol'], order_id)
                if result:
                    self.logger.info(f"Cancelled grid order {order_id}")
            except Exception as e:
                self.logger.log_error("GridError", f"Error cancelling order {order_id}: {str(e)}")
        
        grid['status'] = 'STOPPED'
        return True
    
    def get_grid_status(self, grid_id):
        """Get grid strategy status"""
        return self.active_grids.get(grid_id)

def main():
    parser = argparse.ArgumentParser(description='Binance Futures Grid Trading Bot')
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('base_price', type=float, help='Base price for grid center')
    parser.add_argument('levels', type=int, help='Number of grid levels (each side)')
    parser.add_argument('spacing', type=float, help='Grid spacing percentage')
    parser.add_argument('quantity', type=float, help='Quantity per grid level')
    parser.add_argument('--side', choices=['BUY', 'SELL', 'BOTH'], default='BOTH', 
                       help='Grid side (default: BOTH)')
    
    args = parser.parse_args()
    
    try:
        # Initialize bot
        bot = GridOrderBot()
        
        # Get current price for reference
        symbol_info = bot.get_symbol_info(args.symbol)
        if symbol_info:
            current_price = float(symbol_info['price'])
            print(f"Current price for {args.symbol}: {current_price}")
            
            price_diff = abs(current_price - args.base_price) / current_price * 100
            if price_diff > 5:  # More than 5% difference
                print(f"⚠️  Base price differs from current price by {price_diff:.2f}%")
        
        # Calculate grid parameters
        total_levels = args.levels if args.side != 'BOTH' else args.levels * 2
        total_quantity = total_levels * args.quantity
        price_range = args.base_price * (args.spacing / 100) * args.levels
        
        print(f"Grid Trading Strategy Summary:")
        print(f"Symbol: {args.symbol}")
        print(f"Base Price: {args.base_price}")
        print(f"Grid Levels: {args.levels} ({'each side' if args.side == 'BOTH' else args.side + ' side only'})")
        print(f"Grid Spacing: {args.spacing}%")
        print(f"Quantity per Level: {args.quantity}")
        print(f"Total Orders: {total_levels}")
        print(f"Total Quantity: {total_quantity}")
        print(f"Price Range: ±{price_range:.2f}")
        print()
        
        confirm = input("Deploy grid strategy? (y/N): ")
        if confirm.lower() != 'y':
            print("Grid strategy cancelled")
            return
        
        # Create and deploy grid strategy
        result = bot.create_grid_strategy(
            args.symbol, args.base_price, args.levels, 
            args.spacing, args.quantity, args.side
        )
        
        if result:
            print(f"Grid strategy created successfully!")
            print(f"Grid ID: {result['grid_id']}")
            print(f"Total orders to place: {result['total_orders']}")
            
            # Deploy the strategy
            if bot.deploy_grid_strategy(result['grid_id']):
                print("Grid strategy deployed successfully!")
                print("Monitor the logs for execution details...")
                
                # Keep running until interrupted
                try:
                    while True:
                        status = bot.get_grid_status(result['grid_id'])
                        if status:
                            active_count = len(status['active_orders'])
                            executed_count = len(status['executed_orders'])
                            print(f"\\rActive orders: {active_count}, Executed: {executed_count}", end='', flush=True)
                        time.sleep(10)
                        
                except KeyboardInterrupt:
                    print("\\nStopping grid strategy...")
                    bot.stop_grid_strategy(result['grid_id'])
                    bot.stop_grid = True
            else:
                print("Failed to deploy grid strategy")
        else:
            print("Failed to create grid strategy. Check logs for details.")
            
    except KeyboardInterrupt:
        print("\\nOperation cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()