import os

desktop = os.path.join(os.path.expanduser("~"), "Desktop", "data")

if not os.path.exists(desktop):
    os.makedirs(desktop)