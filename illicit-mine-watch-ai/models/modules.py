import torch
import torch.nn as nn
import torchvision.ops as ops

class ConvBNReLU(nn.Module):
    """A standard Convolution -> Batch Normalization -> ReLU block"""
    def __init__(self, in_channels, out_channels, kernel_size=3, stride=1, padding=1, groups=1):
        super(ConvBNReLU, self).__init__()
        self.conv = nn.Conv2d(in_channels, out_channels, kernel_size, stride, padding, groups=groups, bias=False)
        self.bn = nn.BatchNorm2d(out_channels)
        self.relu = nn.ReLU6(inplace=True)

    def forward(self, x):
        return self.relu(self.bn(self.conv(x)))

class InvertedResidual(nn.Module):
    """The CNN Branch (CB) block."""
    def __init__(self, in_channels, out_channels, stride=1, expand_ratio=4):
        super(InvertedResidual, self).__init__()
        self.stride = stride
        hidden_dim = int(round(in_channels * expand_ratio))
        self.use_res_connect = self.stride == 1 and in_channels == out_channels

        layers = []
        if expand_ratio != 1:
            layers.append(ConvBNReLU(in_channels, hidden_dim, kernel_size=1, padding=0))
        layers.extend([
            ConvBNReLU(hidden_dim, hidden_dim, stride=stride, groups=hidden_dim),
            nn.Conv2d(hidden_dim, out_channels, kernel_size=1, stride=1, padding=0, bias=False),
            nn.BatchNorm2d(out_channels),
        ])
        self.conv = nn.Sequential(*layers)

    def forward(self, x):
        if self.use_res_connect:
            return x + self.conv(x)
        else:
            return self.conv(x)

class EfficientSelfAttention(nn.Module):
    """Calculates global attention with reduced memory."""
    def __init__(self, dim, num_heads=8, sr_ratio=2):
        super().__init__()
        self.num_heads = num_heads
        self.head_dim = dim // num_heads
        self.scale = self.head_dim ** -0.5

        self.q = nn.Conv2d(dim, dim, kernel_size=1)
        self.sr_ratio = sr_ratio
        if sr_ratio > 1:
            self.sr = nn.Conv2d(dim, dim, kernel_size=sr_ratio, stride=sr_ratio)
            self.norm = nn.GroupNorm(1, dim)
        
        self.k = nn.Conv2d(dim, dim, kernel_size=1)
        self.v = nn.Conv2d(dim, dim, kernel_size=1)
        self.proj = nn.Conv2d(dim, dim, kernel_size=1)

    def forward(self, x):
        B, C, H, W = x.shape
        q = self.q(x).reshape(B, self.num_heads, self.head_dim, H * W).transpose(-2, -1)
        
        if self.sr_ratio > 1:
            x_sr = self.sr(x)
            x_sr = self.norm(x_sr)
        else:
            x_sr = x
            
        k = self.k(x_sr).reshape(B, self.num_heads, self.head_dim, -1)
        v = self.v(x_sr).reshape(B, self.num_heads, self.head_dim, -1).transpose(-2, -1)

        attn = (q @ k) * self.scale
        attn = attn.softmax(dim=-1)
        
        x_out = (attn @ v).transpose(-2, -1).reshape(B, C, H, W)
        return self.proj(x_out)

class MixFFN(nn.Module):
    def __init__(self, in_features, hidden_features):
        super().__init__()
        self.fc1 = nn.Conv2d(in_features, hidden_features, kernel_size=1)
        self.dwconv = nn.Conv2d(hidden_features, hidden_features, kernel_size=3, padding=1, groups=hidden_features)
        self.act = nn.GELU()
        self.fc2 = nn.Conv2d(hidden_features, in_features, kernel_size=1)

    def forward(self, x):
        return self.fc2(self.act(self.dwconv(self.fc1(x))))

class TransformerBranch(nn.Module):
    """The Transformer Branch (TB) block."""
    def __init__(self, dim, num_heads=4, sr_ratio=2):
        super().__init__()
        self.norm1 = nn.GroupNorm(1, dim)
        self.attn = EfficientSelfAttention(dim, num_heads=num_heads, sr_ratio=sr_ratio)
        self.norm2 = nn.GroupNorm(1, dim)
        self.ffn = MixFFN(dim, hidden_features=dim * 4)

    def forward(self, x):
        x = x + self.attn(self.norm1(x))
        x = x + self.ffn(self.norm2(x))
        return x

