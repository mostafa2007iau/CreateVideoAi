
import os
import torch
import ffmpeg
import uuid
from flask import Flask, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from diffusers import StableDiffusionXLImg2ImgPipeline, DDIMScheduler
from diffusers.utils import load_image
from PIL import Image
import numpy as np

# --- Configuration ---
BASE_MODEL_ID = "stabilityai/stable-diffusion-xl-refiner-1.0"
IP_ADAPTER_MODEL_ID = "h94/ip-adapter-plus_sdxl_vit-h"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
UPLOAD_FOLDER = 'uploads'
GENERATED_FRAMES_FOLDER = 'generated_frames'
FINAL_VIDEOS_FOLDER = 'final_videos'

# --- Flask App Initialization ---
app = Flask(__name__, static_folder='../frontend')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['GENERATED_FRAMES_FOLDER'] = GENERATED_FRAMES_FOLDER
app.config['FINAL_VIDEOS_FOLDER'] = FINAL_VIDEOS_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(GENERATED_FRAMES_FOLDER, exist_ok=True)
os.makedirs(FINAL_VIDEOS_FOLDER, exist_ok=True)

# --- AI Model Loading ---
pipe = None
try:
    pipe = StableDiffusionXLImg2ImgPipeline.from_pretrained(
        BASE_MODEL_ID,
        torch_dtype=torch.float16,
        variant="fp16",
        use_safetensors=True
    ).to(DEVICE)
    pipe.load_ip_adapter(IP_ADAPTER_MODEL_ID, subfolder="models", weight_name="ip-adapter-plus_sdxl_vit-h.safetensors")
    pipe.set_ip_adapter_scale(0.7) # Adjust strength of the IP-Adapter
except Exception as e:
    print(f"CRITICAL: Could not load the AI model. The application will not work. Error: {e}")

# --- Helper Functions ---
def generate_smart_prompts(base_prompt, model_type, scenario, num_frames):
    """Generates a list of prompts for each frame based on a scenario."""
    if scenario:
        prompts = [p.strip() for p in scenario.split('.') if p.strip()][:num_frames]
    else:
        locations = ["in a sunny park", "on a busy city street", "in a modern studio"]
        actions = ["standing confidently", "walking gracefully", "posing for a photoshoot"]
        prompts = [f"{actions[i % len(actions)]} {locations[i % len(locations)]}" for i in range(num_frames)]

    while len(prompts) < num_frames:
        prompts.append(prompts[-1])
    return [f"A photo of a {model_type}, {base_prompt}, {p}" for p in prompts]

def create_video_from_frames(image_paths, output_filename, frame_rate=1):
    """Creates a video from a list of images using ffmpeg."""
    if not image_paths:
        raise ValueError("Image paths list cannot be empty.")

    # Use a text file for inputs to handle special characters in filenames
    list_file = 'file_list.txt'
    with open(list_file, 'w') as f:
        for path in image_paths:
            f.write(f"file '{os.path.abspath(path)}'\n")
            f.write(f"duration {1/frame_rate}\n")

    (
        ffmpeg
        .input(list_file, format='concat', safe=0)
        .output(output_filename, pix_fmt='yuv420p', r=24)
        .run(overwrite_output=True, quiet=True)
    )
    os.remove(list_file)

# --- API Endpoints ---
@app.route('/')
def serve_index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/final_videos/<filename>')
def serve_video(filename):
    return send_from_directory(app.config['FINAL_VIDEOS_FOLDER'], filename)

@app.route('/api/generate', methods=['POST'])
def generate_video_endpoint():
    if not pipe:
        return jsonify({'error': 'AI model is not available. Check server logs.'}), 503

    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400

    image_file = request.files['image']
    model_type = request.form.get('model_type', 'woman')
    user_prompt = request.form.get('prompt', 'wearing the provided clothing')
    num_frames = int(request.form.get('num_frames', 3))
    scenario = request.form.get('scenario', '')

    session_id = str(uuid.uuid4())
    session_frame_folder = os.path.join(GENERATED_FRAMES_FOLDER, session_id)
    os.makedirs(session_frame_folder, exist_ok=True)

    filename = secure_filename(image_file.filename)
    original_image_path = os.path.join(UPLOAD_FOLDER, filename)
    image_file.save(original_image_path)

    # Load the clothing image for the IP-Adapter
    ip_adapter_image = load_image(original_image_path)

    prompts = generate_smart_prompts(user_prompt, model_type, scenario, num_frames)

    generated_image_paths = []
    for i, prompt in enumerate(prompts):
        print(f"Generating frame {i+1}/{num_frames} with prompt: {prompt}")
        try:
            # Generate image using text prompt and the clothing image
            generated_image = pipe(
                prompt=prompt,
                ip_adapter_image=ip_adapter_image,
                image=ip_adapter_image, # Also use as initial image for img2img
                num_inference_steps=30,
                strength=0.8,
            ).images[0]

            frame_filename = f"frame_{i:03d}.png"
            frame_path = os.path.join(session_frame_folder, frame_filename)
            generated_image.save(frame_path)
            generated_image_paths.append(frame_path)
        except Exception as e:
            print(f"Error generating image: {e}")
            continue

    if len(generated_image_paths) < 1:
        return jsonify({'error': 'Could not generate any images.'}), 500

    video_filename = f"final_video_{session_id}.mp4"
    video_path = os.path.join(app.config['FINAL_VIDEOS_FOLDER'], video_filename)

    try:
        # Prepend original image to have a starting point, if desired
        all_frames = [original_image_path] + generated_image_paths
        create_video_from_frames(all_frames, video_path)
    except Exception as e:
        print(f"Error creating video: {e}")
        return jsonify({'error': 'Failed to create video.'}), 500

    video_url = f"/final_videos/{video_filename}"
    return jsonify({
        'message': 'Video generated successfully.',
        'video_url': video_url
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
