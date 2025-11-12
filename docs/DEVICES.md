# Device Capabilities and Specifications

This document details the capabilities, specifications, and use cases for each supported RF device.

## WiFi Pineapple Mk7

### Overview
The WiFi Pineapple Mk7 is a wireless auditing platform designed for penetration testing and security research.

### Specifications
- **Frequency Range:** 2.4 GHz and 5 GHz (dual-band)
- **Standards:** 802.11 a/b/g/n/ac
- **TX Power:** Up to 27 dBm
- **Interface:** Ethernet, WiFi, USB
- **Processor:** Dual-core 880 MHz MIPS
- **Memory:** 256 MB RAM, 32 MB Flash

### Capabilities
- WiFi network scanning and monitoring
- Rogue access point creation
- Client monitoring and tracking
- Deauthentication attacks
- DNS spoofing
- Packet capture (pcap)
- Evil portal deployment
- Man-in-the-middle attacks
- WPA/WPA2 handshake capture

### Supported Commands
- `start_ap` - Create access point
- `stop_ap` - Stop access point
- `scan_networks` - Scan for WiFi networks
- `get_clients` - List connected clients
- `start_deauth` - Start deauth attack
- `stop_deauth` - Stop deauth attack

### Use Cases
- Wireless network security assessments
- Rogue AP detection
- WiFi client security testing
- Network penetration testing
- Educational demonstrations

### Legal Considerations
- Requires authorization to test networks
- Deauth attacks may be illegal in some jurisdictions
- Must comply with local wireless regulations

---

## Yard Stick One

### Overview
Sub-1GHz transceiver for security research and testing on frequencies below 1 GHz.

### Specifications
- **Frequency Ranges:**
  - 300-348 MHz
  - 391-464 MHz
  - 782-928 MHz
- **Modulation:** ASK/OOK, FSK, GFSK, MSK
- **Data Rate:** Up to 500 kbaud
- **TX Power:** Up to +10 dBm (10 mW)
- **Interface:** USB 2.0
- **Chipset:** Texas Instruments CC1111

### Capabilities
- Sub-1GHz frequency scanning
- Signal transmission and reception
- Packet sniffing
- Replay attacks
- Signal analysis
- Custom protocol implementation
- RSSI measurement
- Frequency hopping

### Supported Commands
- `set_frequency` - Set operating frequency
- `set_modulation` - Configure modulation type
- `set_power` - Set transmission power
- `transmit` - Send data
- `receive` - Receive data
- `scan` - Frequency sweep

### Common Target Systems
- Wireless doorbells
- Garage door openers
- Tire pressure monitors
- Weather stations
- Remote controls
- IoT sensors
- Keyfobs
- Alarm systems

### Use Cases
- IoT device security testing
- RF protocol analysis
- Replay attack demonstrations
- Signal intelligence
- Vulnerability research

### Frequency Regulations
Different regions have different regulations:
- **US:** ISM bands at 315 MHz, 433 MHz, 915 MHz
- **EU:** ISM band at 433 MHz, 868 MHz
- **AU:** 433 MHz, 915 MHz

Always verify local regulations before transmission.

---

## Crazy Radio

### Overview
2.4 GHz USB radio dongle designed for communication with micro quadcopters, also useful for general 2.4 GHz research.

### Specifications
- **Frequency Range:** 2.400 - 2.525 GHz (125 MHz bandwidth)
- **Channels:** 126 channels (1 MHz spacing)
- **Modulation:** Nordic Enhanced ShockBurst protocol
- **Data Rate:** 250kbps, 1Mbps, 2Mbps
- **TX Power:** -18 dBm to 0 dBm (adjustable)
- **Interface:** USB 2.0
- **Chipset:** Nordic nRF24LU1+

### Capabilities
- 2.4 GHz frequency scanning
- Packet transmission/reception
- Channel hopping
- ACK payload
- Auto-retransmit
- CRC checking
- Address-based filtering

### Supported Commands
- `set_frequency` - Set channel/frequency
- `set_data_rate` - Set data rate (250K/1M/2M)
- `set_power` - Set TX power
- `set_address` - Set radio address
- `transmit` - Send packet
- `receive` - Receive packet

