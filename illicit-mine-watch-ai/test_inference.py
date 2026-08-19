import torch
import matplotlib.pyplot as plt
import numpy as np
from torch.utils.data import DataLoader
from torchvision import transforms

from dataset import WHUCDDataset
from ctmnet import CTMNet

def run_epoch_100_inference():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"--- Running Epoch 100 Inference on: {device} ---")

    print("Loading AI Model and Weights...")
    model = CTMNet().to(device)
    
    # Pointing specifically to your finished 100-epoch weights
    weight_file = "ctmnet_weights_epoch_100.pth"
    
    try:
        model.load_state_dict(torch.load(weight_file, map_location=device))
        print(f"Successfully loaded {weight_file}!")
    except FileNotFoundError:
        print(f"ERROR: Could not find '{weight_file}'. Make sure it is in the same folder.")
        return

    model.eval() 

    print("Fetching a random test image pair from your dataset...")
    my_transforms = transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.ToTensor()
    ])
    
    # Utilizing your existing custom dataset pipeline
    dataset = WHUCDDataset(data_dir='./data', transform=my_transforms)
    
    # Batch size 1, Shuffle=True means every time you run this script, 
    # it grabs a completely new random location to test!
    test_loader = DataLoader(dataset, batch_size=1, shuffle=True)

    batch = next(iter(test_loader))
    t1 = batch['T1'].to(device)
    t2 = batch['T2'].to(device)
    true_mask = batch['mask_change'] 

    print("AI is analyzing the satellite images...")
    
    with torch.no_grad(): 
        # Get raw logits from the model
        raw_output = model(t1, t2)
        # Apply Sigmoid to convert to probabilities (0.0 to 1.0)
        probabilities = torch.sigmoid(raw_output)
        # Apply threshold to create a clean binary mask
        predicted_mask = (probabilities > 0.5).float().cpu()

    print("Opening Executive Visualization Dashboard...")
    
    # Convert tensors back to numpy arrays for Matplotlib
    t1_img = t1.squeeze().cpu().permute(1, 2, 0).numpy()
    t2_img = t2.squeeze().cpu().permute(1, 2, 0).numpy()
    true_mask_img = true_mask.squeeze().numpy()
    pred_mask_img = predicted_mask.squeeze().numpy()

    # Create a 1x5 plot layout
    fig, axes = plt.subplots(1, 5, figsize=(20, 4))
    
    axes[0].imshow(t1_img)
    axes[0].set_title("2012 Image (Before)")
    axes[0].axis("off")
    
    axes[1].imshow(t2_img)
    axes[1].set_title("2016 Image (After)")
    axes[1].axis("off")
    
    axes[2].imshow(true_mask_img, cmap='gray')
    axes[2].set_title("Ground Truth (Actual)")
    axes[2].axis("off")
    
    axes[3].imshow(pred_mask_img, cmap='gray')
    axes[3].set_title("AI Prediction (Epoch 100)")
    axes[3].axis("off")
    
    # Overlay View: Plot the T2 image, then plot the predicted mask on top with transparency
    axes[4].imshow(t2_img)
    # Create a custom overlay: only show pixels where prediction is 1
    overlay = np.zeros((256, 256, 4))
    overlay[pred_mask_img == 1] = [0, 1, 0, 0.5] # RGBA: Neon Green with 50% transparency
    axes[4].imshow(overlay)
    axes[4].set_title("AI Overlay Analysis")
    axes[4].axis("off")
    
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    run_epoch_100_inference()