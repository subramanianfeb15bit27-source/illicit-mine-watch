import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import transforms
from torch import amp

from dataset import WHUCDDataset
from ctmnet import CTMNet

def train():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"--- Training on Device: {device} ---")

    print("Loading Dataset...")
    my_transforms = transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.ToTensor()
    ])
    dataset = WHUCDDataset(data_dir='./data', transform=my_transforms)
    train_loader = DataLoader(dataset, batch_size=1, shuffle=True, num_workers=2)

    print("Initializing CTMNet Model...")
    model = CTMNet().to(device)
    
    # ---> THE RESUME UPGRADE: Load the Epoch 30 brain before starting! <---
    print("Loading Epoch 30 weights to resume training...")
    model.load_state_dict(torch.load("ctmnet_weights_epoch_30.pth", map_location=device))

    criterion = nn.BCEWithLogitsLoss() 
    optimizer = optim.Adam(model.parameters(), lr=0.0001) 
    scaler = amp.GradScaler('cuda')

    # ---> UPDATED: Run from Epoch 30 to 100 <---
    start_epoch = 30
    total_epochs = 100 
    
    print(f"\nResuming Training Loop from Epoch {start_epoch + 1} to {total_epochs}...")
    for epoch in range(start_epoch, total_epochs):
        model.train() 
        for i, batch in enumerate(train_loader):
            t1 = batch['T1'].to(device)
            t2 = batch['T2'].to(device)
            true_mask = batch['mask_change'].to(device)

            optimizer.zero_grad()

            with amp.autocast('cuda'):
                predicted_mask = model(t1, t2)
                loss = criterion(predicted_mask, true_mask)

            scaler.scale(loss).backward()
            scaler.unscale_(optimizer)
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            scaler.step(optimizer)
            scaler.update()
            
            if (i + 1) % 10 == 0:
                print(f"Epoch [{epoch+1}/{total_epochs}] | Batch [{i+1}/{len(train_loader)}] | Teacher's Loss Score: {loss.item():.4f}")
                
        torch.save(model.state_dict(), f"ctmnet_weights_epoch_{epoch+1}.pth")
        print(f"--> Saved Model Weights for Epoch {epoch+1}!")
                
    print("\nSUCCESS: Training to 100 Epochs complete!")

if __name__ == "__main__":
    train()