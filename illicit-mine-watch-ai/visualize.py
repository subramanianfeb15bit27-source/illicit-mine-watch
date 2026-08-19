import torch
import matplotlib.pyplot as plt
from torch.utils.data import DataLoader
from torchvision import transforms

from dataset import WHUCDDataset
from ctmnet import CTMNet

def visualize_prediction():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"--- Running Inference on: {device} ---")

    print("Loading AI Model and Weights...")
    model = CTMNet().to(device)
    
    # ---> UPDATED: Now looking for the Epoch 50 brain file <---
    # (If you stop training early, just change '50' below to whatever your highest saved epoch is!)
    weight_file = "ctmnet_weights_epoch_30.pth"
    
    try:
        model.load_state_dict(torch.load(weight_file, map_location=device))
        print(f"Successfully loaded {weight_file}!")
    except FileNotFoundError:
        print(f"ERROR: Could not find '{weight_file}'. Is your 50-epoch training finished?")
        return

    model.eval() 

    print("Fetching a random test image...")
    my_transforms = transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.ToTensor()
    ])
    dataset = WHUCDDataset(data_dir='./data', transform=my_transforms)
    test_loader = DataLoader(dataset, batch_size=1, shuffle=True)

    batch = next(iter(test_loader))
    t1 = batch['T1'].to(device)
    t2 = batch['T2'].to(device)
    true_mask = batch['mask_change'] 

    print("AI is analyzing the satellite images...")
    
    with torch.no_grad(): 
        raw_output = model(t1, t2)
        probabilities = torch.sigmoid(raw_output)
        predicted_mask = (probabilities > 0.5).float().cpu()

    print("Opening visualization window...")
    
    t1_img = t1.squeeze().cpu().permute(1, 2, 0).numpy()
    t2_img = t2.squeeze().cpu().permute(1, 2, 0).numpy()
    true_mask_img = true_mask.squeeze().numpy()
    pred_mask_img = predicted_mask.squeeze().numpy()

    fig, axes = plt.subplots(1, 4, figsize=(16, 4))
    
    axes[0].imshow(t1_img)
    axes[0].set_title("2012 Image (T1)")
    axes[0].axis("off")
    
    axes[1].imshow(t2_img)
    axes[1].set_title("2016 Image (T2)")
    axes[1].axis("off")
    
    axes[2].imshow(true_mask_img, cmap='gray')
    axes[2].set_title("Actual Changes (Ground Truth)")
    axes[2].axis("off")
    
    axes[3].imshow(pred_mask_img, cmap='gray')
    axes[3].set_title("AI's Prediction (After 50 Epochs)")
    axes[3].axis("off")
    
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    visualize_prediction()