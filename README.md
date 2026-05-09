# Satellite Ground Station Software

[Placeholder for Figure 1: Ground Station Interface]

## Overview

This ground station software provides comprehensive control and monitoring capabilities for satellite operations. Built with PyQt, the application enables real-time telemetry reception, telecommand transmission, and direct satellite control through an intuitive graphical interface.

## Key Features

- **Satellite Power Management**: Remotely turn the satellite on/off
- **Telecommand Transmission**: Send commands to the STM controller board (which communicates with the onboard Raspberry Pi)
- **Real-time Telemetry Reception**: Receive and display satellite health and status data with live graphs
- **Direct Control**: Adjust satellite orientation, rotational speed, and direction
- **Mission Control**: Enable firing mechanisms, object tracking, and controller fine-tuning modes
- **Star Map Plotting**: Receive and gradually build star maps for navigation and orientation
- **Critical Information Display**: Monitor satellite performance metrics in real-time

## System Architecture

### Communication Interface
- **Protocol**: UART Bluetooth communication
- **Library**: PySerial with asynchronous operations
- **Method**: Multi-threading and async I/O for parallel send/receive operations

The software implements asynchronous communication to overcome challenges with:
- Data rate limitations (full updates every 1 second)
- Message loss prevention during UI updates
- Non-blocking serial port operations

### Telemetry Processing Pipeline

1. **Data Parsing**
   - Format: `$[module][id][value]#`
   - Uses regex pattern matching for validation
   - Discards malformed messages

2. **Dictionary Management**
   - Maintains time-series data for:
     - Current and voltage readings
     - Motor speed and angular velocity
     - IMU readings and heading
     - Satellite orientation
     - Object relative orientation

3. **Visualization**
   - Real-time graphs for key parameters (current, voltage, control response)
   - Compass display for heading and object pose tracking
   - Numerical value displays for quick reference
   - Raw telemetry feed viewer

### Command Generation

Commands can be sent via:
- Manual text entry
- GUI buttons and radio buttons (preset commands)

Command format: `$[module letter][command ID][value]#`

## Requirements

- Python 3.x
- PyQt5/PyQt6
- PySerial
- Asyncio
- Required Python packages (see `requirements.txt`)

<img src="figure1.png" alt="Ground Station Interface" width="600" height="400">

<!-- Or with a caption -->
<figure>
  <img src="figure1.png" alt="Ground Station Interface">
  <figcaption>Figure 1: Ground Station Interface</figcaption>
</figure>
