#!/usr/bin/env python3
"""Minimal Gradio test to diagnose issues"""

import gradio as gr

def echo(message):
    """Simple echo function"""
    return f"You said: {message}"

# Create minimal interface
with gr.Blocks() as demo:
    gr.Markdown("# Minimal Gradio Test")
    gr.Markdown("If you can see this, Gradio is working!")

    with gr.Row():
        text_input = gr.Textbox(label="Test Input", placeholder="Type something...")
        text_output = gr.Textbox(label="Output")

    submit_btn = gr.Button("Submit")
    submit_btn.click(echo, inputs=[text_input], outputs=[text_output])

if __name__ == '__main__':
    print("=" * 50)
    print("Starting minimal Gradio test...")
    print("=" * 50)
    demo.launch(server_name="127.0.0.1", server_port=7860)
