"""
Fyers WebSocket Manager
Handles live market data streaming with support for static and dynamic symbols
"""

from fyers_apiv3.FyersWebsocket import data_ws
from fyers_apiv3.FyersWebsocket import defines
import threading
import json
from datetime import datetime


class FyersWebSocketManager:
    def __init__(self, access_token, parent_gui=None):
        """
        Initialize the WebSocket Manager
        
        Args:
            access_token (str): Fyers access token in format "client_id:access_token"
            parent_gui: Reference to the main GUI window for updates
        """
        self.access_token = access_token
        self.parent_gui = parent_gui
        self.fyers_socket = None
        self.is_connected = False
        
        # Static symbols (always subscribed)
        self.static_symbols = [
            "NSE:NIFTY50-INDEX",
            "NSE:NIFTYBANK-INDEX"
        ]
        
        # Dynamic symbols (from algorithm)
        self.dynamic_symbols = []
        
        # All currently subscribed symbols
        self.subscribed_symbols = []
        
        # Latest data for each symbol
        self.symbol_data = {}
        
        # Lock for thread-safe operations
        self.lock = threading.Lock()
        
    def onmessage(self, message):
        """
        Callback function to handle incoming messages from the WebSocket.
        
        Args:
            message (dict): The received message from the WebSocket
        """
        try:
            # Control messages (auth, subscribe, etc.) - no 'symbol' or 'ltp'
            msg_type = message.get('type', '')
            msg_status = message.get('s', '')
            
            # Subscribe to Nifty 50 and Bank Nifty after auth success
            if msg_type == defines.AUTH_TYPE and msg_status == defines.SUCCESS:
                if self.parent_gui and hasattr(self.parent_gui, 'add_log'):
                    try:
                        self.parent_gui.after(0, lambda: self.parent_gui.add_log("WebSocket authenticated, subscribing to NIFTY50 & BANKNIFTY..."))
                    except RuntimeError:
                        pass
                self.subscribe_symbols(self.static_symbols, is_static=True)
                if self.dynamic_symbols:
                    self.subscribe_symbols(self.dynamic_symbols, is_static=False)
                return
            
            # Subscribe/unsubscribe confirmations - optional log
            if msg_type in (defines.SUBS_TYPE, defines.UNSUBS_TYPE) and msg_status == defines.SUCCESS:
                return
            
            # Only process market data (tick) messages: must have symbol and ltp
            symbol = message.get('symbol', '')
            ltp = message.get('ltp')
            if not symbol or ltp is None:
                return
            
            with self.lock:
                self.symbol_data[symbol] = message
            
            # Update GUI in main thread (thread-safe)
            if self.parent_gui and hasattr(self.parent_gui, 'update_market_data'):
                try:
                    self.parent_gui.after(0, lambda msg=message: self.parent_gui.update_market_data(msg))
                except RuntimeError:
                    # GUI might be closed or main loop not running - skip update
                    pass
                    
        except Exception as e:
            print(f"[WebSocket] Error in onmessage: {e}")
            import traceback
            traceback.print_exc()
            if self.parent_gui and hasattr(self.parent_gui, 'add_log'):
                try:
                    self.parent_gui.after(0, lambda err=str(e): self.parent_gui.add_log(f"WebSocket message error: {err}"))
                except RuntimeError:
                    pass
    
    def onerror(self, message):
        """
        Callback function to handle WebSocket errors.
        
        Args:
            message (dict): The error message
        """
        print(f"WebSocket Error: {message}")
        if self.parent_gui and hasattr(self.parent_gui, 'add_log'):
            try:
                self.parent_gui.after(0, lambda msg=message: self.parent_gui.add_log(f"WebSocket error: {msg}"))
            except RuntimeError:
                pass
    
    def onclose(self, message):
        """
        Callback function to handle WebSocket connection close events.
        """
        print(f"WebSocket Connection closed: {message}")
        self.is_connected = False
        
        if self.parent_gui and hasattr(self.parent_gui, 'add_log'):
            try:
                self.parent_gui.after(0, lambda: self.parent_gui.add_log("WebSocket connection closed"))
            except RuntimeError:
                pass
            
        # Update GUI connection status
        if self.parent_gui and hasattr(self.parent_gui, 'update_websocket_status'):
            try:
                self.parent_gui.after(0, lambda: self.parent_gui.update_websocket_status(False))
            except RuntimeError:
                pass
    
    def onopen(self):
        """
        Callback when WebSocket connection is ready (after connect() delay).
        Subscription is done in onmessage after auth success.
        """
        print("WebSocket connection established")
        self.is_connected = True
        
        if self.parent_gui and hasattr(self.parent_gui, 'add_log'):
            try:
                self.parent_gui.after(0, lambda: self.parent_gui.add_log("✓ WebSocket connected, authenticating..."))
            except RuntimeError:
                pass
        if self.parent_gui and hasattr(self.parent_gui, 'update_websocket_status'):
            try:
                self.parent_gui.after(0, lambda: self.parent_gui.update_websocket_status(True))
            except RuntimeError:
                pass
        
        # Keep the socket running
        self.fyers_socket.keep_running()
    
    def subscribe_symbols(self, symbols, is_static=False):
        """
        Subscribe to a list of symbols
        
        Args:
            symbols (list): List of symbol strings
            is_static (bool): Whether these are static symbols
        """
        if not symbols:
            return
            
        try:
            data_type = "SymbolUpdate"
            self.fyers_socket.subscribe(symbols=symbols, data_type=data_type)
            
            # Update subscribed symbols list
            with self.lock:
                for symbol in symbols:
                    if symbol not in self.subscribed_symbols:
                        self.subscribed_symbols.append(symbol)
            
            symbol_type = "static" if is_static else "dynamic"
            print(f"Subscribed to {symbol_type} symbols: {symbols}")
            
            if self.parent_gui and hasattr(self.parent_gui, 'add_log'):
                count = len(symbols)
                msg = f"Subscribed to {count} {symbol_type} symbol(s)"
                self.parent_gui.after(0, lambda: self.parent_gui.add_log(msg))
                
        except Exception as e:
            print(f"Error subscribing to symbols: {e}")
            if self.parent_gui and hasattr(self.parent_gui, 'add_log'):
                self.parent_gui.after(0, lambda: self.parent_gui.add_log(f"Error subscribing: {str(e)}"))
    
    def unsubscribe_symbols(self, symbols):
        """
        Unsubscribe from a list of symbols
        
        Args:
            symbols (list): List of symbol strings
        """
        if not symbols or not self.is_connected:
            return
            
        try:
            data_type = "SymbolUpdate"
            self.fyers_socket.unsubscribe(symbols=symbols, data_type=data_type)
            
            # Update subscribed symbols list
            with self.lock:
                for symbol in symbols:
                    if symbol in self.subscribed_symbols:
                        self.subscribed_symbols.remove(symbol)
                    if symbol in self.symbol_data:
                        del self.symbol_data[symbol]
            
            print(f"Unsubscribed from symbols: {symbols}")
            
            if self.parent_gui and hasattr(self.parent_gui, 'add_log'):
                count = len(symbols)
                msg = f"Unsubscribed from {count} symbol(s)"
                self.parent_gui.after(0, lambda: self.parent_gui.add_log(msg))
                
        except Exception as e:
            print(f"Error unsubscribing from symbols: {e}")
    
    def add_dynamic_symbols(self, symbols):
        """
        Add new dynamic symbols and subscribe to them
        
        Args:
            symbols (list): List of symbol strings to add
        """
        if not symbols:
            return
            
        new_symbols = []
        with self.lock:
            for symbol in symbols:
                if symbol not in self.dynamic_symbols:
                    self.dynamic_symbols.append(symbol)
                    new_symbols.append(symbol)
        
        # Subscribe to new symbols if connected
        if new_symbols and self.is_connected:
            self.subscribe_symbols(new_symbols, is_static=False)
    
    def remove_dynamic_symbols(self, symbols):
        """
        Remove dynamic symbols and unsubscribe from them
        
        Args:
            symbols (list): List of symbol strings to remove
        """
        if not symbols:
            return
            
        symbols_to_remove = []
        with self.lock:
            for symbol in symbols:
                if symbol in self.dynamic_symbols:
                    self.dynamic_symbols.remove(symbol)
                    symbols_to_remove.append(symbol)
        
        # Unsubscribe from removed symbols if connected
        if symbols_to_remove and self.is_connected:
            self.unsubscribe_symbols(symbols_to_remove)
    
    def clear_dynamic_symbols(self):
        """
        Clear all dynamic symbols and unsubscribe from them
        """
        with self.lock:
            symbols_to_remove = self.dynamic_symbols.copy()
            self.dynamic_symbols = []
        
        if symbols_to_remove and self.is_connected:
            self.unsubscribe_symbols(symbols_to_remove)
    
    def connect(self):
        """
        Establish WebSocket connection
        """
        try:
            # Create FyersDataSocket instance
            self.fyers_socket = data_ws.FyersDataSocket(
                access_token=self.access_token,
                log_path="",
                litemode=False,
                write_to_file=False,
                reconnect=True,
                on_connect=self.onopen,
                on_close=self.onclose,
                on_error=self.onerror,
                on_message=self.onmessage
            )
            
            # Connect in a separate thread to avoid blocking GUI
            connection_thread = threading.Thread(target=self._connect_thread, daemon=True)
            connection_thread.start()
            
            if self.parent_gui and hasattr(self.parent_gui, 'add_log'):
                self.parent_gui.add_log("Connecting to WebSocket...")
                
            return True
            
        except Exception as e:
            print(f"Error connecting to WebSocket: {e}")
            if self.parent_gui and hasattr(self.parent_gui, 'add_log'):
                self.parent_gui.add_log(f"WebSocket connection error: {str(e)}")
            return False
    
    def _connect_thread(self):
        """
        Thread function to establish WebSocket connection
        """
        try:
            self.fyers_socket.connect()
        except Exception as e:
            print(f"WebSocket thread error: {e}")
    
    def disconnect(self):
        """
        Disconnect from WebSocket
        """
        if self.fyers_socket:
            try:
                if hasattr(self.fyers_socket, 'close_connection'):
                    self.fyers_socket.close_connection()
                elif hasattr(self.fyers_socket, 'close'):
                    self.fyers_socket.close()
                self.is_connected = False
                if self.parent_gui and hasattr(self.parent_gui, 'add_log'):
                    self.parent_gui.add_log("WebSocket disconnected")
            except Exception as e:
                print(f"Error disconnecting WebSocket: {e}")
            self.fyers_socket = None
    
    def get_symbol_data(self, symbol):
        """
        Get latest data for a specific symbol
        
        Args:
            symbol (str): Symbol name
            
        Returns:
            dict: Latest data for the symbol or None
        """
        with self.lock:
            return self.symbol_data.get(symbol)
    
    def get_all_data(self):
        """
        Get all symbol data
        
        Returns:
            dict: Dictionary of all symbol data
        """
        with self.lock:
            return self.symbol_data.copy()
    
    def get_nifty_price(self):
        """
        Get current NIFTY50 price
        
        Returns:
            str: Current LTP or "0.00"
        """
        data = self.get_symbol_data("NSE:NIFTY50-INDEX")
        if data:
            return data.get('ltp', '0.00')
        return '0.00'
    
    def get_banknifty_price(self):
        """
        Get current BANKNIFTY price
        
        Returns:
            str: Current LTP or "0.00"
        """
        data = self.get_symbol_data("NSE:NIFTYBANK-INDEX")
        if data:
            return data.get('ltp', '0.00')
        return '0.00'


