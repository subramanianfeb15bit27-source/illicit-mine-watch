import os
import torch
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
from PIL import Image

class WHUCDDataset(Dataset):
    def __init__(self, data_dir, transform=None):
        self.data_dir = data_dir
        self.transform = transform
        
        # Pointing EXACTLY to the paths from your screenshots
        base_path = os.path.join(data_dir, 'Building change detection dataset_add', '1. The two-period image data')
        
        self.t1_dir = os.path.join(base_path, '2012', 'splited_images', 'train', 'image')
        self.t2_dir = os.path.join(base_path, '2016', 'splited_images', 'train', 'image')
        self.label_dir = os.path.join(base_path, '2016', 'splited_images', 'train', 'label')

        # Get a list of all filenames in the T1 folder
        self.image_filenames = sorted(os.listdir(self.t1_dir))

    def __len__(self):
        return len(self.image_filenames)

    def __getitem__(self, idx):
        img_name = self.image_filenames[idx]

        # Load the T1 and T2 images
        t1_img = Image.open(os.path.join(self.t1_dir, img_name)).convert("RGB")
        t2_img = Image.open(os.path.join(self.t2_dir, img_name)).convert("RGB")
        
        # Load the change mask (grayscale)
        mask_change = Image.open(os.path.join(self.label_dir, img_name)).convert("L")

        # Apply transformations (resize to 256x256 and convert to PyTorch tensors)
        if self.transform:
            t1_img = self.transform(t1_img)
            t2_img = self.transform(t2_img)
            mask_change = self.transform(mask_change)

        return {
            'T1': t1_img,
            'T2': t2_img,
            'mask_change': mask_change
        }

# --- Quick Test Block ---
if __name__ == "__main__":
    print("Initializing dataset pipeline...")
    
    # The CTMNet paper requires 256x256 images
    my_transforms = transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.ToTensor()
    ])
    
    # Create the dataset pointing to our data folder
    my_dataset = WHUCDDataset(data_dir='./data', transform=my_transforms)
    
    print(f"SUCCESS: Total image pairs loaded: {len(my_dataset)}")
    
    # Test grabbing the very first image pair
    sample = my_dataset[0]
    print(f"Single T1 Shape: {sample['T1'].shape}")
    print(f"Single T2 Shape: {sample['T2'].shape}")
    print(f"Single Change Mask Shape: {sample['mask_change'].shape}")

    print("\n--- Testing DataLoader ---")
    # Wrap the dataset in a DataLoader. Batch size 4, and shuffle the data.
    train_loader = DataLoader(my_dataset, batch_size=4, shuffle=True)
    
    # Grab one single batch from the loader
    batch = next(iter(train_loader))
    
    print(f"Batch T1 Shape: {batch['T1'].shape}")
    print(f"Batch T2 Shape: {batch['T2'].shape}")
    print(f"Batch Mask Shape: {batch['mask_change'].shape}")