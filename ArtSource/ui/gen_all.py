"""Regenerate all UI / icon / card / background art. Run: python gen_all.py"""
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
for s in ('gen_ui_kit.py', 'gen_icons.py', 'gen_cards.py', 'gen_bg.py', 'check_assets.py'):
    print('==', s)
    subprocess.check_call([sys.executable, os.path.join(here, s)])