# Global WebSocket manager instance
_websocket_manager = None


def initialize_websocket(access_token, parent_gui=None):
    """
    Initialize the global WebSocket manager
    
    Args:
        access_token (str): Fyers access token
        parent_gui: Reference to the main GUI window
        
    Returns:
        FyersWebSocketManager: WebSocket manager instance
    """
    global _websocket_manager
    _websocket_manager = FyersWebSocketManager(access_token, parent_gui)
    return _websocket_manager


def get_websocket_manager():
    """
    Get the global WebSocket manager instance
    
    Returns:
        FyersWebSocketManager: WebSocket manager instance or None
    """
    return _websocket_manager


if __name__ == "__main__":
    # Example usage
    print("WebSocket Manager - Example Usage")
    print("=" * 50)
    
    # This would normally come from fyers_tokens.json
    access_token = "CLIENT_ID:ACCESS_TOKEN"
    
    # Create manager
    manager = FyersWebSocketManager(access_token)
    
    # Add some dynamic symbols
    dynamic_symbols = ["NSE:SBIN-EQ", "NSE:RELIANCE-EQ"]
    manager.add_dynamic_symbols(dynamic_symbols)
    
    # Connect
    manager.connect()
    
    print("\nWebSocket manager initialized and connected")
    print(f"Static symbols: {manager.static_symbols}")
    print(f"Dynamic symbols: {manager.dynamic_symbols}")