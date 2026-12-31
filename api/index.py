import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))
os.chdir(ROOT_DIR)

import gradio as gr
from fastapi import FastAPI

from app import demo

app = FastAPI()
app = gr.mount_gradio_app(app, demo, path="/")
