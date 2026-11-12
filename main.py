#!/usr/bin/env python3
"""Neapolitan Pizza Dough Calculator for Caputo Nuvola flour."""

import os
import sys

# Ensure local directory is on python path when run as script
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from pizza_calculator.gui import run_gui

if __name__ == "__main__":
    run_gui()
