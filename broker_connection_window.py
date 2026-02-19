"""
Algorithmic Trading System - Broker Connection Window
Handle Fyers broker authentication with OAuth flow
"""

import customtkinter as ctk
from tkinter import messagebox
import webbrowser
import json
import os
# Import Fyers API
from fyers_apiv3 import fyersModel


class BrokerConnectionWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        
        self.parent = parent
        
        # Window configuration
        self.title("Connect to Broker")
        self.geometry("600x850")
        self.resizable(False, False)
        
        # Center the window
        self.center_window()
        
        # Make it modal
        self.transient(parent)
        self.grab_set()
        
        # Variables
        self.auth_code_var = ctk.StringVar()
        self.connection_successful = False
        
        # Load broker settings
        self.broker_settings = self.load_broker_settings()
        
        # Create UI
        self.create_ui()
        
        # Handle window close button
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        
    def center_window(self):
        """Center the window on screen"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
        
    def load_broker_settings(self):
        """Load broker settings from file"""
        settings_file = "broker_settings.json"
        if os.path.exists(settings_file):
            try:
                with open(settings_file, "r") as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading settings: {e}")
                return None
        return None
        
    def create_ui(self):
        """Create the broker connection interface"""
        # Main container
        main_frame = ctk.CTkFrame(self, fg_color="#ffffff")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        header_frame = ctk.CTkFrame(main_frame, fg_color="#1f6aa5", corner_radius=10)
        header_frame.pack(fill="x", pady=(0, 20))
        
        icon_label = ctk.CTkLabel(
            header_frame,
            text="🔗",
            font=ctk.CTkFont(size=36)
        )
        icon_label.pack(pady=(15, 5))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Connect to Broker",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#ffffff"
        )
        title_label.pack(pady=(0, 5))
        
        # Show broker name if available
        if self.broker_settings:
            broker_name = self.broker_settings.get("broker", "Unknown")
            subtitle_label = ctk.CTkLabel(
                header_frame,
                text=f"Broker: {broker_name}",
                font=ctk.CTkFont(size=12),
                text_color="#d0e8f5"
            )
            subtitle_label.pack(pady=(0, 15))
        else:
            subtitle_label = ctk.CTkLabel(
                header_frame,
                text="Configure broker settings first",
                font=ctk.CTkFont(size=12),
                text_color="#d0e8f5"
            )
            subtitle_label.pack(pady=(0, 15))
        
        # Content frame
        content_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, pady=10)
        
        # Check if broker settings exist
        if not self.broker_settings or not self.broker_settings.get("client_id"):
            self.show_no_settings_message(content_frame)
            return
            
        # Step 1: Authentication instructions
        step1_label = ctk.CTkLabel(
            content_frame,
            text="Step 1: Authenticate with Broker",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#333333",
            anchor="w"
        )
        step1_label.pack(fill="x", pady=(0, 10))
        
        instruction_label = ctk.CTkLabel(
            content_frame,
            text="Click the link below to open the broker authentication page.\n"
                 "Login to your broker account and authorize the application.",
            font=ctk.CTkFont(size=11),
            text_color="#555555",
            anchor="w",
            justify="left"
        )
        instruction_label.pack(fill="x", pady=(0, 15))
        
        # Connect broker link button
        link_frame = ctk.CTkFrame(content_frame, fg_color="#e8f4f8", corner_radius=8)
        link_frame.pack(fill="x", pady=(0, 20))
        
        self.connect_link_btn = ctk.CTkButton(
            link_frame,
            text="🔗 Connect Broker",
            command=self.open_broker_auth,
            height=50,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#1f6aa5",
            hover_color="#1557a0",
            cursor="hand2"
        )
        self.connect_link_btn.pack(padx=15, pady=15)
        
        # Divider
        divider = ctk.CTkFrame(content_frame, height=2, fg_color="#e0e0e0")
        divider.pack(fill="x", pady=15)
        
        # Step 2: Enter auth code
        step2_label = ctk.CTkLabel(
            content_frame,
            text="Step 2: Enter Authorization Code",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#333333",
            anchor="w"
        )
        step2_label.pack(fill="x", pady=(0, 10))
        
        auth_instruction = ctk.CTkLabel(
            content_frame,
            text="After authorization, you will receive an authorization code.\n"
                 "Copy and paste it in the field below:",
            font=ctk.CTkFont(size=11),
            text_color="#555555",
            anchor="w",
            justify="left"
        )
        auth_instruction.pack(fill="x", pady=(0, 10))
        
        # Auth code input
        auth_code_label = ctk.CTkLabel(
            content_frame,
            text="Authorization Code / Token",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#333333",
            anchor="w"
        )
        auth_code_label.pack(fill="x", pady=(0, 5))
        
        self.auth_code_entry = ctk.CTkEntry(
            content_frame,
            textvariable=self.auth_code_var,
            placeholder_text="Paste your authorization code here",
            height=45,
            font=ctk.CTkFont(size=13),
            border_width=2
        )
        self.auth_code_entry.pack(fill="x", pady=(0, 20))
        
        # Auto-detect when auth code is pasted/entered (looks like a valid auth code)
        self.auth_code_entry.bind("<KeyRelease>", self._on_auth_code_changed)
        self.auth_code_entry.bind("<FocusOut>", self._on_auth_code_changed)
        self.auth_code_entry.bind("<Button-1>", lambda e: self.auth_code_entry.select_range(0, "end"))
        
        # Status Label
        self.status_label = ctk.CTkLabel(
            content_frame,
            text="",
            font=ctk.CTkFont(size=11),
            text_color="#28a745"
        )
        self.status_label.pack(pady=(0, 15))
        
        # Buttons
        button_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        button_frame.pack(fill="x", pady=(10, 0))
        
        # Connect button
        self.connect_btn = ctk.CTkButton(
            button_frame,
            text="Connect to Broker",
            command=self.connect_to_broker,
            height=50,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="#28a745",
            hover_color="#218838"
        )
        self.connect_btn.pack(fill="x", pady=(0, 10))
        
        # Cancel button
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=self.on_close,
            height=45,
            font=ctk.CTkFont(size=13),
            fg_color="#dc3545",
            hover_color="#c82333"
        )
        cancel_btn.pack(fill="x")
        
    def show_no_settings_message(self, parent):
        """Show message when broker settings are not configured"""
        warning_frame = ctk.CTkFrame(parent, fg_color="#fff3cd", corner_radius=10)
        warning_frame.pack(fill="both", expand=True, pady=20)
        
        warning_icon = ctk.CTkLabel(
            warning_frame,
            text="⚠️",
            font=ctk.CTkFont(size=48)
        )
        warning_icon.pack(pady=(30, 10))
        
        warning_text = ctk.CTkLabel(
            warning_frame,
            text="Broker Settings Not Configured",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#856404"
        )
        warning_text.pack(pady=(0, 10))
        
        instruction_text = ctk.CTkLabel(
            warning_frame,
            text="Please configure your broker settings first.\n\n"
                 "1. Close this window\n"
                 "2. Click the '⚙️ Settings' button\n"
                 "3. Enter your broker credentials\n"
                 "4. Save settings\n"
                 "5. Try connecting again",
            font=ctk.CTkFont(size=12),
            text_color="#856404",
            justify="left"
        )
        instruction_text.pack(pady=(0, 30))
        
        close_btn = ctk.CTkButton(
            warning_frame,
            text="Close",
            command=self.on_close,
            height=40,
            fg_color="#856404",
            hover_color="#6c4e03"
        )
        close_btn.pack(pady=(0, 20))
        
    def _on_auth_code_changed(self, event=None):
        """Auto-detect when a valid-looking auth code is entered/pasted"""
        auth_code = self.auth_code_var.get().strip()
        # Fyers auth codes are typically long alphanumeric strings (50+ chars)
        # If it looks like a valid code, auto-trigger connection after a short delay
        if len(auth_code) > 30 and auth_code.isalnum():
            # Small delay to ensure paste is complete
            self.after(500, lambda: self._auto_connect_if_valid(auth_code))
    
    def _auto_connect_if_valid(self, auth_code):
        """Auto-connect if auth code still looks valid"""
        current_code = self.auth_code_var.get().strip()
        if current_code == auth_code and len(current_code) > 30:
            self.show_message("✓ Auth code detected! Connecting...", "success")
            self.connect_to_broker()
    
    def open_broker_auth(self):
        """Open broker authentication page in browser"""
        if not self.broker_settings:
            self.show_message("Broker settings not found", "error")
            return
            
        client_id = self.broker_settings.get("api_key", "")
        
        if not client_id:
            self.show_message("Client ID not found in settings", "error")
            return
        
        # Try to use localhost redirect if possible, otherwise use default
        # You can change this to http://127.0.0.1:8000/callback if Fyers accepts it
        redirect_uri = "https://trade.fyers.in/api-login/redirect-uri/index.html"  # Default Fyers redirect
        
        # Construct the Fyers authentication URL
        auth_url = (
            f"https://api-t1.fyers.in/api/v3/generate-authcode?"
            f"client_id={client_id}&"
            f"redirect_uri={redirect_uri}&"
            f"response_type=code&"
            f"state=sample_state&"
            f"nonce=sample_nonce"
        )
        
        try:
            # Open the URL in default browser
            webbrowser.open(auth_url)
            self.show_message("✓ Browser opened. Paste the auth code below (auto-detects).", "success")
            
            # Focus on auth code entry for easy paste
            self.after(500, lambda: self.auth_code_entry.focus())
            
            # Log to parent window
            if hasattr(self.parent, 'add_log'):
                self.parent.add_log("Opening broker authentication page...")
                
        except Exception as e:
            self.show_message(f"Error opening browser: {str(e)}", "error")
            
    def connect_to_broker(self):
        """Connect to broker using the authorization code"""
        auth_code = self.auth_code_var.get().strip()
        
        if not auth_code:
            self.show_message("Please enter the authorization code", "error")
            self.auth_code_entry.focus()
            return
            
        # Disable connect button
        self.connect_btn.configure(state="disabled", text="Connecting...")
        self.show_message("Connecting to broker...", "info")
        self.update()
        
        # Simulate connection process (replace with actual broker API call)
        self.after(2000, lambda: self._complete_connection(auth_code))
        
    def _complete_connection(self, auth_code):
        """Complete the broker connection process"""
        try:
            
            
            # Get broker settings
            client_id = self.broker_settings.get("api_key")
            secret_key = self.broker_settings.get("secret_key")
            
            if not client_id or not secret_key:
                raise Exception("Client ID or Secret Key not found in settings")
            
            # Fyers API configuration
            redirect_uri = "https://trade.fyers.in/api-login/redirect-uri/index.html"
            response_type = "code"
            grant_type = "authorization_code"
            
            # Create a session object to handle the Fyers API authentication
            session = fyersModel.SessionModel(
                client_id=client_id,
                secret_key=secret_key,
                redirect_uri=redirect_uri,
                response_type=response_type,
                grant_type=grant_type
            )
            
            # Set the authorization code in the session object
            session.set_token(auth_code)
            
            # Generate the access token using the authorization code
            response = session.generate_token()
            
            # Check if the response is successful
            if response and response.get('s') == 'ok' and response.get('code') == 200:
                # Extract access token and refresh token
                access_token = response.get('access_token')

                print(access_token)
                refresh_token = response.get('refresh_token')
                
                if not access_token:
                    raise Exception("Access token not received from broker")
                
                # Save the tokens to a file for future use
                self.save_tokens(access_token, refresh_token, client_id)
                
                # Mark connection as successful
                self.connection_successful = True
                
                # Update status
                self.connect_btn.configure(state="normal", text="Connected ✓")
                self.show_message("✓ Successfully connected to broker!", "success")
                
                # Log to parent window
                if hasattr(self.parent, 'add_log'):
                    self.parent.add_log("✓ Broker connection successful!")
                    self.parent.add_log(f"Access token generated successfully")
                    self.parent.add_log(f"Token will be used for trading operations")
                    
                # Update parent connection status
                if hasattr(self.parent, 'connect_btn'):
                    self.parent.connect_btn.configure(text="Disconnect")
                    
                if hasattr(self.parent, 'connection_indicator'):
                    self.parent.connection_indicator.configure(text_color="#27ae60")
                    
                if hasattr(self.parent, 'status_var'):
                    self.parent.status_var.set("Status: Connected")
                
                # Start WebSocket for live Nifty 50 & Bank Nifty data
                if hasattr(self.parent, 'start_websocket'):
                    self.parent.after(500, self.parent.start_websocket)
                
                # Show success message with token info
                messagebox.showinfo(
                    "Connection Successful",
                    "Successfully connected to Fyers broker!\n\n"
                    f"Access Token: {access_token[:20]}...\n"
                    f"Status: {response.get('message', 'Connected')}\n\n"
                    "Tokens saved. You can now start trading.",
                    parent=self
                )
                
                # Close the window after a short delay
                self.after(1000, self.destroy)
                
            else:
                # Connection failed - handle error response
                error_message = response.get('message', 'Unknown error')
                error_code = response.get('code', 'N/A')
                raise Exception(f"Authentication failed (Code: {error_code}): {error_message}")
                
        except ImportError:
            # Fyers API not installed
            self.connect_btn.configure(state="normal", text="Connect to Broker")
            error_msg = "Fyers API not installed. Please install: pip install fyers-apiv3"
            self.show_message(f"✗ {error_msg}", "error")
            
            if hasattr(self.parent, 'add_log'):
                self.parent.add_log(f"✗ Connection failed: {error_msg}")
                
            messagebox.showerror(
                "Fyers API Not Found",
                "The Fyers API library is not installed.\n\n"
                "Please install it using:\n"
                "pip install fyers-apiv3\n\n"
                "Then try connecting again.",
                parent=self
            )
            
        except Exception as e:
            # Connection failed - general error
            self.connect_btn.configure(state="normal", text="Connect to Broker")
            self.show_message(f"✗ Connection failed: {str(e)}", "error")
            
            # Log to parent window
            if hasattr(self.parent, 'add_log'):
                self.parent.add_log(f"✗ Broker connection failed: {str(e)}")
                
            # Show error dialog
            messagebox.showerror(
                "Connection Failed",
                f"Failed to connect to broker:\n\n{str(e)}\n\n"
                "Please verify:\n"
                "1. Authorization code is correct and not expired\n"
                "2. Client ID and Secret Key are correct\n"
                "3. Internet connection is stable\n"
                "4. Fyers API service is available",
                parent=self
            )
            
    def save_tokens(self, access_token, refresh_token, client_id):
        """Save access and refresh tokens to file"""
        try:
            tokens = {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "client_id": client_id,
                "saved_at": "2026-02-01",
                "broker": "Fyers"
            }
            
            with open("fyers_tokens.json", "w") as f:
                json.dump(tokens, f, indent=4)
                
            if hasattr(self.parent, 'add_log'):
                self.parent.add_log("Tokens saved to fyers_tokens.json")
                
        except Exception as e:
            print(f"Error saving tokens: {e}")
            if hasattr(self.parent, 'add_log'):
                self.parent.add_log(f"Warning: Could not save tokens: {str(e)}")
                
    def show_message(self, message, msg_type="info"):
        """Show status message"""
        colors = {
            "success": "#28a745",
            "error": "#dc3545",
            "info": "#1f6aa5"
        }
        self.status_label.configure(text=message, text_color=colors.get(msg_type, "#333333"))
        
    def on_close(self):
        """Handle window close"""
        self.destroy()


def show_broker_connection(parent):
    """Convenience function to show broker connection window"""
    return BrokerConnectionWindow(parent)


def load_fyers_tokens():
    """Load saved Fyers access and refresh tokens"""
    tokens_file = "fyers_tokens.json"
    if os.path.exists(tokens_file):
        try:
            with open(tokens_file, "r") as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading tokens: {e}")
            return None
    return None


def get_access_token():
    """Get the current access token"""
    tokens = load_fyers_tokens()
    if tokens:
        return tokens.get("access_token")
    return None


def get_client_id():
    """Get the Fyers client ID from saved tokens"""
    tokens = load_fyers_tokens()
    if tokens:
        return tokens.get("client_id")
    return None


def is_broker_connected():
    """Check if broker is currently connected (has valid access token)"""
    return get_access_token() is not None


if __name__ == "__main__":
    # For testing the broker connection window standalone
    import customtkinter as ctk
    
    root = ctk.CTk()
    root.geometry("800x600")
    root.title("Main Window")
    
    def open_connection():
        BrokerConnectionWindow(root)
    
    btn = ctk.CTkButton(root, text="Connect to Broker", command=open_connection)
    btn.pack(pady=20)
    
    root.mainloop()