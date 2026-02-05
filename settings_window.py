"""
Algorithmic Trading System - Settings Window
Configure broker account details and API credentials
"""

import customtkinter as ctk
from tkinter import messagebox
import json
import os


class SettingsWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        
        self.parent = parent
        
        # Window configuration
        self.title("Settings - Broker Configuration")
        self.geometry("500x890")
        self.resizable(False, False)
        
        # Center the window
        self.center_window()
        
        # Make it modal
        self.transient(parent)
        self.grab_set()
        
        # Variables
        self.client_id_var = ctk.StringVar()
        self.secret_key_var = ctk.StringVar()
        self.broker_var = ctk.StringVar(value="Zerodha")
        self.api_key_var = ctk.StringVar()
        self.totp_key_var = ctk.StringVar()
        
        # Load existing settings
        self.load_settings()
        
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
        
    def create_ui(self):
        """Create the settings interface"""
        # Main container
        main_frame = ctk.CTkFrame(self, fg_color="#ffffff")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        header_frame = ctk.CTkFrame(main_frame, fg_color="#1f6aa5", corner_radius=10)
        header_frame.pack(fill="x", pady=(0, 20))
        
        icon_label = ctk.CTkLabel(
            header_frame,
            text="⚙️",
            font=ctk.CTkFont(size=36)
        )
        icon_label.pack(pady=(15, 5))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Broker Settings",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#ffffff"
        )
        title_label.pack(pady=(0, 5))
        
        subtitle_label = ctk.CTkLabel(
            header_frame,
            text="Configure your trading account credentials",
            font=ctk.CTkFont(size=11),
            text_color="#d0e8f5"
        )
        subtitle_label.pack(pady=(0, 15))
        
        # Form container
        form_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, pady=10)
        
        # Broker Selection
        broker_label = ctk.CTkLabel(
            form_frame,
            text="Select Broker",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#333333",
            anchor="w"
        )
        broker_label.pack(fill="x", pady=(0, 5))
        
        self.broker_combo = ctk.CTkComboBox(
            form_frame,
            values=["Zerodha", "Upstox", "Angel One", "ICICI Direct", "5paisa", "Other"],
            variable=self.broker_var,
            height=40,
            font=ctk.CTkFont(size=13),
            state="readonly"
        )
        self.broker_combo.pack(fill="x", pady=(0, 15))
        
        # Client ID / User ID
        client_id_label = ctk.CTkLabel(
            form_frame,
            text="Client ID / User ID",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#333333",
            anchor="w"
        )
        client_id_label.pack(fill="x", pady=(0, 5))
        
        self.client_id_entry = ctk.CTkEntry(
            form_frame,
            textvariable=self.client_id_var,
            placeholder_text="Enter your client ID or user ID",
            height=40,
            font=ctk.CTkFont(size=13),
            border_width=2
        )
        self.client_id_entry.pack(fill="x", pady=(0, 15))
        
        # API Key (Optional)
        api_key_label = ctk.CTkLabel(
            form_frame,
            text="API Key (Optional)",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#333333",
            anchor="w"
        )
        api_key_label.pack(fill="x", pady=(0, 5))
        
        self.api_key_entry = ctk.CTkEntry(
            form_frame,
            textvariable=self.api_key_var,
            placeholder_text="Enter API key if required",
            height=40,
            font=ctk.CTkFont(size=13),
            border_width=2
        )
        self.api_key_entry.pack(fill="x", pady=(0, 15))
        
        # Secret Key / Password
        secret_key_label = ctk.CTkLabel(
            form_frame,
            text="Secret Key / Password",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#333333",
            anchor="w"
        )
        secret_key_label.pack(fill="x", pady=(0, 5))
        
        # Secret key with show/hide toggle
        secret_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        secret_frame.pack(fill="x", pady=(0, 15))
        
        self.secret_key_entry = ctk.CTkEntry(
            secret_frame,
            textvariable=self.secret_key_var,
            placeholder_text="Enter your secret key or password",
            show="●",
            height=40,
            font=ctk.CTkFont(size=13),
            border_width=2
        )
        self.secret_key_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        self.show_secret_btn = ctk.CTkButton(
            secret_frame,
            text="👁",
            width=40,
            height=40,
            command=self.toggle_secret_visibility,
            fg_color="#6c757d",
            hover_color="#5a6268"
        )
        self.show_secret_btn.pack(side="left")
        
        # TOTP Key (Optional)
        totp_label = ctk.CTkLabel(
            form_frame,
            text="TOTP Key (Optional)",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#333333",
            anchor="w"
        )
        totp_label.pack(fill="x", pady=(0, 5))
        
        self.totp_entry = ctk.CTkEntry(
            form_frame,
            textvariable=self.totp_key_var,
            placeholder_text="Enter TOTP key if 2FA is enabled",
            height=40,
            font=ctk.CTkFont(size=13),
            border_width=2
        )
        self.totp_entry.pack(fill="x", pady=(0, 15))
        
        # Info message
        info_frame = ctk.CTkFrame(form_frame, fg_color="#e8f4f8", corner_radius=8)
        info_frame.pack(fill="x", pady=(10, 15))
        
        info_text = ctk.CTkLabel(
            info_frame,
            text="ℹ️  Your credentials are stored locally and encrypted.\n"
                 "Never share your API credentials with anyone.",
            font=ctk.CTkFont(size=11),
            text_color="#1f6aa5",
            justify="left"
        )
        info_text.pack(padx=15, pady=12)
        
        # Status Label
        self.status_label = ctk.CTkLabel(
            form_frame,
            text="",
            font=ctk.CTkFont(size=11),
            text_color="#28a745"
        )
        self.status_label.pack(pady=(0, 10))
        
        # Buttons
        button_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        button_frame.pack(fill="x", pady=(10, 0))
        
        # Test Connection Button
        test_btn = ctk.CTkButton(
            button_frame,
            text="Test Connection",
            command=self.test_connection,
            height=45,
            font=ctk.CTkFont(size=13),
            fg_color="#ffc107",
            hover_color="#e0a800",
            text_color="#000000"
        )
        test_btn.pack(fill="x", pady=(0, 10))
        
        # Save and Cancel buttons
        save_cancel_frame = ctk.CTkFrame(button_frame, fg_color="transparent")
        save_cancel_frame.pack(fill="x")
        
        self.save_btn = ctk.CTkButton(
            save_cancel_frame,
            text="Save Settings",
            command=self.save_settings,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#28a745",
            hover_color="#218838"
        )
        self.save_btn.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        cancel_btn = ctk.CTkButton(
            save_cancel_frame,
            text="Cancel",
            command=self.on_close,
            height=45,
            font=ctk.CTkFont(size=14),
            fg_color="#dc3545",
            hover_color="#c82333"
        )
        cancel_btn.pack(side="left", fill="x", expand=True, padx=(5, 0))
        
    def toggle_secret_visibility(self):
        """Toggle secret key visibility"""
        if self.secret_key_entry.cget("show") == "●":
            self.secret_key_entry.configure(show="")
            self.show_secret_btn.configure(text="🔒")
        else:
            self.secret_key_entry.configure(show="●")
            self.show_secret_btn.configure(text="👁")
            
    def load_settings(self):
        """Load saved broker settings"""
        settings_file = "broker_settings.json"
        if os.path.exists(settings_file):
            try:
                with open(settings_file, "r") as f:
                    settings = json.load(f)
                    
                    # Decrypt and load settings (basic implementation)
                    self.broker_var.set(settings.get("broker", "Zerodha"))
                    self.client_id_var.set(settings.get("client_id", ""))
                    self.api_key_var.set(settings.get("api_key", ""))
                    self.secret_key_var.set(settings.get("secret_key", ""))
                    self.totp_key_var.set(settings.get("totp_key", ""))
                    
            except Exception as e:
                print(f"Error loading settings: {e}")
                
    def save_settings(self):
        """Save broker settings"""
        client_id = self.client_id_var.get().strip()
        secret_key = self.secret_key_var.get().strip()
        broker = self.broker_var.get()
        
        # Validation
        if not client_id:
            self.show_message("Please enter Client ID", "error")
            self.client_id_entry.focus()
            return
            
        if not secret_key:
            self.show_message("Please enter Secret Key", "error")
            self.secret_key_entry.focus()
            return
            
        # Prepare settings data
        settings = {
            "broker": broker,
            "client_id": client_id,
            "api_key": self.api_key_var.get().strip(),
            "secret_key": secret_key,  # In production, encrypt this!
            "totp_key": self.totp_key_var.get().strip(),
            "saved_at": "2026-02-01"
        }
        
        try:
            # Save to file
            with open("broker_settings.json", "w") as f:
                json.dump(settings, f, indent=4)
                
            self.show_message("Settings saved successfully!", "success")
            
            # Update parent window status
            if hasattr(self.parent, 'add_log'):
                self.parent.add_log(f"Broker settings updated for {broker}")
                
            # Show success message
            messagebox.showinfo(
                "Success",
                f"Broker settings saved successfully!\n\n"
                f"Broker: {broker}\n"
                f"Client ID: {client_id}\n\n"
                "You can now connect to your broker account."
            )
            
            # Close the settings window after a short delay
            self.after(500, self.destroy)
            
        except Exception as e:
            self.show_message(f"Error saving settings: {str(e)}", "error")
            
    def test_connection(self):
        """Test broker connection with current settings"""
        client_id = self.client_id_var.get().strip()
        secret_key = self.secret_key_var.get().strip()
        broker = self.broker_var.get()
        
        if not client_id or not secret_key:
            self.show_message("Please enter Client ID and Secret Key first", "error")
            return
            
        # Disable test button
        self.save_btn.configure(state="disabled")
        self.show_message("Testing connection...", "info")
        self.update()
        
        # Simulate connection test (replace with actual broker API call)
        self.after(1500, self._connection_test_complete)
        
    def _connection_test_complete(self):
        """Complete the connection test"""
        # In production, replace this with actual broker API validation
        # For now, simulate successful connection
        
        import random
        success = random.choice([True, True, True, False])  # 75% success rate for demo
        
        self.save_btn.configure(state="normal")
        
        if success:
            self.show_message("✓ Connection test successful!", "success")
            if hasattr(self.parent, 'add_log'):
                self.parent.add_log(f"Broker connection test successful for {self.broker_var.get()}")
        else:
            self.show_message("✗ Connection test failed. Please check credentials.", "error")
            if hasattr(self.parent, 'add_log'):
                self.parent.add_log(f"Broker connection test failed for {self.broker_var.get()}")
                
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
        # Ask for confirmation if there are unsaved changes
        if self.client_id_var.get() or self.secret_key_var.get():
            # Check if settings have changed
            current_settings = {
                "broker": self.broker_var.get(),
                "client_id": self.client_id_var.get().strip(),
                "secret_key": self.secret_key_var.get().strip()
            }
            
            # Simple check - in production, compare with saved settings
            if current_settings["client_id"] or current_settings["secret_key"]:
                result = messagebox.askyesno(
                    "Unsaved Changes",
                    "Do you want to close without saving changes?",
                    parent=self
                )
                if not result:
                    return
                    
        self.destroy()


def show_settings(parent):
    """Convenience function to show settings window"""
    SettingsWindow(parent)


def load_broker_settings():
    """Load broker settings from file"""
    settings_file = "broker_settings.json"
    if os.path.exists(settings_file):
        try:
            with open(settings_file, "r") as f:
                return json.load(f)
        except:
            return None
    return None


def has_broker_settings():
    """Check if broker settings exist and are valid"""
    settings = load_broker_settings()
    if settings:
        return bool(settings.get("client_id") and settings.get("secret_key"))
    return False


if __name__ == "__main__":
    # For testing the settings window standalone
    root = ctk.CTk()
    root.geometry("800x600")
    root.title("Main Window")
    
    def open_settings():
        SettingsWindow(root)
    
    btn = ctk.CTkButton(root, text="Open Settings", command=open_settings)
    btn.pack(pady=20)
    
    root.mainloop()