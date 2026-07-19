#!/usr/bin/env python3
"""
Reciva Radio Patching Tool

Automated utility for patching Reciva radios (Tangent Quattro, etc.) with Sharpfin firmware.
Handles network setup validation, radio discovery, and patching automation on the PC side.
"""

import argparse
import sys
import os
import socket
import subprocess
import json
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional, List
import ipaddress
import platform


@dataclass
class NetworkConfig:
    """Network configuration for patching."""
    pc_ip: str
    radio_ip: str
    gateway: str
    netmask: str = "255.255.255.0"
    dns_server: str = "8.8.8.8"
    
    def to_dict(self):
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data):
        return cls(**data)


class RadioPatchingTool:
    """Main tool for managing Reciva radio patching."""
    
    PATCH_FILES = {
        'ipdio': 'sharpfin-base_0.3_IPdio.patch',
        'ipdio-mini': 'sharpfin-base_0.3_IPdio.patch',
        'quattro': 'sharpfin-base_0.3.patch',
        'default': 'sharpfin-base_0.3.patch'
    }
    
    PATCHES_DIR = Path(__file__).parent / 'files' / 'RecivaServer' / 'patches'
    
    def __init__(self, config_file: Optional[str] = None):
        """Initialize the patching tool.
        
        Args:
            config_file: Path to saved configuration file
        """
        self.config: Optional[NetworkConfig] = None
        self.config_file = config_file
        
        if config_file and os.path.exists(config_file):
            self.load_config(config_file)
    
    def load_config(self, config_file: str) -> bool:
        """Load configuration from JSON file.
        
        Args:
            config_file: Path to configuration file
            
        Returns:
            True if successful
        """
        try:
            with open(config_file, 'r') as f:
                data = json.load(f)
                self.config = NetworkConfig.from_dict(data)
                print(f"✓ Loaded configuration from {config_file}")
                return True
        except Exception as e:
            print(f"✗ Error loading config: {e}", file=sys.stderr)
            return False
    
    def save_config(self, output_file: str) -> bool:
        """Save configuration to JSON file.
        
        Args:
            output_file: Path to save configuration
            
        Returns:
            True if successful
        """
        if not self.config:
            print("✗ No configuration to save", file=sys.stderr)
            return False
        
        try:
            with open(output_file, 'w') as f:
                json.dump(self.config.to_dict(), f, indent=2)
            print(f"✓ Saved configuration to {output_file}")
            return True
        except Exception as e:
            print(f"✗ Error saving config: {e}", file=sys.stderr)
            return False
    
    def get_local_ip(self) -> Optional[str]:
        """Get local machine IP address.
        
        Returns:
            IP address or None if unable to determine
        """
        try:
            # Connect to external host to determine local IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception as e:
            print(f"✗ Could not determine local IP: {e}", file=sys.stderr)
            return None
    
    def validate_network_config(self) -> bool:
        """Validate network configuration.
        
        Returns:
            True if configuration is valid
        """
        if not self.config:
            print("✗ No network configuration loaded", file=sys.stderr)
            return False
        
        errors = []
        
        # Validate IP addresses
        for label, ip in [('PC IP', self.config.pc_ip), 
                          ('Radio IP', self.config.radio_ip),
                          ('Gateway', self.config.gateway),
                          ('DNS', self.config.dns_server)]:
            try:
                ipaddress.ip_address(ip)
            except ValueError:
                errors.append(f"Invalid {label}: {ip}")
        
        # Validate netmask
        try:
            ipaddress.ip_address(self.config.netmask)
        except ValueError:
            errors.append(f"Invalid netmask: {self.config.netmask}")
        
        # Validate IPs are in same subnet
        try:
            pc_net = ipaddress.ip_network(
                f"{self.config.pc_ip}/{self.config.netmask}",
                strict=False
            )
            radio_ip = ipaddress.ip_address(self.config.radio_ip)
            if radio_ip not in pc_net:
                errors.append(
                    f"Radio IP {self.config.radio_ip} not in PC network "
                    f"{pc_net}"
                )
        except Exception as e:
            errors.append(f"Network validation error: {e}")
        
        if errors:
            for error in errors:
                print(f"✗ {error}", file=sys.stderr)
            return False
        
        print("✓ Network configuration is valid")
        return True
    
    def test_radio_connectivity(self, timeout: int = 3) -> bool:
        """Test connectivity to radio.
        
        Args:
            timeout: Timeout in seconds
            
        Returns:
            True if radio is reachable
        """
        if not self.config:
            print("✗ No network configuration loaded", file=sys.stderr)
            return False
        
        try:
            # Try to ping radio
            param = "-n" if platform.system().lower() == "windows" else "-c"
            result = subprocess.run(
                ["ping", param, "1", self.config.radio_ip],
                capture_output=True,
                timeout=timeout
            )
            
            if result.returncode == 0:
                print(f"✓ Radio at {self.config.radio_ip} is reachable")
                return True
            else:
                print(f"✗ Radio at {self.config.radio_ip} is not responding to ping",
                      file=sys.stderr)
                return False
        except Exception as e:
            print(f"✗ Connectivity test failed: {e}", file=sys.stderr)
            return False
    
    def get_patch_file(self, radio_model: str = 'default') -> Optional[Path]:
        """Get patch file for radio model.
        
        Args:
            radio_model: Radio model (ipdio, ipdio-mini, quattro, default)
            
        Returns:
            Path to patch file or None if not found
        """
        patch_name = self.PATCH_FILES.get(
            radio_model.lower(),
            self.PATCH_FILES['default']
        )
        
        patch_path = self.PATCHES_DIR / patch_name
        
        if not patch_path.exists():
            print(f"✗ Patch file not found: {patch_path}", file=sys.stderr)
            return None
        
        print(f"✓ Using patch: {patch_name}")
        return patch_path
    
    def configure_interactive(self):
        """Configure network settings interactively."""
        print("\n=== Reciva Radio Patching Setup ===\n")
        
        # Get PC IP
        detected_ip = self.get_local_ip()
        pc_ip_prompt = f"PC IP address [{detected_ip}]: "
        pc_ip = input(pc_ip_prompt).strip() or detected_ip
        
        # Get radio IP
        radio_ip = input("Radio IP address [192.168.5.25]: ").strip() or "192.168.5.25"
        
        # Get gateway
        gateway_prompt = "Gateway/Router IP [192.168.5.1]: "
        gateway = input(gateway_prompt).strip() or "192.168.5.1"
        
        # Get netmask
        netmask = input("Netmask [255.255.255.0]: ").strip() or "255.255.255.0"
        
        # Get DNS
        dns = input("DNS Server [8.8.8.8]: ").strip() or "8.8.8.8"
        
        self.config = NetworkConfig(
            pc_ip=pc_ip,
            radio_ip=radio_ip,
            gateway=gateway,
            netmask=netmask,
            dns_server=dns
        )
        
        print("\n✓ Configuration created")
        self.show_config()
    
    def show_config(self):
        """Display current configuration."""
        if not self.config:
            print("✗ No configuration loaded", file=sys.stderr)
            return
        
        print("\n=== Current Network Configuration ===")
        print(f"PC IP:       {self.config.pc_ip}")
        print(f"Radio IP:    {self.config.radio_ip}")
        print(f"Gateway:     {self.config.gateway}")
        print(f"Netmask:     {self.config.netmask}")
        print(f"DNS Server:  {self.config.dns_server}")
        print()
    
    def show_instructions(self):
        """Show step-by-step patching instructions."""
        print("""
=== Reciva Radio Patching Steps ===

1. PREPARE RADIO
   - Connect radio to your LAN/WLAN network
   - Navigate: Menu → Configure → Network Config → Edit Config
   - Disable DHCP
   - Set IP to: """ + (self.config.radio_ip if self.config else "192.168.5.25") + """
   - Set Netmask: """ + (self.config.netmask if self.config else "255.255.255.0") + """
   - Set Gateway: """ + (self.config.gateway if self.config else "192.168.5.1") + """
   - Set DNS Server: """ + (self.config.pc_ip if self.config else "192.168.5.16") + """

2. PREPARE PC
   - Run RecivaServer/server.exe as Administrator
   - Settings:
     * Patch file: sharpfin-base_0.3.patch (for Quattro, etc.)
     * DNS server: 8.8.8.8
     * Own IP: """ + (self.config.pc_ip if self.config else "192.168.5.16") + """
     * Full DNS redirect: CHECK this!
   - Click "Start" to begin listening

3. POWER CYCLE RADIO
   - Unplug power cable from radio
   - Wait 5 seconds
   - Plug back in

4. TRIGGER UPDATE ON RADIO
   - Navigate: Menu → Configure → Upgrade Firmware
   - Watch RecivaServer log for requests
   - Answer YES to confirmation

5. WAIT FOR PATCHING
   - Watch radio screen for patching progress
   - This may take several minutes
   - Radio will reboot automatically when done

6. CONFIGURE NETWORK
   - Set radio back to: Menu → Configure → Network Config
   - Switch to DHCP: YES (or set static IP if preferred)
   - Note the new radio IP address

7. ACCESS SHARPFIN
   - Open web browser
   - Navigate to http://<radio-ip>
   - You should see Sharpfin interface
        """)
    
    def list_models(self):
        """List available radio models."""
        print("\nSupported radio models:")
        for model in self.PATCH_FILES:
            print(f"  - {model}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Reciva Radio Patching Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s --setup                    Interactive network setup
  %(prog)s --setup --save config.json Save configuration
  %(prog)s --load config.json --validate
  %(prog)s --load config.json --test  Test radio connectivity
  %(prog)s --load config.json --show-steps
        '''
    )
    
    parser.add_argument('--setup', action='store_true',
                       help='Interactive network configuration')
    parser.add_argument('--load', type=str,
                       help='Load configuration from file')
    parser.add_argument('--save', type=str,
                       help='Save configuration to file')
    parser.add_argument('--show', action='store_true',
                       help='Show current configuration')
    parser.add_argument('--validate', action='store_true',
                       help='Validate network configuration')
    parser.add_argument('--test', action='store_true',
                       help='Test radio connectivity')
    parser.add_argument('--show-steps', action='store_true',
                       help='Show patching instructions')
    parser.add_argument('--models', action='store_true',
                       help='List supported radio models')
    parser.add_argument('--patch', type=str,
                       help='Get patch file for radio model')
    
    args = parser.parse_args()
    
    tool = RadioPatchingTool(args.load)
    
    # Interactive setup
    if args.setup:
        tool.configure_interactive()
        if args.save:
            tool.save_config(args.save)
        return 0
    
    # Show configuration
    if args.show:
        tool.show_config()
    
    # Validate configuration
    if args.validate:
        if not tool.validate_network_config():
            return 1
    
    # Test radio connectivity
    if args.test:
        if not tool.test_radio_connectivity():
            return 1
    
    # Show patching steps
    if args.show_steps:
        tool.show_instructions()
    
    # List models
    if args.models:
        tool.list_models()
    
    # Get patch file
    if args.patch:
        patch = tool.get_patch_file(args.patch)
        if patch:
            print(f"Patch file: {patch}")
        else:
            return 1
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
