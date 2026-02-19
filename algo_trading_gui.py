"""
Algorithmic Trading System GUI
Built with tkinter and customtkinter
"""

import customtkinter as ctk
from tkinter import ttk
import tkinter as tk
from datetime import datetime, date, timedelta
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
        # Map option symbol -> Treeview row id
        self.option_symbol_rows = {}
        # Last completed 1-min candle per option symbol {symbol: candle}
        self.option_candle_data = {}
        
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
            values=["BANKNIFTY", "NIFTY50", "BOTH"],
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
        """Save algorithm parameters to a JSON file"""
        try:
            params = {
                "index_selector": self.index_selector.get(),
                "strike_selector": self.strike_entry.get(),
                "quantity_lots": self.quantity_entry.get(),
                "max_profit": self.max_profit_entry.get(),
                "max_loss": self.max_loss_entry.get(),
                "paper_trading": self.paper_trading_var.get(),
                "full_continuous": self.full_continuous_var.get(),
            }
            import json, os
            with open("algo_params.json", "w") as f:
                json.dump(params, f, indent=4)
            self.add_log("Parameters saved successfully")
        except Exception as e:
            self.add_log(f"✗ Failed to save parameters: {e}")
        
    def load_parameters(self):
        """Load algorithm parameters from JSON file"""
        import os, json
        params_file = "algo_params.json"
        if not os.path.exists(params_file):
            self.add_log("No saved parameters found")
            return
        try:
            with open(params_file, "r") as f:
                params = json.load(f)
            # Update widgets if keys exist
            if "index_selector" in params:
                self.index_selector.set(params["index_selector"])
            if "strike_selector" in params:
                self.strike_entry.delete(0, "end")
                self.strike_entry.insert(0, params["strike_selector"])
            if "quantity_lots" in params:
                self.quantity_entry.delete(0, "end")
                self.quantity_entry.insert(0, params["quantity_lots"])
            if "max_profit" in params:
                self.max_profit_entry.delete(0, "end")
                self.max_profit_entry.insert(0, params["max_profit"])
            if "max_loss" in params:
                self.max_loss_entry.delete(0, "end")
                self.max_loss_entry.insert(0, params["max_loss"])
            if "paper_trading" in params:
                self.paper_trading_var.set(bool(params["paper_trading"]))
            if "full_continuous" in params:
                self.full_continuous_var.set(bool(params["full_continuous"]))
            self.add_log("Parameters loaded from file")
        except Exception as e:
            self.add_log(f"✗ Failed to load parameters: {e}")
        
    def start_trading(self):
        """Start trading algorithm"""
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.add_log("Trading algorithm started")
        self.status_var.set("Status: Running")
        # Use current parameters to calculate strikes for testing
        self.calculate_strikes_from_live_data()
        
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

    def calculate_strikes_from_live_data(self):
        """
        Calculate CE/PE strike prices based on live index data and
        populate the positions table for testing.
        """
        if not self.websocket_manager or not self.websocket_manager.is_connected:
            self.add_log("✗ WebSocket not connected. Cannot calculate strikes from live data.")
            return

        selector = self.index_selector.get().upper()
        indices = []
        if selector == "BOTH":
            indices = ["NIFTY50", "BANKNIFTY"]
        elif selector == "NIFTY50":
            indices = ["NIFTY50"]
        else:
            indices = ["BANKNIFTY"]

        # Read quantity (lots) safely
        try:
            qty_lots = int(self.quantity_entry.get())
        except ValueError:
            qty_lots = 1

        strike_rows = []
        option_symbols = []

        # Default expiry for option symbols: monthly (last Thursday of the month)
        expiry_date = self._get_monthly_expiry_date()

        for idx in indices:
            if idx == "NIFTY50":
                # Get current NIFTY price from WebSocket manager
                try:
                    price = float(self.websocket_manager.get_nifty_price())
                except Exception:
                    price = 0.0
                step = 50
                symbol_name = "NIFTY50"
            else:
                # BANKNIFTY
                try:
                    price = float(self.websocket_manager.get_banknifty_price())
                except Exception:
                    price = 0.0
                step = 100
                symbol_name = "BANKNIFTY"

            if price <= 0:
                self.add_log(f"✗ Could not get live price for {symbol_name}")
                continue

            # ATM strike rounded to nearest step
            atm_strike = round(price / step) * step

            # Underlying symbol used in Fyers option format
            underlying = "NIFTY" if symbol_name == "NIFTY50" else "BANKNIFTY"

            # Create two rows: CE and PE at ATM strike
            for opt_type in ("CE", "PE"):
                option_symbol = self._build_monthly_option_symbol(
                    exchange="NSE",
                    underlying=underlying,
                    expiry=expiry_date,
                    strike=int(atm_strike),
                    opt_type=opt_type,
                )
                option_symbols.append(option_symbol)

                strike_rows.append(
                    {
                        "symbol": symbol_name,
                        "strike": int(atm_strike),
                        "type": opt_type,
                        "quantity": qty_lots,
                        "entry_price": "",
                        "current_price": "",
                        "option_symbol": option_symbol,
                    }
                )

        if not strike_rows:
            self.add_log("No strikes calculated.")
            return

        # Populate table with calculated strikes
        self.populate_positions_with_strikes(strike_rows)

        # Subscribe to option symbols for live prices
        if option_symbols:
            self.add_algorithm_symbols(option_symbols)

        # Fetch historical 1-min candles for each option (completed candles only)
        self._fetch_historical_candles_for_options(option_symbols)

    def populate_positions_with_strikes(self, strike_rows):
        """
        Replace positions table content with calculated strike rows.
        """
        # Clear existing rows and option mapping
        for item in self.positions_tree.get_children():
            self.positions_tree.delete(item)
        self.option_symbol_rows = {}

        for row in strike_rows:
            values = (
                row["symbol"],
                row["strike"],
                row["type"],
                row["quantity"],
                row["entry_price"],
                row["current_price"],
                "",  # Capital Used
                "",  # P&L
                "Planned",  # Status
                "",  # High
                "",  # Low
            )
            item_id = self.positions_tree.insert("", "end", values=values)
            option_symbol = row.get("option_symbol")
            if option_symbol:
                self.option_symbol_rows[option_symbol] = item_id

    def _fetch_historical_candles_for_options(self, option_symbols):
        """
        Fetch last completed 1-min candle for each option symbol.
        Stores in self.option_candle_data[symbol] = candle (single candle, not list).
        Uses range_to = now - 1 min to get completed candles only.
        """
        from broker_connection_window import get_access_token, get_client_id
        from historical_data import fetch_last_completed_candle

        access_token = get_access_token()
        client_id = get_client_id()
        if not access_token or not client_id:
            self.add_log("✗ No broker tokens. Cannot fetch historical candles.")
            return

        self.option_candle_data = {}
        for symbol in option_symbols:
            candle = fetch_last_completed_candle(
                symbol=symbol,
                access_token=access_token,
                client_id=client_id,
            )
            if candle:
                self.option_candle_data[symbol] = candle
                self.add_log(f"Fetched last completed candle for {symbol}")
            else:
                self.add_log(f"✗ No historical data for {symbol}")

    def get_last_completed_candle(self, option_symbol):
        """
        Return last completed 1-min candle for an option symbol.
        Candle format: [timestamp, open, high, low, close, volume]
        Returns None if no data.
        """
        return self.option_candle_data.get(option_symbol)

    def _get_next_thursday(self):
        """
        Get next Thursday date (including today if today is Thursday).
        Used for weekly option expiry.
        """
        today = date.today()
        # Monday = 0, Thursday = 3
        days_ahead = (3 - today.weekday()) % 7
        return today + timedelta(days=days_ahead)

    def _get_monthly_expiry_date(self):
        """
        Get monthly expiry date as last Thursday of the current month.
        If today is after this month's expiry, returns last Thursday of next month.
        """
        today = date.today()
        this_month_expiry = self._last_thursday_of_month(today.year, today.month)
        if today <= this_month_expiry:
            return this_month_expiry
        # next month
        next_month_year = today.year + (1 if today.month == 12 else 0)
        next_month = 1 if today.month == 12 else (today.month + 1)
        return self._last_thursday_of_month(next_month_year, next_month)

    def _last_thursday_of_month(self, year, month):
        """
        Return the date of the last Thursday for a given month/year.
        """
        # get last day of month
        if month == 12:
            next_month_first = date(year + 1, 1, 1)
        else:
            next_month_first = date(year, month + 1, 1)
        last_day = next_month_first - timedelta(days=1)

        # walk backward to Thursday (weekday 3)
        d = last_day
        while d.weekday() != 3:
            d -= timedelta(days=1)
        return d

    def _get_weekly_month_code(self, month):
        """
        Map calendar month (1-12) to Fyers weekly month code.
        Jan=1, Feb=2, ..., Sep=9, Oct=O, Nov=N, Dec=D
        """
        mapping = {
            1: "1",
            2: "2",
            3: "3",
            4: "4",
            5: "5",
            6: "6",
            7: "7",
            8: "8",
            9: "9",
            10: "O",
            11: "N",
            12: "D",
        }
        return mapping.get(month, "")

    def _build_weekly_option_symbol(self, exchange, underlying, expiry, strike, opt_type):
        """
        Build Fyers weekly option symbol in format:
        {Ex}:{Ex_UnderlyingSymbol}{YY}{M}{dd}{Strike}{Opt_Type}
        Example: NSE:NIFTY2010811000CE
        """
        yy = expiry.year % 100
        yy_str = f"{yy:02d}"
        m_code = self._get_weekly_month_code(expiry.month)
        dd_str = f"{expiry.day:02d}"
        return f"{exchange}:{underlying}{yy_str}{m_code}{dd_str}{int(strike)}{opt_type}"

    def _get_monthly_month_code(self, month):
        """
        Map calendar month (1-12) to Fyers monthly month code (3-letter uppercase).
        JAN, FEB, MAR, APR, MAY, JUN, JUL, AUG, SEP, OCT, NOV, DEC
        """
        mapping = {
            1: "JAN", 2: "FEB", 3: "MAR", 4: "APR",
            5: "MAY", 6: "JUN", 7: "JUL", 8: "AUG",
            9: "SEP", 10: "OCT", 11: "NOV", 12: "DEC"
        }
        return mapping.get(month, "JAN")

    def _build_monthly_option_symbol(self, exchange, underlying, expiry, strike, opt_type):
        """
        Build Fyers monthly option symbol in format:
        {Ex}:{Underlying}{YY}{MMM}{Strike}{Opt_Type}
        Example: NSE:NIFTY26FEB25450CE
        """
        yy = expiry.year % 100
        yy_str = f"{yy:02d}"
        mmm = self._get_monthly_month_code(expiry.month)  # JAN, FEB, ...
        return f"{exchange}:{underlying}{yy_str}{mmm}{int(strike)}{opt_type}"
        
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
                # Update any NIFTY50 rows in positions table
                self._update_table_current_price("NIFTY50", ltp_str)
            elif symbol == "NSE:NIFTYBANK-INDEX":
                self.banknifty_var.set(ltp_str)
                # Update any BANKNIFTY rows in positions table
                self._update_table_current_price("BANKNIFTY", ltp_str)
            else:
                # Option symbol updates
                if hasattr(self, "option_symbol_rows") and symbol in self.option_symbol_rows:
                    self._update_option_row_price(symbol, ltp_str)
        except Exception as e:
            print(f"Error updating market data: {e}")

    def _update_table_current_price(self, symbol_label, ltp_str):
        """
        Helper: update 'Current Price' column for rows matching the given symbol label.
        """
        try:
            for item_id in self.positions_tree.get_children():
                values = list(self.positions_tree.item(item_id, "values"))
                if not values:
                    continue
                # Column order: Symbol, Strike, Type, Quantity, Entry Price, Current Price, ...
                if values[0] == symbol_label:
                    # Set current price column (index 5)
                    if len(values) >= 6:
                        values[5] = ltp_str
                        self.positions_tree.item(item_id, values=values)
        except Exception as e:
            print(f"Error updating table current price: {e}")

    def _update_option_row_price(self, option_symbol, ltp_str):
        """
        Update Current Price column for the row corresponding to the given option symbol.
        """
        try:
            item_id = self.option_symbol_rows.get(option_symbol)
            if not item_id:
                return
            values = list(self.positions_tree.item(item_id, "values"))
            if len(values) >= 6:
                values[5] = ltp_str
                self.positions_tree.item(item_id, values=values)
        except Exception as e:
            print(f"Error updating option row price: {e}")
            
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