"""
Command implementations for Reciva CLI.
"""

import json
import csv
import logging
from pathlib import Path
from typing import Optional

from reciva_client import RecivaClient, RecivaClientError, ValidationError


logger = logging.getLogger(__name__)


def list_presets(client: RecivaClient) -> int:
    """List all presets."""
    try:
        presets = client.get_presets()

        if not presets:
            print('No presets found.')
            return 0

        print(f'\n{"Slot":<6} {"Name":<30} {"URL":<50}')
        print('-' * 90)

        for slot in sorted(presets.keys()):
            preset = presets[slot]
            name = preset.get('name', 'N/A')[:28]
            url = preset.get('url', 'N/A')[:48]
            print(f'{slot:<6} {name:<30} {url:<50}')

        print(f'\nTotal: {len(presets)} presets')
        return 0

    except RecivaClientError as e:
        logger.error(f'Failed to list presets: {e}')
        return 1


def add_preset(client: RecivaClient, slot: int, name: str, url: str) -> int:
    """Add a new preset."""
    try:
        client.add_preset(slot, name, url)
        print(f'✓ Added preset "{name}" to slot {slot}')
        return 0
    except (ValidationError, RecivaClientError) as e:
        logger.error(f'Failed to add preset: {e}')
        return 1


def update_preset(
    client: RecivaClient,
    slot: int,
    name: Optional[str] = None,
    url: Optional[str] = None
) -> int:
    """Update an existing preset."""
    try:
        client.update_preset(slot, name, url)
        print(f'✓ Updated preset in slot {slot}')
        return 0
    except (ValidationError, RecivaClientError) as e:
        logger.error(f'Failed to update preset: {e}')
        return 1


def delete_preset(client: RecivaClient, slot: int) -> int:
    """Delete a preset."""
    try:
        client.delete_preset(slot)
        print(f'✓ Deleted preset from slot {slot}')
        return 0
    except RecivaClientError as e:
        logger.error(f'Failed to delete preset: {e}')
        return 1


def export_presets(client: RecivaClient, output: str, format: Optional[str] = None) -> int:
    """Export presets to a file."""
    try:
        presets = client.get_presets()

        # Auto-detect format if not specified
        if not format:
            if output.endswith('.json'):
                format = 'json'
            elif output.endswith('.csv'):
                format = 'csv'
            else:
                logger.error('Could not determine output format. Use .json or .csv extension.')
                return 1

        output_path = Path(output)

        if format == 'json':
            data = {
                'presets': [
                    {
                        'slot': slot,
                        'name': preset.get('name', ''),
                        'url': preset.get('url', '')
                    }
                    for slot, preset in sorted(presets.items())
                ]
            }
            with output_path.open('w') as f:
                json.dump(data, f, indent=2)

        elif format == 'csv':
            with output_path.open('w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['slot', 'name', 'url'])
                for slot, preset in sorted(presets.items()):
                    writer.writerow([
                        slot,
                        preset.get('name', ''),
                        preset.get('url', '')
                    ])

        print(f'✓ Exported {len(presets)} presets to {output}')
        return 0

    except Exception as e:
        logger.error(f'Failed to export presets: {e}')
        return 1


def import_presets(
    client: RecivaClient,
    file: str,
    format: Optional[str] = None,
    merge: bool = False
) -> int:
    """Import presets from a file."""
    try:
        file_path = Path(file)

        if not file_path.exists():
            logger.error(f'File not found: {file}')
            return 1

        # Auto-detect format if not specified
        if not format:
            if file.endswith('.json'):
                format = 'json'
            elif file.endswith('.csv'):
                format = 'csv'
            else:
                logger.error('Could not determine file format. Use .json or .csv extension.')
                return 1

        presets_to_add = []

        if format == 'json':
            with file_path.open('r') as f:
                data = json.load(f)
                for preset in data.get('presets', []):
                    presets_to_add.append({
                        'slot': preset['slot'],
                        'name': preset['name'],
                        'url': preset['url']
                    })

        elif format == 'csv':
            with file_path.open('r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    presets_to_add.append({
                        'slot': int(row['slot']),
                        'name': row['name'],
                        'url': row['url']
                    })

        # Add presets to radio
        successful = 0
        failed = 0

        for preset in presets_to_add:
            try:
                client.add_preset(preset['slot'], preset['name'], preset['url'])
                successful += 1
            except (ValidationError, RecivaClientError) as e:
                logger.warning(f'Failed to add preset slot {preset["slot"]}: {e}')
                failed += 1

        print(f'✓ Imported {successful} presets')
        if failed > 0:
            print(f'⚠ Failed to import {failed} presets')

        return 0 if failed == 0 else 1

    except Exception as e:
        logger.error(f'Failed to import presets: {e}')
        return 1


def batch_update(client: RecivaClient, file: str, dry_run: bool = False) -> int:
    """Batch update presets from CSV file."""
    try:
        file_path = Path(file)

        if not file_path.exists():
            logger.error(f'File not found: {file}')
            return 1

        updates = []

        with file_path.open('r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                updates.append({
                    'slot': int(row['slot']),
                    'name': row.get('name'),
                    'url': row.get('url')
                })

        if dry_run:
            print('DRY RUN - The following changes would be made:')
            print(f'{"Slot":<6} {"Action":<15} {"Name":<30} {"URL":<40}')
            print('-' * 95)
            for update in updates:
                action = 'Update' if update['name'] or update['url'] else 'Skip'
                name = update['name'][:28] if update['name'] else 'N/A'
                url = update['url'][:38] if update['url'] else 'N/A'
                print(f'{update["slot"]:<6} {action:<15} {name:<30} {url:<40}')
            print(f'\nWould update {len(updates)} presets')
            return 0

        # Perform actual updates
        successful = 0
        failed = 0

        for update in updates:
            try:
                client.update_preset(update['slot'], update['name'], update['url'])
                successful += 1
            except (ValidationError, RecivaClientError) as e:
                logger.warning(f'Failed to update preset slot {update["slot"]}: {e}')
                failed += 1

        print(f'✓ Updated {successful} presets')
        if failed > 0:
            print(f'⚠ Failed to update {failed} presets')

        return 0 if failed == 0 else 1

    except Exception as e:
        logger.error(f'Failed to batch update: {e}')
        return 1
