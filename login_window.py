"""
Algorithmic Trading System - Login Window
Secure login before accessing the trading platform
"""

import customtkinter as ctk
from tkinter import messagebox
import json
import os
from typing import Tuple
from api_client import get_api_client


# Test mode: bypass remote auth and auto-login with predefined credentials
TEST_MODE = True
TEST_USERNAME = "admin"
TEST_PASSWORD = "admin123"


class LoginWindow(ctk.CTk):
    # API Client will be initialized on first use
    api_client = None
    
    def __init__(self):
        super().__init__()
        
        # Window configuration
        self.title("AlgoTrading Platform - Login")
        self.geometry("450x550")
        self.resizable(False, False)
        
        # Center the window
        self.center_window()
        
        # Variables
        self.username_var = ctk.StringVar()
        self.password_var = ctk.StringVar()
        self.remember_var = ctk.BooleanVar(value=False)
        
        # Login successful flag
        self.login_successful = False
        self.logged_in_user = None
        
        # Create UI
        self.create_login_ui()
        
        # Load saved credentials if any
        self.load_saved_credentials()
        
        # If running in test mode, prefill and auto-login
        if TEST_MODE:
            # Do not override if saved credentials exist
            if not self.username_var.get():
                self.username_var.set(TEST_USERNAME)
            # Always set password for test run
            self.password_var.set(TEST_PASSWORD)
            # Schedule auto-login shortly after startup
            self.after(250, self.auto_login)
        
        # Bind Enter key to login
        self.bind('<Return>', lambda event: self.login())
        
    def center_window(self):
        """Center the window on screen"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
        
    def create_login_ui(self):
        """Create the login interface"""
        # Main container
        main_frame = ctk.CTkFrame(self, fg_color="#ffffff")
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        # Logo/Title Section
        logo_frame = ctk.CTkFrame(main_frame, fg_color="#1f6aa5", corner_radius=10)
        logo_frame.pack(fill="x", pady=(0, 30))
        
        title_label = ctk.CTkLabel(
            logo_frame,
            text="📊",
            font=ctk.CTkFont(size=48)
        )
        title_label.pack(pady=(20, 5))
        
        app_name = ctk.CTkLabel(
            logo_frame,
            text="AlgoTrading Platform",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#ffffff"
        )
        app_name.pack(pady=(0, 5))
        
        subtitle = ctk.CTkLabel(
            logo_frame,
            text="Secure Trading System",
            font=ctk.CTkFont(size=12),
            text_color="#d0e8f5"
        )
        subtitle.pack(pady=(0, 20))
        
        # Login Form
        form_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, pady=10)
        
        # Username Field
        username_label = ctk.CTkLabel(
            form_frame,
            text="Username",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#333333",
            anchor="w"
        )
        username_label.pack(fill="x", pady=(0, 5))
        
        self.username_entry = ctk.CTkEntry(
            form_frame,
            textvariable=self.username_var,
            placeholder_text="Enter your username",
            height=40,
            font=ctk.CTkFont(size=13),
            border_width=2
        )
        self.username_entry.pack(fill="x", pady=(0, 15))
        
        # Password Field
        password_label = ctk.CTkLabel(
            form_frame,
            text="Password",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#333333",
            anchor="w"
        )
        password_label.pack(fill="x", pady=(0, 5))
        
        self.password_entry = ctk.CTkEntry(
            form_frame,
            textvariable=self.password_var,
            placeholder_text="Enter your password",
            show="●",
            height=40,
            font=ctk.CTkFont(size=13),
            border_width=2
        )
        self.password_entry.pack(fill="x", pady=(0, 10))
        
        # Remember Me and Forgot Password
        options_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        options_frame.pack(fill="x", pady=(0, 20))
        
        remember_check = ctk.CTkCheckBox(
            options_frame,
            text="Remember me",
            variable=self.remember_var,
            font=ctk.CTkFont(size=11),
            text_color="#555555"
        )
        remember_check.pack(side="left")
        
        forgot_btn = ctk.CTkButton(
            options_frame,
            text="Forgot Password?",
            fg_color="transparent",
            text_color="#1f6aa5",
            hover_color="#e8f4f8",
            font=ctk.CTkFont(size=11),
            width=120,
            command=self.forgot_password
        )
        forgot_btn.pack(side="right")
        
        # Login Button
        self.login_btn = ctk.CTkButton(
            form_frame,
            text="Login",
            command=self.login,
            height=45,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="#1f6aa5",
            hover_color="#1557a0"
        )
        self.login_btn.pack(fill="x", pady=(0, 15))
        
        # Create Account Button
        create_account_btn = ctk.CTkButton(
            form_frame,
            text="Create New Account",
            command=self.create_account,
            height=40,
            font=ctk.CTkFont(size=13),
            fg_color="#28a745",
            hover_color="#218838"
        )
        create_account_btn.pack(fill="x", pady=(0, 10))
        
        # Status Label (for error messages)
        self.status_label = ctk.CTkLabel(
            form_frame,
            text="",
            font=ctk.CTkFont(size=11),
            text_color="#dc3545"
        )
        self.status_label.pack(pady=(10, 0))
        
        # Footer
        footer_label = ctk.CTkLabel(
            main_frame,
            text="© 2026 AlgoTrading Platform. All rights reserved.",
            font=ctk.CTkFont(size=9),
            text_color="#999999"
        )
        footer_label.pack(side="bottom", pady=(10, 0))
        
        # Focus on username entry
        self.username_entry.focus()
        
    def get_api_client(self):
        """Get or initialize API client"""
        if LoginWindow.api_client is None:
            LoginWindow.api_client = get_api_client()
        return LoginWindow.api_client
    
    def authenticate_with_server(self, username: str, password: str) -> Tuple[bool, str]:
        """
        Authenticate user credentials with FastAPI server
        
        Args:
            username: User's username
            password: User's password (plaintext)
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        api_client = self.get_api_client()
        success, message, user_data = api_client.login(username, password)
        return success, message
        
    def load_saved_credentials(self):
        """Load saved credentials if remember me was checked"""
        if os.path.exists("saved_login.json"):
            try:
                with open("saved_login.json", "r") as f:
                    data = json.load(f)
                    if data.get("remember"):
                        self.username_var.set(data.get("username", ""))
                        self.remember_var.set(True)
            except:
                pass
                
    def save_credentials(self):
        """Save credentials if remember me is checked"""
        if self.remember_var.get():
            data = {
                "username": self.username_var.get(),
                "remember": True
            }
            with open("saved_login.json", "w") as f:
                json.dump(data, f, indent=4)
        else:
            # Remove saved credentials
            if os.path.exists("saved_login.json"):
                os.remove("saved_login.json")
    
    def validate_credentials(self, username, password):
        """
        Validate credentials by checking with FastAPI server
        """
        # Test mode: validate against hardcoded credentials
        if TEST_MODE:
            if username == TEST_USERNAME and password == TEST_PASSWORD:
                return True, None
            else:
                return False, "Invalid username or password"
        success, message = self.authenticate_with_server(username, password)
        return success, None if success else message

    def auto_login(self):
        """Automatically trigger login (used in TEST_MODE)"""
        # If already successful or fields empty, do nothing
        if self.login_successful:
            return
        # Trigger the login flow
        try:
            # mimic Enter key or button press
            self.login()
        except Exception:
            pass
        
    def login(self):
        """Handle login button click"""
        username = self.username_var.get().strip()
        password = self.password_var.get()
        
        # Validation
        if not username:
            self.show_error("Please enter username")
            self.username_entry.focus()
            return
            
        if not password:
            self.show_error("Please enter password")
            self.password_entry.focus()
            return
            
        # Disable login button
        self.login_btn.configure(state="disabled", text="Logging in...")
        self.update()
        
        # Validate credentials with server
        success, error_message = self.validate_credentials(username, password)
        
        if success:
            self.login_successful = True
            self.logged_in_user = username
            self.save_credentials()
            self.show_success("Login successful!")
            
            # Wait a moment before closing
            self.after(500, self.destroy)
        else:
            self.login_btn.configure(state="normal", text="Login")
            error_msg = error_message or "Invalid username or password"
            self.show_error(error_msg)
            self.password_var.set("")
            self.password_entry.focus()
            
    def show_error(self, message):
        """Show error message"""
        self.status_label.configure(text=message, text_color="#dc3545")
        
    def show_success(self, message):
        """Show success message"""
        self.status_label.configure(text=message, text_color="#28a745")
        
    def forgot_password(self):
        """Handle forgot password"""
        messagebox.showinfo(
            "Forgot Password",
            "Please contact your administrator to reset your password.\n\n"
            "Email: admin@algotrading.com\n"
            "Phone: +91-XXXXXXXXXX"
        )
        
    def create_account(self):
        """Open create account dialog"""
        CreateAccountDialog(self)
        

