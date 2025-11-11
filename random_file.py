#!/usr/bin/env python3
"""
A random Python file with some useful functions
"""

import random
import datetime

def generate_random_number(min_val=1, max_val=100):
    """Generate a random number between min_val and max_val"""
    return random.randint(min_val, max_val)

def get_current_timestamp():
    """Get current date and time"""
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def main():
    print("Welcome to the Random File!")
    print(f"Current time: {get_current_timestamp()}")
    print(f"Random number (1-100): {generate_random_number()}")
    print(f"Random number (1-1000): {generate_random_number(1, 1000)}")

if __name__ == "__main__":
    main()

