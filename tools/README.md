# Radio Patching Tool

Automated utility for patching Reciva radios (Tangent Quattro, IPdio, etc.) with Sharpfin firmware from your PC.

## Features

- **Interactive Network Setup**: Guided configuration of network parameters
- **Network Validation**: Verify your configuration is correct before patching
- **Radio Connectivity Testing**: Ping radio to confirm it's reachable
- **Configuration Management**: Save/load configurations as JSON
- **Step-by-Step Instructions**: Detailed patching workflow guidance
- **Multi-Model Support**: Support for different radio models (Quattro, IPdio, IPdio Mini)

## Installation

Ensure Python 3.6+ is installed on your system.

### On Windows
Simply run the batch wrapper:
```bash
patch-tool.bat --help
```

### On macOS/Linux
Run the Python script directly:
```bash
python3 patch-tool.py --help
```

## Quick Start

### 1. Interactive Setup
```bash
patch-tool --setup
```
This guides you through entering your network configuration interactively.

### 2. Save Configuration
```bash
patch-tool --setup --save myradio.json
```
Saves your configuration for reuse.

### 3. Load Saved Configuration
```bash
patch-tool --load myradio.json --show
```
Displays your saved configuration.

### 4. Validate Network
```bash
patch-tool --load myradio.json --validate
```
Checks that your network configuration is valid.

### 5. Test Radio Connectivity
```bash
patch-tool --load myradio.json --test
```
Pings the radio to confirm it's reachable.

### 6. Get Patching Instructions
```bash
patch-tool --load myradio.json --show-steps
```
Displays complete step-by-step patching instructions.

## Usage Examples

### Create and validate configuration
```bash
patch-tool --setup
patch-tool --load myradio.json --validate --test
```

### List supported radio models
```bash
patch-tool --models
```

### Get patch file for specific model
```bash
patch-tool --patch quattro
patch-tool --patch ipdio
patch-tool --patch ipdio-mini
```

## Complete Patching Workflow

1. **Prepare your configuration:**
   ```bash
   patch-tool --setup --save myradio.json
   ```

2. **Validate before starting:**
   ```bash
   patch-tool --load myradio.json --validate --test
   ```

3. **Get detailed instructions:**
   ```bash
   patch-tool --load myradio.json --show-steps
   ```

4. **Follow these key steps:**
   - Configure radio network settings (Menu → Configure → Network Config)
   - Run RecivaServer on your PC with the parameters shown
   - Power cycle the radio
   - Trigger firmware update on the radio
   - Wait for patching to complete
   - Reconfigure radio back to DHCP or static IP

5. **After patching:**
   - Open web browser to radio IP
   - You should see Sharpfin interface

## Configuration File Format

Configuration is saved as JSON:

```json
{
  "pc_ip": "192.168.1.100",
  "radio_ip": "192.168.1.50",
  "gateway": "192.168.1.1",
  "netmask": "255.255.255.0",
  "dns_server": "8.8.8.8"
}
```

## Troubleshooting

### Python not found
Install Python 3.6+ from https://www.python.org/downloads/

### Cannot reach radio
- Ensure radio is powered on
- Check radio is connected to same network as PC
- Verify IP addresses are in the same subnet
- Try `--test` to diagnose connectivity

### RecivaServer not running
- Run RecivaServer as Administrator (requires admin for DNS port 53)
- Ensure port 53 (DNS) and port 80 (HTTP) are not blocked

### Patching fails
- Ensure you've configured the radio network settings correctly
- Try power cycling the radio
- Check PC firewall isn't blocking connections
- See https://github.com/jisotalo/reciva-radio-patching for more help

## Supported Radios

- Tangent Quattro (default)
- IPdio
- IPdio Mini
- Other Reciva-based radios

## References

- **Sharpfin Wiki**: https://www.sharpfin.org/
- **Radio Forum**: http://iradioforum.net/
- **Project Repo**: https://github.com/jisotalo/reciva-radio-patching

## License

MIT License - See LICENSE file

## Contributing

Contributions welcome! Please submit issues and pull requests.
