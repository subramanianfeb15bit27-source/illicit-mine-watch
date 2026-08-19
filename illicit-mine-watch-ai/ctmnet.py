import torch
import torch.nn as nn
from models.modules import CTHB_M, CTHB_E, FAM

class CTMNet(nn.Module):
    """The Complete CNN-Transformer Mix Network for Change Detection"""
    def __init__(self, in_channels=3, base_c=32):
        super(CTMNet, self).__init__()
        
        self.stem = nn.Sequential(
            nn.Conv2d(in_channels, base_c, kernel_size=3, padding=1),
            nn.BatchNorm2d(base_c),
            nn.ReLU(inplace=True)
        )
        
        self.enc1 = CTHB_M(in_dim=base_c, out_dim=base_c * 2, sr_ratio=8)
        self.enc2 = CTHB_M(in_dim=base_c * 2, out_dim=base_c * 4, sr_ratio=4)
        self.enc3 = CTHB_M(in_dim=base_c * 4, out_dim=base_c * 8, sr_ratio=2)
        
        self.fam = FAM(in_channels=base_c * 8)
        
        self.dec3 = CTHB_E(in_dim=base_c * 8, out_dim=base_c * 4, sr_ratio=2)
        self.dec2 = CTHB_E(in_dim=base_c * 4, out_dim=base_c * 2, sr_ratio=4)
        self.dec1 = CTHB_E(in_dim=base_c * 2, out_dim=base_c, sr_ratio=8)
        
        self.out_conv = nn.Conv2d(base_c, 1, kernel_size=1)
        # REMOVED SIGMOID HERE!
        
    def forward(self, t1, t2):
        f1 = self.stem(t1)
        f2 = self.stem(t2)
        
        e1_1 = self.enc1(f1)
        e1_2 = self.enc2(e1_1)
        e1_3 = self.enc3(e1_2)
        
        e2_1 = self.enc1(f2)
        e2_2 = self.enc2(e2_1)
        e2_3 = self.enc3(e2_2)
        
        aligned_e2 = self.fam(e2_3)
        diff = torch.abs(e1_3 - aligned_e2)
        
        d3 = self.dec3(diff)
        d2 = self.dec2(d3)
        d1 = self.dec1(d2)
        
        out = self.out_conv(d1)
        return out # REMOVED SIGMOID HERE!

# --- Quick Test Block ---
if __name__ == "__main__":
    print("Initializing Full CTMNet Architecture (Logits Output)...")
    model = CTMNet()
    t1_dummy = torch.randn(4, 3, 256, 256)
    t2_dummy = torch.randn(4, 3, 256, 256)
    predicted_change_mask = model(t1_dummy, t2_dummy)
    print(f"Final Predicted Mask shape: {predicted_change_mask.shape}")