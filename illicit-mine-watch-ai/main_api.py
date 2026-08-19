from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
import torch
import torchvision.transforms as transforms
from PIL import Image
import io
import numpy as np

# Import your actual model
from ctmnet import CTMNet

app = FastAPI(title="Illicit Mine Watch AI Engine")

# CORS FIX: Allows React to talk to Python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 1. Load the Model into Memory
print("Waking up CTMNet AI Engine...")
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model = CTMNet().to(device)
model.load_state_dict(torch.load('ctmnet_weights_epoch_100.pth', map_location=device, weights_only=True))
model.eval()
print("Engine Ready.")

# --- THE FIX 1: AI COLOR NORMALIZATION ---
transform = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]) # Critical for AI vision!
])

@app.post("/scan/")
async def run_scan(t1_image: UploadFile = File(...), t2_image: UploadFile = File(...)):
    print("\n--- NEW SCAN INITIATED ---")
    
    t1_bytes = await t1_image.read()
    t2_bytes = await t2_image.read()
    
    img_t1 = Image.open(io.BytesIO(t1_bytes)).convert("RGB")
    img_t2 = Image.open(io.BytesIO(t2_bytes)).convert("RGB")
    
    # Save original size so we can stretch the mask back out
    original_size = img_t1.size 
    
    t1_tensor = transform(img_t1).unsqueeze(0).to(device)
    t2_tensor = transform(img_t2).unsqueeze(0).to(device)
    
    # --- CIRCUIT BREAKER: Identical Image Check ---
    # If a user accidentally uploads the exact same file twice, return a blank mask instantly.
    if torch.allclose(t1_tensor, t2_tensor, atol=1e-4):
        print("Circuit Breaker Activated: Images are identical. Returning clear mask.")
        blank_overlay = np.zeros((original_size[1], original_size[0], 4), dtype=np.uint8)
        img_byte_arr = io.BytesIO()
        Image.fromarray(blank_overlay).save(img_byte_arr, format='PNG')
        return Response(content=img_byte_arr.getvalue(), media_type="image/png")

    # Run the AI Prediction
    with torch.no_grad():
        raw_logits = model(t1_tensor, t2_tensor)
        probabilities = torch.sigmoid(raw_logits)
        
        # --- THE NOISE FIX: Increased Threshold ---
        # Only flag pixels if the AI is 85% confident it's a massive change.
        predicted_mask = (probabilities > 0.85).float().squeeze().cpu().numpy()
        
    # Debugging printout
    pixels_found = np.sum(predicted_mask == 1)
    print(f"AI Math Complete. Detected {pixels_found} anomaly pixels out of 65536.")
        
    h, w = predicted_mask.shape
    overlay = np.zeros((h, w, 4), dtype=np.uint8)
    
    # Make the green super vibrant (Alpha 200)
    overlay[predicted_mask == 1] = [0, 255, 0, 200] 
    
    mask_image = Image.fromarray(overlay)
    
    # --- THE FIX 2: UPSCALING ---
    # Resize the 256x256 AI output back to your 1024x1024 original image size
    mask_image = mask_image.resize(original_size, Image.NEAREST)
    
    # Package for React
    img_byte_arr = io.BytesIO()
    mask_image.save(img_byte_arr, format='PNG')
    
    print("Transmitting mask to React Dashboard...")
    return Response(content=img_byte_arr.getvalue(), media_type="image/png")