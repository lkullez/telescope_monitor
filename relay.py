#!/usr/bin/env python3
import argparse
import sys
import pyhid_usb_relay
import time

def main():
    parser = argparse.ArgumentParser(
        description="Control USB HID relay channels: on, off, or toggle."
    )
    parser.add_argument(
        "action",
        choices=["on", "off", "toggle"],
        help="Action to perform on the channel"
    )
    parser.add_argument(
        "channel",
        type=int,
        help="Relay channel number (1–4)"
    )
    args = parser.parse_args()

    try:
        relay = pyhid_usb_relay.find()
    except Exception as e:
        sys.exit(f"Error: could not find USB relay board ({e})")

    else:  # toggle
        relay.toggle_state(1)
        time.sleep(3)
        relay.toggle_state(1)

if __name__ == "__main__":
    main()