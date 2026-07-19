# Reciva Radio Preset Management CLI

A command-line utility to manage radio presets on Sharpfin-patched Reciva radios (e.g., Tangent Quattro) remotely.

## Features

- List all presets currently stored in the radio
- Add new presets to empty slots
- Update existing presets
- Delete presets
- Validate preset URLs and names
- Batch import presets from JSON/CSV files
- Export current presets to JSON/CSV

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Show help
python reciva_cli.py --help

# List all presets
python reciva_cli.py list --radio 192.168.1.100

# Add a new preset
python reciva_cli.py add --radio 192.168.1.100 --slot 1 --name "Swiss Jazz" --url "http://stream.srg-ssr.ch/m/rsj/mp3_128"

# Update an existing preset
python reciva_cli.py update --radio 192.168.1.100 --slot 2 --name "New Name" --url "http://new-stream-url.com"

# Delete a preset
python reciva_cli.py delete --radio 192.168.1.100 --slot 3

# Export presets to JSON
python reciva_cli.py export --radio 192.168.1.100 --output presets.json

# Import presets from JSON
python reciva_cli.py import --radio 192.168.1.100 --file presets.json

# Batch update presets from CSV
python reciva_cli.py batch --radio 192.168.1.100 --file presets.csv
```

## Configuration

Create a `.env` file or set environment variables:

```
RADIO_HOST=192.168.1.100
RADIO_PORT=80
RADIO_USERNAME=admin
RADIO_PASSWORD=admin
RADIO_TIMEOUT=30
```

## File Formats

### JSON Format
```json
{
  "presets": [
    {
      "slot": 1,
      "name": "Swiss Jazz",
      "url": "http://stream.srg-ssr.ch/m/rsj/mp3_128"
    },
    {
      "slot": 2,
      "name": "BBC Radio 1",
      "url": "http://bbcmedia.ic.llnwd.net/stream/bbcmedia_radio1_mf_p"
    }
  ]
}
```

### CSV Format
```csv
slot,name,url
1,Swiss Jazz,http://stream.srg-ssr.ch/m/rsj/mp3_128
2,BBC Radio 1,http://bbcmedia.ic.llnwd.net/stream/bbcmedia_radio1_mf_p
```

## Requirements

- Python 3.7+
- Sharpfin installed on the Reciva radio
- Network connectivity to the radio
- (Optional) Telnet access for advanced operations

## Platform Support

- Windows ✓
- macOS ✓
- Linux ✓

## Safety Notes

- Always test commands on a non-critical preset slot first
- The radio maintains write protection by default, ensuring stability
- Presets are validated before uploading to the radio
- A backup of current presets is recommended before batch operations

## Contributing

Bug reports and feature requests are welcome!

## License

See LICENSE file in the main repository.

## Related Resources

- [Sharpfin Wiki](https://www.sharpfin.org/)
- [iRadio Forum](http://iradioforum.net/)
- [Reciva Radio Patching Guide](../README.md)
