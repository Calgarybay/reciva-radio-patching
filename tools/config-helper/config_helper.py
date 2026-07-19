#!/usr/bin/env python3
"""
Reciva Radio Configuration Helper

A utility to assist with configuring Tangent Quattro and other Reciva radios
patched with Sharpfin firmware. Supports:
- Reading and modifying configuration files
- Managing network settings
- Handling radio configurations via telnet
"""

import argparse
import sys
import os
from pathlib import Path


class ConfigHelper:
    """Helper class for managing Reciva radio configurations."""
    
    # Useful configs for Tangent Quattro (config931.txt)
    USEFUL_CONFIGS = {
        'wifi-standby-power': {
            'name': 'Keep WiFi powered in standby',
            'description': 'Faster reconnect when waking up; fixes random wifi issues',
            'option': 'wifi-standby-power-menu',
            'value': 'on'
        },
        'max-presets': {
            'name': 'Increase preset count',
            'description': 'Allows more than 6 presets (up to 40 tested)',
            'option': 'max-presets',
            'value': '40'
        },
        'presets-menu': {
            'name': 'Show presets in menu',
            'description': 'Display presets 7-12 under Menu > Stations',
            'option': 'presets-as-menu-items',
            'value': 'on'
        },
        'reply-exit': {
            'name': 'Reply button exits text input',
            'description': 'Pressing Reply accepts text entry (like keyboard END)',
            'option': 'reply-button-exits-spinner',
            'value': 'on'
        }
    }
    
    def __init__(self, config_file=None):
        """Initialize the configuration helper.
        
        Args:
            config_file: Path to a config file (configXXXX.txt)
        """
        self.config_file = config_file
        self.config_data = {}
        if config_file and os.path.exists(config_file):
            self.load_config(config_file)
    
    def load_config(self, config_file):
        """Load configuration from file.
        
        Args:
            config_file: Path to configuration file
        """
        try:
            with open(config_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        if ':' in line:
                            key, value = line.split(':', 1)
                            self.config_data[key.strip()] = value.strip()
            print(f"✓ Loaded config from {config_file}")
            print(f"  Found {len(self.config_data)} options")
        except Exception as e:
            print(f"✗ Error loading config: {e}", file=sys.stderr)
    
    def save_config(self, output_file=None):
        """Save configuration to file.
        
        Args:
            output_file: Path to save config (defaults to loaded file)
        """
        if not output_file and self.config_file:
            output_file = self.config_file
        
        if not output_file:
            print("✗ No output file specified", file=sys.stderr)
            return False
        
        try:
            with open(output_file, 'w') as f:
                for key, value in self.config_data.items():
                    f.write(f"{key}: {value}\n")
            print(f"✓ Saved config to {output_file}")
            return True
        except Exception as e:
            print(f"✗ Error saving config: {e}", file=sys.stderr)
            return False
    
    def set_option(self, option, value):
        """Set a configuration option.
        
        Args:
            option: Option name
            value: Option value
        """
        self.config_data[option] = value
        print(f"✓ Set {option} = {value}")
    
    def get_option(self, option):
        """Get a configuration option value.
        
        Args:
            option: Option name
            
        Returns:
            Option value or None if not found
        """
        return self.config_data.get(option)
    
    def list_useful_configs(self):
        """Display list of useful configuration options."""
        print("\nUseful Configurations for Tangent Quattro:")
        print("=" * 60)
        for key, config in self.USEFUL_CONFIGS.items():
            print(f"\n{config['name']}")
            print(f"  ID: {key}")
            print(f"  Option: {config['option']}")
            print(f"  Default: {config['value']}")
            print(f"  Description: {config['description']}")
    
    def apply_useful_config(self, config_key):
        """Apply a predefined useful configuration.
        
        Args:
            config_key: Key from USEFUL_CONFIGS
            
        Returns:
            True if successful
        """
        if config_key not in self.USEFUL_CONFIGS:
            print(f"✗ Unknown config: {config_key}", file=sys.stderr)
            print(f"  Available: {', '.join(self.USEFUL_CONFIGS.keys())}", file=sys.stderr)
            return False
        
        config = self.USEFUL_CONFIGS[config_key]
        self.set_option(config['option'], config['value'])
        return True
    
    def show_current_config(self):
        """Display current configuration."""
        if not self.config_data:
            print("No configuration loaded")
            return
        
        print("\nCurrent Configuration:")
        print("=" * 60)
        for key, value in sorted(self.config_data.items()):
            print(f"{key}: {value}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Reciva Radio Configuration Helper',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s --list-configs          Show useful configurations
  %(prog)s --load config931.txt    Load configuration file
  %(prog)s --load config931.txt --set option-name "value"
  %(prog)s --load config931.txt --apply wifi-standby-power --save
        '''
    )
    
    parser.add_argument('--load', type=str, 
                       help='Load configuration file (e.g., config931.txt)')
    parser.add_argument('--list-configs', action='store_true',
                       help='List useful configuration options')
    parser.add_argument('--show', action='store_true',
                       help='Show current configuration')
    parser.add_argument('--set', nargs=2, metavar=('OPTION', 'VALUE'),
                       help='Set a configuration option')
    parser.add_argument('--apply', type=str,
                       help='Apply a predefined useful configuration')
    parser.add_argument('--save', type=str, nargs='?', const=True,
                       help='Save configuration to file (optional: specify output file)')
    
    args = parser.parse_args()
    
    helper = None
    
    # Load config if specified
    if args.load:
        helper = ConfigHelper(args.load)
    else:
        helper = ConfigHelper()
    
    # List useful configs
    if args.list_configs:
        helper.list_useful_configs()
    
    # Set option
    if args.set:
        if not helper.config_file and not args.load:
            print("✗ Please load a configuration file first (--load)", file=sys.stderr)
            return 1
        helper.set_option(args.set[0], args.set[1])
    
    # Apply predefined config
    if args.apply:
        if not helper.config_file and not args.load:
            print("✗ Please load a configuration file first (--load)", file=sys.stderr)
            return 1
        if not helper.apply_useful_config(args.apply):
            return 1
    
    # Show current config
    if args.show or (args.load and not args.set and not args.apply):
        helper.show_current_config()
    
    # Save config
    if args.save:
        output_file = args.save if args.save is not True else None
        if not helper.save_config(output_file):
            return 1
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
