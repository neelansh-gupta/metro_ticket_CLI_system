# 🚇 Metro Ticket CLI System

An intuitive command-line metro ticketing system that helps you navigate through the city's metro network with ease. The system features color-coded visualization, automatic route planning, and a simple interface for managing tickets.

## ✨ Key Features

- 🎫 **Smart Ticketing**: Purchase tickets between any stations with automatic:
  - Shortest route calculation
  - Fare computation (Rs. 10 per station)
  - Line change instructions

- 🗺️ **Interactive Visualization**: 
  - Color-coded metro map (Red, Blue, Green lines)
  - Clear station connections
  - Visual representation of interchanges

- 📱 **User Management**:
  - Automatic user registration
  - Personal ticket history
  - Journey tracking

- 💾 **Data Persistence**:
  - Reliable CSV-based storage
  - Easy backup and restore
  - Data integrity maintenance

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.x
- Package dependencies:
  ```bash
  pip install networkx matplotlib
  ```

### 2. Initial Setup
1. Clone or download the repository
2. Run the reset script for fresh data:
   ```bash
   python reset_csvs.py
   ```

### 3. Launch the Application
```bash
python main.py
```

## 📱 Usage Guide

### Main Menu
```
1. Show stations    - View all available metro stations
2. Buy ticket      - Purchase a new journey ticket
3. Show my tickets - View your ticket history
4. Visualize map   - See the interactive metro map
0. Exit           - Close the application
```

### How to Buy a Ticket
1. Select option `2`
2. Enter your name (new users will be auto-registered)
3. Type origin station name
4. Type destination station name
5. Receive your ticket with:
   - Unique ticket ID
   - Total fare
   - Step-by-step journey instructions

### Viewing Your Tickets
1. Select option `3`
2. Enter your name
3. See all your tickets with:
   - Ticket IDs
   - Journey details
   - Prices
   - Complete route instructions

## 📊 Data Structure

### stations.csv
```csv
name,lines,neighbours
A,Red,B:Red;C:Blue
B,Red;Blue,A:Red;C:Blue;D:Red
...
```

| Field | Description |
|-------|-------------|
| name | Station identifier |
| lines | Connected metro lines (;-separated) |
| neighbours | Connected stations with lines (format: Station:Line) |

### users.csv
Simple user registry with usernames

### tickets.csv
Comprehensive ticket database with journey details

## 🛠️ Maintenance

### Reset Data
To start fresh or reset to default configuration:
```bash
python reset_csvs.py
```

### Sample Journey
```
Ticket purchased! ID: 5b0bcfa9-3e7f-4714-9ec7-b6cf7adf4e98
Price: Rs. 20

Instructions:
- Go to B via Red line
- Go to D via Red line
```

## 🌈 Visual Features

The metro map visualization includes:
- 🔴 Red Line
- 🔵 Blue Line
- 💚 Green Line
- Clear station labels
- Interchange indicators
- Line connection details

## 🤝 Support

For issues, questions, or suggestions:
1. Check the documentation above
2. Run `reset_csvs.py` if encountering data issues
3. Ensure all dependencies are installed correctly

---