class CTHB(nn.Module):
    """Core CNN-Transformer Hybrid Block"""
    def __init__(self, dim, num_heads=4, sr_ratio=2):
        super().__init__()
        self.split_dim = dim // 2
        self.cb = InvertedResidual(in_channels=self.split_dim, out_channels=self.split_dim, stride=1)
        self.tb = TransformerBranch(dim=self.split_dim, num_heads=num_heads, sr_ratio=sr_ratio)
        self.fusion = nn.Conv2d(dim, dim, kernel_size=1)

    def forward(self, x):
        x1, x2 = torch.split(x, self.split_dim, dim=1)
        out1 = self.cb(x1)
        out2 = self.tb(x2)
        out = torch.cat([out1, out2], dim=1)
        return self.fusion(out)

class CTHB_M(nn.Module):
    """Merging version (Encoder)"""
    def __init__(self, in_dim, out_dim, num_heads=4, sr_ratio=2):
        super().__init__()
        self.downsample = nn.Conv2d(in_dim, out_dim, kernel_size=3, stride=2, padding=1)
        self.cthb = CTHB(dim=out_dim, num_heads=num_heads, sr_ratio=sr_ratio)

    def forward(self, x):
        return self.cthb(self.downsample(x))

class CTHB_E(nn.Module):
    """Expanding version (Decoder)"""
    def __init__(self, in_dim, out_dim, num_heads=4, sr_ratio=2):
        super().__init__()
        self.upsample = nn.ConvTranspose2d(in_dim, out_dim, kernel_size=2, stride=2)
        self.cthb = CTHB(dim=out_dim, num_heads=num_heads, sr_ratio=sr_ratio)

    def forward(self, x):
        return self.cthb(self.upsample(x))

class CFAM(nn.Module):
    """Channel Feature Alignment Module"""
    def __init__(self, in_channels, reduction=16):
        super(CFAM, self).__init__()
        self.avg_pool = nn.AdaptiveAvgPool2d(1)
        self.max_pool = nn.AdaptiveMaxPool2d(1)
        self.mlp = nn.Sequential(
            nn.Conv2d(in_channels, in_channels // reduction, 1, bias=False),
            nn.ReLU(inplace=True),
            nn.Conv2d(in_channels // reduction, in_channels, 1, bias=False)
        )
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        avg_out = self.mlp(self.avg_pool(x))
        max_out = self.mlp(self.max_pool(x))
        channel_weights = self.sigmoid(avg_out + max_out)
        return x * channel_weights

class SFAM(nn.Module):
    """Spatial Feature Alignment Module (Deformable Convolutions)"""
    def __init__(self, in_channels):
        super(SFAM, self).__init__()
        # A 3x3 grid has 9 pixels. Each pixel needs an X and Y offset (9 * 2 = 18).
        self.offset_conv = nn.Conv2d(in_channels, 18, kernel_size=3, padding=1)
        
        # The actual weights for the deformable convolution
        self.weight = nn.Parameter(torch.Tensor(in_channels, in_channels, 3, 3))
        nn.init.kaiming_uniform_(self.weight)
        
    def forward(self, x):
        # Calculate how much to shift the grid
        offsets = self.offset_conv(x)
        # Apply the deformable convolution
        return ops.deform_conv2d(x, offsets, self.weight, padding=1)

class FAM(nn.Module):
    """Full Feature Alignment Module connecting CFAM and SFAM"""
    def __init__(self, in_channels, reduction=16):
        super(FAM, self).__init__()
        self.cfam = CFAM(in_channels, reduction)
        self.sfam = SFAM(in_channels)

    def forward(self, x):
        # First align the channels, then align the spatial layout
        return self.sfam(self.cfam(x))

# --- Quick Test Block ---
if __name__ == "__main__":
    print("Testing Full FAM (CFAM + SFAM Deformable Convolutions)...")
    dummy_features = torch.randn(4, 64, 32, 32) 
    
    # Initialize Full FAM
    fam_block = FAM(in_channels=64, reduction=16)
    fam_output = fam_block(dummy_features)
    
    print(f"FAM Input shape:  {dummy_features.shape}")
    print(f"FAM Output shape: {fam_output.shape}")
    print("SUCCESS: Deformable Convolutions and Channel Weights are fully aligned!")