class CreateAccountDialog(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        
        self.parent = parent
        
        # Window configuration
        self.title("Create New Account")
        self.geometry("400x500")
        self.resizable(False, False)
        
        # Center the window
        self.center_window()
        
        # Make it modal
        self.transient(parent)
        self.grab_set()
        
        # Variables
        self.new_username_var = ctk.StringVar()
        self.new_password_var = ctk.StringVar()
        self.confirm_password_var = ctk.StringVar()
        self.email_var = ctk.StringVar()
        
        # Create UI
        self.create_ui()
        
    def center_window(self):
        """Center the window on screen"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
        
    def create_ui(self):
        """Create the registration form"""
        main_frame = ctk.CTkFrame(self, fg_color="#ffffff")
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        # Title
        title = ctk.CTkLabel(
            main_frame,
            text="Create New Account",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#1f6aa5"
        )
        title.pack(pady=(0, 20))
        
        # Username
        username_label = ctk.CTkLabel(
            main_frame,
            text="Username",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#333333",
            anchor="w"
        )
        username_label.pack(fill="x", pady=(0, 5))
        
        self.username_entry = ctk.CTkEntry(
            main_frame,
            textvariable=self.new_username_var,
            placeholder_text="Choose a username",
            height=35
        )
        self.username_entry.pack(fill="x", pady=(0, 15))
        
        # Email
        email_label = ctk.CTkLabel(
            main_frame,
            text="Email",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#333333",
            anchor="w"
        )
        email_label.pack(fill="x", pady=(0, 5))
        
        self.email_entry = ctk.CTkEntry(
            main_frame,
            textvariable=self.email_var,
            placeholder_text="your.email@example.com",
            height=35
        )
        self.email_entry.pack(fill="x", pady=(0, 15))
        
        # Password
        password_label = ctk.CTkLabel(
            main_frame,
            text="Password",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#333333",
            anchor="w"
        )
        password_label.pack(fill="x", pady=(0, 5))
        
        self.password_entry = ctk.CTkEntry(
            main_frame,
            textvariable=self.new_password_var,
            placeholder_text="Enter password (min 6 characters)",
            show="●",
            height=35
        )
        self.password_entry.pack(fill="x", pady=(0, 15))
        
        # Confirm Password
        confirm_label = ctk.CTkLabel(
            main_frame,
            text="Confirm Password",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#333333",
            anchor="w"
        )
        confirm_label.pack(fill="x", pady=(0, 5))
        
        self.confirm_entry = ctk.CTkEntry(
            main_frame,
            textvariable=self.confirm_password_var,
            placeholder_text="Re-enter password",
            show="●",
            height=35
        )
        self.confirm_entry.pack(fill="x", pady=(0, 20))
        
        # Status Label
        self.status_label = ctk.CTkLabel(
            main_frame,
            text="",
            font=ctk.CTkFont(size=11),
            text_color="#dc3545"
        )
        self.status_label.pack(pady=(0, 10))
        
        # Buttons
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack(fill="x", pady=(10, 0))
        
        self.register_btn = ctk.CTkButton(
            button_frame,
            text="Create Account",
            command=self.create_account,
            height=40,
            fg_color="#28a745",
            hover_color="#218838"
        )
        self.register_btn.pack(side="left", expand=True, padx=(0, 5))
        
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=self.destroy,
            height=40,
            fg_color="#6c757d",
            hover_color="#5a6268"
        )
        cancel_btn.pack(side="left", expand=True, padx=(5, 0))
        
    def hash_password(self, password):
        """Password hashing is handled by server - this is kept for reference only"""
        # Server handles password hashing, so we don't hash on client side
        return password
        
    def create_account(self):
        """Create new user account via FastAPI server"""
        username = self.new_username_var.get().strip()
        password = self.new_password_var.get()
        confirm_password = self.confirm_password_var.get()
        email = self.email_var.get().strip()
        
        # Validation
        if not username:
            self.show_error("Please enter username")
            return
            
        if len(username) < 3:
            self.show_error("Username must be at least 3 characters")
            return
            
        if not email or "@" not in email:
            self.show_error("Please enter a valid email")
            return
            
        if not password:
            self.show_error("Please enter password")
            return
            
        if len(password) < 6:
            self.show_error("Password must be at least 6 characters")
            return
            
        if password != confirm_password:
            self.show_error("Passwords do not match")
            return
        
        # Disable button during registration
        self.register_btn.configure(state="disabled", text="Creating account...")
        self.update()
        
        try:
            # Register via API
            api_client = self.parent.get_api_client()
            success, message, response_data = api_client.register(username, email, password)
            
            if success:
                # Show success message
                messagebox.showinfo(
                    "Success",
                    f"Account created successfully!\n\nUsername: {username}\n\n"
                    "You can now login with your credentials."
                )
                
                # Close dialog
                self.destroy()
                
                # Set username in parent login window
                self.parent.username_var.set(username)
                self.parent.password_var.set("")
                self.parent.password_entry.focus()
            else:
                self.show_error(message)
                self.register_btn.configure(state="normal", text="Create Account")
        except Exception as e:
            self.show_error(f"Registration error: {str(e)}")
            self.register_btn.configure(state="normal", text="Create Account")
        
    def show_error(self, message):
        """Show error message"""
        self.status_label.configure(text=message, text_color="#dc3545")


if __name__ == "__main__":
    # For testing the login window
    app = LoginWindow()
    app.mainloop()
    
    if app.login_successful:
        print(f"Login successful for user: {app.logged_in_user}")
    else:
        print("Login cancelled or failed")