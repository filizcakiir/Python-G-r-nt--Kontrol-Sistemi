#!/bin/bash

echo "Checking connected devices..."

# Check USB keyboard
if lsusb | grep -q "Keyboard"; then
    echo "USB keyboard is connected."
else
    echo "USB keyboard is not connected."
fi

# Check USB mouse
if lsusb | grep -q "SiliconWin mouse"; then
    echo "USB mouse is connected."
else
    echo "USB mouse is not connected."
fi

# Check CSI camera
#if vcgencmd get_camera | grep -q "detected=1"; then
#    echo "CSI camera is connected."
#else
#    echo "CSI camera is not connected."
#fi
