#!/usr/bin/env python3
"""
Reciva Radio Preset Management CLI

A utility to manage presets on Sharpfin-patched Reciva radios.
"""

import argparse
import sys
import logging
from pathlib import Path

from reciva_client import RecivaClient
from commands import list_presets, add_preset, update_preset, delete_preset
from commands import export_presets, import_presets, batch_update


def setup_logging(verbose=False):
    """Configure logging."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


def create_parser():
    """Create and return the argument parser."""
    parser = argparse.ArgumentParser(
        description='Manage presets on Reciva radios with Sharpfin',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # List all presets
  %(prog)s list --radio 192.168.1.100

  # Add a new preset
  %(prog)s add --radio 192.168.1.100 --slot 1 --name "Swiss Jazz" --url "http://stream.srg-ssr.ch/m/rsj/mp3_128"

  # Export presets to JSON
  %(prog)s export --radio 192.168.1.100 --output presets.json

  # Import presets from JSON
  %(prog)s import --radio 192.168.1.100 --file presets.json
        '''
    )

    parser.add_argument(
        '--radio',
        required=False,
        help='Radio IP address or hostname (can also set RADIO_HOST env var)'
    )
    parser.add_argument(
        '--port',
        type=int,
        default=80,
        help='Radio HTTP port (default: 80)'
    )
    parser.add_argument(
        '--username',
        default='admin',
        help='Radio admin username (default: admin)'
    )
    parser.add_argument(
        '--password',
        default='admin',
        help='Radio admin password (default: admin)'
    )
    parser.add_argument(
        '--timeout',
        type=int,
        default=30,
        help='Connection timeout in seconds (default: 30)'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose output'
    )

    subparsers = parser.add_subparsers(dest='command', help='Command to execute')

    # List command
    list_parser = subparsers.add_parser('list', help='List all presets')

    # Add command
    add_parser = subparsers.add_parser('add', help='Add a new preset')
    add_parser.add_argument('--slot', type=int, required=True, help='Preset slot (1-40)')
    add_parser.add_argument('--name', required=True, help='Preset name')
    add_parser.add_argument('--url', required=True, help='Stream URL')

    # Update command
    update_parser = subparsers.add_parser('update', help='Update an existing preset')
    update_parser.add_argument('--slot', type=int, required=True, help='Preset slot')
    update_parser.add_argument('--name', help='New preset name')
    update_parser.add_argument('--url', help='New stream URL')

    # Delete command
    delete_parser = subparsers.add_parser('delete', help='Delete a preset')
    delete_parser.add_argument('--slot', type=int, required=True, help='Preset slot')

    # Export command
    export_parser = subparsers.add_parser('export', help='Export presets to file')
    export_parser.add_argument('--output', '-o', required=True, help='Output file (json or csv)')
    export_parser.add_argument(
        '--format',
        choices=['json', 'csv'],
        help='File format (auto-detected from extension if not specified)'
    )

    # Import command
    import_parser = subparsers.add_parser('import', help='Import presets from file')
    import_parser.add_argument('--file', '-f', required=True, help='Input file (json or csv)')
    import_parser.add_argument(
        '--format',
        choices=['json', 'csv'],
        help='File format (auto-detected from extension if not specified)'
    )
    import_parser.add_argument(
        '--merge',
        action='store_true',
        help='Merge with existing presets instead of replacing'
    )

    # Batch command
    batch_parser = subparsers.add_parser('batch', help='Batch update presets from CSV')
    batch_parser.add_argument('--file', '-f', required=True, help='CSV file with presets')
    batch_parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be done without making changes'
    )

    return parser


def main():
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()

    setup_logging(args.verbose)
    logger = logging.getLogger(__name__)

    # Validate radio host
    radio_host = args.radio
    if not radio_host:
        import os
        radio_host = os.getenv('RADIO_HOST')

    if not radio_host:
        parser.error('Radio host is required. Use --radio or set RADIO_HOST environment variable.')

    # Execute command
    try:
        client = RecivaClient(
            host=radio_host,
            port=args.port,
            username=args.username,
            password=args.password,
            timeout=args.timeout
        )

        if args.command == 'list':
            return list_presets(client)
        elif args.command == 'add':
            return add_preset(client, args.slot, args.name, args.url)
        elif args.command == 'update':
            return update_preset(client, args.slot, args.name, args.url)
        elif args.command == 'delete':
            return delete_preset(client, args.slot)
        elif args.command == 'export':
            return export_presets(client, args.output, args.format)
        elif args.command == 'import':
            return import_presets(client, args.file, args.format, args.merge)
        elif args.command == 'batch':
            return batch_update(client, args.file, args.dry_run)
        else:
            parser.print_help()
            return 0

    except KeyboardInterrupt:
        logger.info('Operation cancelled by user')
        return 130
    except Exception as e:
        logger.error(f'Error: {e}')
        if args.verbose:
            logger.exception('Full traceback:')
        return 1


if __name__ == '__main__':
    sys.exit(main())
