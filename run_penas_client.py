#!/usr/bin/env python3
"""
Run script for CPMA Facial Recognition Client with Detail View
"""
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Change to script directory to ensure relative paths work
script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)

from src.client.penas_facial_client import main

if __name__ == "__main__":
    main()

