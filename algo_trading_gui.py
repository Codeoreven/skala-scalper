"""
Algorithmic Trading System GUI
Built with tkinter and customtkinter
"""

import customtkinter as ctk
from tkinter import ttk
import tkinter as tk
from datetime import datetime
from settings_window import SettingsWindow, load_broker_settings, has_broker_settings

# Set appearance mode and color theme
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class AlgoTradingGUI(ctk.CTk):
    def __init__(self, logged_in_user="admin"):
        super().__init__()
        
        # Store logged in user
        self.logged_in_user = logged_in_user
        
        # WebSocket manager
        self.websocket_manager = None
        
        # Window configuration
        self.title("AlgoTrading Platform")
        self.geometry("1400x800")
        
        # Variables
        self.nifty50_var = tk.StringVar(value="0.00")
        self.banknifty_var = tk.StringVar(value="0.00")
        self.overall_pnl_var = tk.StringVar(value="0.00")
        self.paper_trading_var = tk.BooleanVar(value=True)
        self.full_continuous_var = tk.BooleanVar(value=False)
        self.status_var = tk.StringVar(value="Stopped")
        
        # Create main layout
        self.create_header()
        self.create_main_content()
        self.create_footer()
        
    def create_header(self):
        """Create top header with title and controls"""
        header_frame = ctk.CTkFrame(self, fg_color="#f0f0f0", corner_radius=0)
        header_frame.pack(fill="x", padx=0, pady=0)
        
        # Title
        title_label = ctk.CTkLabel(
            header_frame,
            text="Algorithmic Trading System",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#1f1f1f"
        )
        title_label.pack(side="left", padx=20, pady=15)
        
        # Right side controls
        right_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        right_frame.pack(side="right", padx=20, pady=10)
        
        # Full / Continuous toggle (off = gray, on = green)
        self.full_mode_switch = ctk.CTkSwitch(
            right_frame,
            text="Full",
            variable=self.full_continuous_var,
            onvalue=True,
            offvalue=False,
            font=ctk.CTkFont(size=12),
            fg_color="#cccccc",        # track color (off)
            progress_color="#28a745"   # track color when on (green)
        )
        self.full_mode_switch.pack(side="left", padx=10)
        
        # Paper Trading Checkbox
        paper_trading_check = ctk.CTkCheckBox(
            right_frame,
            text="Paper Trading",
            variable=self.paper_trading_var,
            font=ctk.CTkFont(size=12)
        )
        paper_trading_check.pack(side="left", padx=10)
        
        # Settings Button
        self.settings_btn = ctk.CTkButton(
            right_frame,
            text="⚙️ Settings",
            width=100,
            command=self.open_settings,
            fg_color="#6c757d",
            hover_color="#5a6268"
        )
        self.settings_btn.pack(side="left", padx=5)
        
        # Connect Button
        self.connect_btn = ctk.CTkButton(
            right_frame,
            text="Connect",
            width=100,
            command=self.toggle_connection,
            fg_color="#1f6aa5",
            hover_color="#1557a0"
        )
        self.connect_btn.pack(side="left", padx=5)
        
        # Status Label
        status_label = ctk.CTkLabel(
            right_frame,
            text="Status: Stopped",
            textvariable=self.status_var,
            font=ctk.CTkFont(size=12),
            text_color="#666666"
        )
        status_label.pack(side="left", padx=10)
        
    def create_main_content(self):
        """Create main content area"""
        content_frame = ctk.CTkFrame(self, fg_color="#ffffff")
        content_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Create two main sections
        left_panel = ctk.CTkFrame(content_frame, width=190, fg_color="#f5f5f5")
        left_panel.pack(side="left", fill="y", padx=0, pady=0)
        left_panel.pack_propagate(False)
        
        right_panel = ctk.CTkFrame(content_frame, fg_color="#ffffff")
        right_panel.pack(side="left", fill="both", expand=True, padx=0, pady=0)
        
        # Left Panel - Algorithm Parameters
        self.create_left_panel(left_panel)
        
        # Right Panel - Current Positions and Logs
        self.create_right_panel(right_panel)
        
    def create_left_panel(self, parent):
        """Create left panel with algorithm parameters"""
        # Title
        title = ctk.CTkLabel(
            parent,
            text="Algorithm Parameters",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#1f1f1f"
        )
        title.pack(pady=(15, 10), padx=10)
        
        # Index Selector
        self.create_param_field(parent, "Index Selector")
        self.index_selector = ctk.CTkComboBox(
            parent,
            values=["BANKNIFTY", "NIFTY50", "FINNIFTY"],
            width=160
        )
        self.index_selector.pack(pady=(0, 10), padx=15)
        self.index_selector.set("BANKNIFTY")
        
        # Strike Selector
        self.create_param_field(parent, "Strike Selector")
        strike_frame = ctk.CTkFrame(parent, fg_color="transparent")
        strike_frame.pack(pady=(0, 10), padx=15, fill="x")
        
        self.strike_entry = ctk.CTkEntry(strike_frame, width=120)
        self.strike_entry.pack(side="left", expand=True, fill="x")
        self.strike_entry.insert(0, "1")
        
        refresh_btn = ctk.CTkButton(
            strike_frame,
            text="↻",
            width=30,
            command=self.refresh_strike
        )
        refresh_btn.pack(side="left", padx=(5, 0))
        
        # Quantity in Lots
        self.create_param_field(parent, "Quantity in Lots")
        self.quantity_entry = ctk.CTkEntry(parent, width=160)
        self.quantity_entry.pack(pady=(0, 10), padx=15)
        self.quantity_entry.insert(0, "1")
        
        # Max Profit
        self.create_param_field(parent, "Max Profit (₹)")
        self.max_profit_entry = ctk.CTkEntry(parent, width=160)
        self.max_profit_entry.pack(pady=(0, 10), padx=15)
        self.max_profit_entry.insert(0, "100000")
        
        # Max Loss
        self.create_param_field(parent, "Max Loss (₹)")
        self.max_loss_entry = ctk.CTkEntry(parent, width=160)
        self.max_loss_entry.pack(pady=(0, 10), padx=15)
        self.max_loss_entry.insert(0, "50000")
        
        # Buttons
        button_frame = ctk.CTkFrame(parent, fg_color="transparent")
        button_frame.pack(pady=10, padx=15, fill="x")
        
        save_btn = ctk.CTkButton(
            button_frame,
            text="Save",
            width=75,
            command=self.save_parameters,
            fg_color="#1f6aa5"
        )
        save_btn.pack(side="left", expand=True, padx=(0, 5))
        
        load_btn = ctk.CTkButton(
            button_frame,
            text="Load",
            width=75,
            command=self.load_parameters,
            fg_color="#28a745"
        )
        load_btn.pack(side="left", expand=True, padx=(5, 0))
        
        # Control Buttons
        control_frame = ctk.CTkFrame(parent, fg_color="transparent")
        control_frame.pack(pady=10, padx=15, fill="x")
        
        self.start_btn = ctk.CTkButton(
            control_frame,
            text="Start",
            width=50,
            command=self.start_trading,
            fg_color="#28a745"
        )
        self.start_btn.pack(side="left", expand=True, padx=(0, 2))
        
        self.stop_btn = ctk.CTkButton(
            control_frame,
            text="Stop",
            width=50,
            command=self.stop_trading,
            fg_color="#dc3545",
            state="disabled"
        )
        self.stop_btn.pack(side="left", expand=True, padx=2)
        
        self.restart_btn = ctk.CTkButton(
            control_frame,
            text="Restart",
            width=50,
            command=self.restart_trading,
            fg_color="#ffc107"
        )
        self.restart_btn.pack(side="left", expand=True, padx=(2, 0))
        
        # Exit All Positions Button
        exit_btn = ctk.CTkButton(
            parent,
            text="Exit All Positions",
            width=160,
            command=self.exit_all_positions,
            fg_color="#dc3545",
            hover_color="#c82333"
        )
        exit_btn.pack(pady=10, padx=15)
        
    def create_param_field(self, parent, label_text):
        """Create a parameter field label"""
        label = ctk.CTkLabel(
            parent,
            text=label_text,
            font=ctk.CTkFont(size=11),
            text_color="#555555",
            anchor="w"
        )
        label.pack(pady=(5, 2), padx=15, fill="x")
        
    def create_right_panel(self, parent):
        """Create right panel with positions table and logs"""
        # Top section - Index values and PnL
        top_bar = ctk.CTkFrame(parent, fg_color="#f8f9fa", height=50)
        top_bar.pack(fill="x", padx=0, pady=0)
        top_bar.pack_propagate(False)
        
        # NIFTY50
        nifty_label = ctk.CTkLabel(
            top_bar,
            text="NIFTY50:",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#333333"
        )
        nifty_label.pack(side="left", padx=(20, 5), pady=15)
        
        nifty_value = ctk.CTkLabel(
            top_bar,
            textvariable=self.nifty50_var,
            font=ctk.CTkFont(size=12),
            text_color="#333333"
        )
        nifty_value.pack(side="left", padx=(0, 30))
        
        # BANKNIFTY
        bank_label = ctk.CTkLabel(
            top_bar,
            text="BANKNIFTY:",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#333333"
        )
        bank_label.pack(side="left", padx=(0, 5))
        
        bank_value = ctk.CTkLabel(
            top_bar,
            textvariable=self.banknifty_var,
            font=ctk.CTkFont(size=12),
            text_color="#333333"
        )
        bank_value.pack(side="left", padx=(0, 30))
        
        # Overall PnL
        pnl_label = ctk.CTkLabel(
            top_bar,
            text="Overall PnL:",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#333333"
        )
        pnl_label.pack(side="right", padx=(0, 10), pady=15)
        
        pnl_value = ctk.CTkLabel(
            top_bar,
            textvariable=self.overall_pnl_var,
            font=ctk.CTkFont(size=12),
            text_color="#333333"
        )
        pnl_value.pack(side="right", padx=(0, 5))
        
        # Current Positions Section
        positions_frame = ctk.CTkFrame(parent, fg_color="#ffffff")
        positions_frame.pack(fill="both", expand=True, padx=10, pady=(10, 5))
        
        # Positions Header
        positions_header = ctk.CTkFrame(positions_frame, fg_color="#1f6aa5", height=40)
        positions_header.pack(fill="x", padx=0, pady=0)
        positions_header.pack_propagate(False)
        
        positions_title = ctk.CTkLabel(
            positions_header,
            text="Current Positions",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#ffffff"
        )
        positions_title.pack(side="left", padx=15, pady=10)
        
        # Create Treeview for positions
        tree_frame = ctk.CTkFrame(positions_frame, fg_color="#ffffff")
        tree_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical")
        v_scrollbar.pack(side="right", fill="y")
        
        h_scrollbar = ttk.Scrollbar(tree_frame, orient="horizontal")
        h_scrollbar.pack(side="bottom", fill="x")
        
        # Treeview
        columns = ("Symbol", "Strike", "Type", "Quantity", "Entry Price", 
                  "Current Price", "Capital Used", "P&L", "Status", "High", "Low")
        
        self.positions_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            yscrollcommand=v_scrollbar.set,
            xscrollcommand=h_scrollbar.set,
            height=10
        )
        
        v_scrollbar.config(command=self.positions_tree.yview)
        h_scrollbar.config(command=self.positions_tree.xview)
        
        # Configure columns
        column_widths = {
            "Symbol": 100,
            "Strike": 80,
            "Type": 60,
            "Quantity": 80,
            "Entry Price": 100,
            "Current Price": 100,
            "Capital Used": 100,
            "P&L": 80,
            "Status": 80,
            "High": 80,
            "Low": 80
        }
        
        for col in columns:
            self.positions_tree.heading(col, text=col)
            self.positions_tree.column(col, width=column_widths.get(col, 100), anchor="center")
        
        self.positions_tree.pack(fill="both", expand=True)
        
        # Add "No content in table" placeholder
        self.add_placeholder_row()
        
        # Notifications and Logs Section
        logs_frame = ctk.CTkFrame(parent, fg_color="#2c3e50", height=150)
        logs_frame.pack(fill="x", padx=10, pady=(5, 10))
        logs_frame.pack_propagate(False)
        
        # Logs Header
        logs_header_frame = ctk.CTkFrame(logs_frame, fg_color="#2c3e50")
        logs_header_frame.pack(fill="x", padx=10, pady=(10, 5))
        
        logs_title = ctk.CTkLabel(
            logs_header_frame,
            text="Notifications and Logs",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#ffffff"
        )
        logs_title.pack(side="left")
        
        clear_btn = ctk.CTkButton(
            logs_header_frame,
            text="Clear",
            width=60,
            height=25,
            command=self.clear_logs,
            fg_color="#e74c3c",
            hover_color="#c0392b"
        )
        clear_btn.pack(side="right")
        
        # Logs Text Area
        self.logs_text = tk.Text(
            logs_frame,
            height=5,
            bg="#34495e",
            fg="#ecf0f1",
            font=("Courier", 9),
            wrap="word",
            state="normal"
        )
        self.logs_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Add initial logs
        self.add_log("Configuration loaded from file")
        self.add_log("Broker connection: Disconnected")
        self.add_log("Broker connection: Disconnected")
        
    def create_footer(self):
        """Create footer status bar"""
        footer = ctk.CTkFrame(self, fg_color="#2c3e50", height=30, corner_radius=0)
        footer.pack(fill="x", side="bottom", padx=0, pady=0)
        footer.pack_propagate(False)
        
        status_text = ctk.CTkLabel(
            footer,
            text="Broker Status: Disconnected    Connection:",
            font=ctk.CTkFont(size=10),
            text_color="#ffffff"
        )
        status_text.pack(side="left", padx=10)
        
        # Connection indicator (red dot)
        self.connection_indicator = ctk.CTkLabel(
            footer,
            text="●",
            font=ctk.CTkFont(size=12),
            text_color="#e74c3c"
        )
        self.connection_indicator.pack(side="left", padx=5)
        
        # Time
        time_label = ctk.CTkLabel(
            footer,
            text=datetime.now().strftime("%H:%M:%S"),
            font=ctk.CTkFont(size=10),
            text_color="#ffffff"
        )
        time_label.pack(side="right", padx=10)
        
        # Update time every second
        self.update_time(time_label)
        
    def update_time(self, label):
        """Update time label"""
        label.configure(text=datetime.now().strftime("%H:%M:%S"))
        self.after(1000, lambda: self.update_time(label))
        
    def add_placeholder_row(self):
        """Add placeholder row when table is empty"""
        self.positions_tree.insert("", "end", values=("", "", "", "", "", "", "No content in table", "", "", "", ""))
        
    def add_log(self, message):
        """Add log message to logs text area"""
        timestamp = datetime.now().strftime("[%H:%M:%S]")
        self.logs_text.insert("end", f"{timestamp} {message}\n")
        self.logs_text.see("end")
        
    def clear_logs(self):
        """Clear all logs"""
        self.logs_text.delete(1.0, "end")
        self.add_log("Logs cleared")
        
    def toggle_connection(self):
        """Toggle broker connection"""
        current_text = self.connect_btn.cget("text")
        if current_text == "Connect":
            # Check if broker settings exist
            if not has_broker_settings():
                from tkinter import messagebox
                result = messagebox.askyesno(
                    "Broker Settings Required",
                    "No broker settings found. Would you like to configure your broker account now?",
                    icon="warning"
                )
                if result:
                    self.open_settings()
                else:
                    self.add_log("Connection failed: Broker settings not configured")
                return
            
            # Open broker connection window
            from broker_connection_window import BrokerConnectionWindow
            BrokerConnectionWindow(self)
        else:
            # Disconnect from broker
            self.connect_btn.configure(text="Connect")
            self.connection_indicator.configure(text_color="#e74c3c")
            self.add_log("Broker connection: Disconnected")
            self.status_var.set("Status: Stopped")
            
            # Stop WebSocket
            self.stop_websocket()
    
    def open_settings(self):
        """Open settings window for broker configuration"""
        settings_window = SettingsWindow(self, self.logged_in_user)
        self.wait_window(settings_window)
        
        # After settings window closes, log if settings were saved
        if settings_window.settings_saved:
            self.add_log("Broker settings saved successfully")
        
    def refresh_strike(self):
        """Refresh strike price"""
        self.add_log("Strike prices refreshed")
        
    def save_parameters(self):
        """Save algorithm parameters"""
        self.add_log("Parameters saved successfully")
        
    def load_parameters(self):
        """Load algorithm parameters"""
        self.add_log("Parameters loaded from file")
        
    def start_trading(self):
        """Start trading algorithm"""
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.add_log("Trading algorithm started")
        self.status_var.set("Status: Running")
        
    def stop_trading(self):
        """Stop trading algorithm"""
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.add_log("Trading algorithm stopped")
        self.status_var.set("Status: Stopped")
        
    def restart_trading(self):
        """Restart trading algorithm"""
        self.add_log("Trading algorithm restarted")
        
    def exit_all_positions(self):
        """Exit all open positions"""
        self.add_log("Exiting all positions...")
        # Clear positions table
        for item in self.positions_tree.get_children():
            self.positions_tree.delete(item)
        self.add_placeholder_row()
        self.add_log("All positions exited")
        
    def open_settings(self):
        """Open settings window for broker configuration"""
        from settings_window import SettingsWindow
        SettingsWindow(self)
        
    def update_market_data(self, message):
        """
        Update market data in GUI from WebSocket message
        
        Args:
            message (dict): Market data message from WebSocket (symbol, ltp, ch, etc.)
        """
        try:
            symbol = message.get('symbol', '')
            ltp = message.get('ltp')
            if ltp is None:
                return
            # Format as number (indices often have 1-2 decimals)
            try:
                ltp_str = f"{float(ltp):,.2f}" if isinstance(ltp, (int, float)) else str(ltp)
            except (TypeError, ValueError):
                ltp_str = str(ltp)
            
            if symbol == "NSE:NIFTY50-INDEX":
                self.nifty50_var.set(ltp_str)
            elif symbol == "NSE:NIFTYBANK-INDEX":
                self.banknifty_var.set(ltp_str)
                
        except Exception as e:
            print(f"Error updating market data: {e}")
            
    def update_websocket_status(self, is_connected):
        """
        Update WebSocket connection status in GUI
        
        Args:
            is_connected (bool): WebSocket connection status
        """
        if is_connected:
            self.add_log("✓ WebSocket connected - Receiving live market data")
        else:
            self.add_log("WebSocket disconnected")
            
    def start_websocket(self):
        """Start WebSocket connection for live market data"""
        try:
            from websocket_manager import initialize_websocket, get_websocket_manager
            from broker_connection_window import get_access_token
            
            # Check if already connected
            if self.websocket_manager and self.websocket_manager.is_connected:
                self.add_log("WebSocket already connected")
                return
            
            # Get access token
            access_token = get_access_token()
            if not access_token:
                self.add_log("✗ No access token found. Please connect to broker first.")
                return
            
            # Initialize WebSocket manager
            self.websocket_manager = initialize_websocket(access_token, self)
            
            # Connect
            if self.websocket_manager.connect():
                self.add_log("Initializing WebSocket connection...")
            else:
                self.add_log("✗ Failed to initialize WebSocket")
                
        except ImportError:
            self.add_log("✗ WebSocket manager not found. Please check installation.")
        except Exception as e:
            self.add_log(f"✗ WebSocket error: {str(e)}")
            
    def stop_websocket(self):
        """Stop WebSocket connection"""
        if self.websocket_manager:
            self.websocket_manager.disconnect()
            self.websocket_manager = None
            self.add_log("WebSocket disconnected")
        else:
            self.add_log("WebSocket not connected")
            
    def add_algorithm_symbols(self, symbols):
        """
        Add dynamic symbols from algorithm to WebSocket
        
        Args:
            symbols (list): List of symbol strings
        """
        if self.websocket_manager and self.websocket_manager.is_connected:
            self.websocket_manager.add_dynamic_symbols(symbols)
            self.add_log(f"Added {len(symbols)} symbols to WebSocket")
        else:
            self.add_log("WebSocket not connected. Symbols not added.")
            
    def remove_algorithm_symbols(self, symbols):
        """
        Remove dynamic symbols from WebSocket
        
        Args:
            symbols (list): List of symbol strings
        """
        if self.websocket_manager and self.websocket_manager.is_connected:
            self.websocket_manager.remove_dynamic_symbols(symbols)
            self.add_log(f"Removed {len(symbols)} symbols from WebSocket")
        else:
            self.add_log("WebSocket not connected. Symbols not removed.")


if __name__ == "__main__":
    from login_window import LoginWindow
    
    # Show login window first
    login_app = LoginWindow()
    login_app.mainloop()
    
    # If login was successful, show the main trading GUI
    if login_app.login_successful:
        app = AlgoTradingGUI(logged_in_user=login_app.logged_in_user)
        
        # Set the logged in user in the window title
        app.title(f"AlgoTrading Platform - User: {login_app.logged_in_user}")
        
        # Add welcome message to logs
        app.add_log(f"Welcome {login_app.logged_in_user}! System initialized successfully")
        
        # Check if broker settings exist and inform user
        if not has_broker_settings():
            app.add_log("⚠ Broker settings not configured. Click 'Settings' to configure.")
        else:
            app.add_log("✓ Broker settings found. Ready to connect.")
        
        app.mainloop()
    else:
        print("Application terminated - User did not log in")