
import os
import torch
import ffmpeg
import uuid
import socket
from flask import Flask, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from diffusers import StableDiffusionXLImg2ImgPipeline
from diffusers.utils import load_image
from PIL import Image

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
    ).to(DEVICE)
    pipe.load_ip_adapter(IP_ADAPTER_MODEL_ID, subfolder="models", weight_name="ip-adapter-plus_sdxl_vit-h.safetensors")
except Exception as e:
    print(f"CRITICAL: Could not load the AI model. The application will not work. Error: {e}")

# --- Helper Functions ---
def generate_smart_prompts(base_prompt, model_type, scenario, num_frames):
    if scenario:
        prompts = [p.strip() for p in scenario.split('.') if p.strip()][:num_frames]
    else:
        locations = ["in a sunny park", "on a busy city street", "in a modern studio"]
        actions = ["standing confidently", "walking gracefully", "posing for a photoshoot"]
        prompts = [f"{actions[i % len(actions)]} {locations[i % len(locations)]}" for i in range(num_frames)]

    while len(prompts) < num_frames:
        prompts.append(prompts[-1])
    return [f"A high-quality photo of a {model_type}, {base_prompt}, {p}" for p in prompts]

def create_video_from_frames(image_paths, output_filename):
    if not image_paths:
        raise ValueError("Image paths list cannot be empty.")

    list_file = 'file_list.txt'
    with open(list_file, 'w', encoding='utf-8') as f:
        for path in image_paths:
            f.write(f"file '{os.path.abspath(path)}'\n")
            f.write("duration 1\n") # Each frame lasts for 1 second

    (
        ffmpeg
        .input(list_file, format='concat', safe=0)
        .output(output_filename, pix_fmt='yuv420p', r=24, vcodec='libx264')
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

    image_file = request.files['image']
    model_type = request.form.get('model_type', 'woman')
    user_prompt = request.form.get('prompt', 'wearing the provided clothing')
    num_frames = int(request.form.get('num_frames', 3))
    scenario = request.form.get('scenario', '')

    session_id = str(uuid.uuid4())
    session_frame_folder = os.path.join(GENERATED_FRAMES_FOLDER, session_id)
    os.makedirs(session_frame_folder, exist_ok=True)

    filename = secure_filename(image_file.filename)
    clothing_image_path = os.path.join(UPLOAD_FOLDER, filename)
    image_file.save(clothing_image_path)

    ip_adapter_image = load_image(clothing_image_path)

    print("Step 1: Generating a base model image...")
    base_model_prompt = f"A full-body photo of a {model_type} standing against a plain background, neutral pose."
    pipe.set_ip_adapter_scale(0.0)
    base_model_image = pipe(
        prompt=base_model_prompt,
        image=Image.new('RGB', (1024, 1024), 'gray'),
        num_inference_steps=20,
        strength=1.0,
    ).images[0]

    print("Step 2: Generating video frames with virtual try-on...")
    pipe.set_ip_adapter_scale(0.7)
    prompts = generate_smart_prompts(user_prompt, model_type, scenario, num_frames)

    generated_image_paths = []
    for i, prompt in enumerate(prompts):
        print(f" - Generating frame {i+1}/{num_frames}...")
        try:
            generated_image = pipe(
                prompt=prompt,
                ip_adapter_image=ip_adapter_image,
                image=base_model_image,
                num_inference_steps=30,
                strength=0.8,
            ).images[0]

            frame_filename = f"frame_{i:03d}.png"
            frame_path = os.path.join(session_frame_folder, frame_filename)
            generated_image.save(frame_path)
            generated_image_paths.append(frame_path)
        except Exception as e:
            print(f"   Error generating frame: {e}")
            continue

    if not generated_image_paths:
        return jsonify({'error': 'Could not generate any images.'}), 500

    print("Step 3: Creating the final video...")
    video_filename = f"final_video_{session_id}.mp4"
    video_path = os.path.join(app.config['FINAL_VIDEOS_FOLDER'], video_filename)

    try:
        create_video_from_frames(generated_image_paths, video_path)
    except Exception as e:
        print(f"Error creating video: {e}")
        return jsonify({'error': 'Failed to create video.'}), 500

    video_url = f"/final_videos/{video_filename}"
    return jsonify({
        'message': 'Video generated successfully.',
        'video_url': video_url
    })

def find_free_port(start_port=5000):
    for port in range(start_port, 65535):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(('0.0.0.0', port))
                return port
            except OSError:
                continue
    raise IOError("No free ports found.")

if __name__ == '__main__':
    host = '0.0.0.0'
    port = find_free_port()
    print("============================================================")
    print(f"Starting server on http://{host}:{port}")
    print(f"Access the application at http://127.0.0.1:{port}")
    print("============================================================")
    app.run(host=host, port=port)