### Common Target Systems
- Wireless mice and keyboards
- Bluetooth Low Energy devices
- Zigbee devices
- Presentation clickers
- Game controllers
- Nordic nRF24-based devices

### Use Cases
- 2.4 GHz ISM band research
- Wireless peripheral security
- Protocol reverse engineering
- MouseJack vulnerability testing
- Custom wireless protocols

---

## Crazy Radio PA (Power Amplifier)

### Overview
Enhanced version of Crazy Radio with power amplifier for extended range.

### Specifications
- **Frequency Range:** 2.400 - 2.525 GHz
- **Channels:** 126 channels (1 MHz spacing)
- **Modulation:** Nordic Enhanced ShockBurst
- **Data Rate:** 250kbps, 1Mbps, 2Mbps
- **TX Power:** -18 dBm to +20 dBm (100 mW max)
- **Range:** Up to 1 km (line of sight)
- **Interface:** USB 2.0
- **Chipset:** Nordic nRF24LU1+ with PA/LNA

### Enhanced Capabilities
Everything from standard Crazy Radio, plus:
- Extended transmission range
- Improved receive sensitivity
- Higher transmission power
- Better signal-to-noise ratio
- Long-range testing

### Supported Commands
Same as Crazy Radio, with extended power range

### Use Cases
- Long-range security testing
- Drone communication research
- Extended range protocol testing
- Field operations
- Remote sensor communication

### Safety Considerations
- Higher power output requires more care
- May interfere with other 2.4 GHz devices
- Ensure compliance with local regulations
- Use appropriate antennas

---

## Device Comparison

| Feature | WiFi Pineapple | Yard Stick One | Crazy Radio | Crazy Radio PA |
|---------|---------------|----------------|-------------|----------------|
| **Frequency** | 2.4/5 GHz | 300-928 MHz | 2.4 GHz | 2.4 GHz |
| **Max Power** | 27 dBm | 10 dBm | 0 dBm | 20 dBm |
| **Range** | 300m | 100m | 50m | 1000m |
| **Modulation** | 802.11 | ASK/FSK/MSK | ShockBurst | ShockBurst |
| **Primary Use** | WiFi Security | Sub-GHz IoT | 2.4GHz Research | Long Range |
| **Price Range** | $$$ | $$ | $ | $$ |
| **Complexity** | Medium | High | Low | Low |

## Combined Use Cases

### Multi-Frequency Surveillance
Use all devices simultaneously to monitor:
- WiFi networks (Pineapple)
- Sub-1GHz sensors (Yard Stick)
- 2.4GHz peripherals (Crazy Radio)

### Comprehensive Site Survey
- WiFi infrastructure (Pineapple)
- Wireless alarms (Yard Stick)
- Wireless keyboards/mice (Crazy Radio)
- Extended range targets (Crazy Radio PA)

### IoT Security Assessment
- WiFi devices (Pineapple)
- Sub-GHz sensors (Yard Stick)
- Bluetooth/Zigbee (Crazy Radio)

### Red Team Operations
Simultaneous attacks across multiple frequency bands for comprehensive penetration testing.

## Best Practices

### General
1. Always obtain written authorization
2. Document all activities
3. Use appropriate power levels
4. Monitor for interference
5. Follow responsible disclosure

### WiFi Testing
- Obtain authorization from network owner
- Test in isolated environment when possible
- Avoid targeting production networks
- Document SSIDs and findings

### RF Testing
- Check frequency allocations
- Use minimal necessary power
- Avoid critical frequency bands
- Monitor for interference

### Legal Compliance
- Verify local regulations
- Obtain necessary licenses
- Keep records of authorization
- Follow ethical guidelines

## Further Reading

- [Yard Stick One Manual](https://greatscottgadgets.com/yardstickone/manual/)
- [WiFi Pineapple Documentation](https://docs.hak5.org/wifi-pineapple/)
- [Crazy Radio Specification](https://www.bitcraze.io/products/crazyradio-pa/)
- [RfCat Documentation](https://github.com/atlas0fd00m/rfcat)
