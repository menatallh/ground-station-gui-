#!/bin/bash

if [ "$0" == "$BASH_SOURCE" ]; then
    echo "ERROR: Script was executed directly! Did you mean:"
    echo "source setup.sh"
    echo "Exiting..."
    exit 1
fi
echo "Checking for virtual environment in ./ground/qt..."
if [ -d "qt" ]; then
    echo "Directory exists. Sourcing virtual environment..."
    source ./ground/qt/bin/activate
    echo "Installing/Checking dependencies..."
    pip install -q -r requirements.txt
else
    echo "Directory does not exist. Creating virtual environment..."
    python3.10 -m venv ./ground/qt
    echo "Sourcing virtual environment..."
    source ./ground/qt/bin/activate
    echo "Installing/Checking dependencies..."
    pip install -q -r requirements.txt
fi
echo "Setup done. Check ground.md for instructions to connect to FloatSat."
