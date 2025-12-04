"""
Depth estimation helper using MiDaS (torch.hub) — optional and may be slow on CPU.
Provides a distance-like raw map, normalized per-image.
"""
import torch
import numpy as np
import cv2

_HAS_TORCH = True
try:
    # MiDaS model available via torch.hub
    pass
except Exception:
    _HAS_TORCH = False


class DepthEstimator:
    def __init__(self, model_type: str = 'DPT_Large', device: str = None):
        # device selection
        self.device = device or ('cuda' if torch.cuda.is_available() else 'cpu')
        self.model_type = model_type
        # Try initialising model lazily
        self.model = None
        self.transform = None

    def _init_model(self):
        if not _HAS_TORCH:
            raise RuntimeError('PyTorch not available')
        import timm
        from torchvision.transforms import Compose
        # Load MiDaS
        model_type = self.model_type
        midas = torch.hub.load('intel-isl/MiDaS', model_type)
        midas.to(self.device)
        midas.eval()

        # load transforms
        midas_transforms = torch.hub.load('intel-isl/MiDaS', 'transforms')
        if model_type == 'DPT_Large' or model_type == 'DPT_Hybrid':
            transform = midas_transforms.dpt_transform
        else:
            transform = midas_transforms.small_transform

        self.model = midas
        self.transform = transform

    def predict(self, image: np.ndarray) -> np.ndarray:
        """Return normalized depth map (float32, 0..1) same HxW as input"""
        if self.model is None:
            self._init_model()
        img = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        input_batch = self.transform(img).to(self.device)
        with torch.no_grad():
            prediction = self.model(input_batch.unsqueeze(0))
            prediction = torch.nn.functional.interpolate(
                prediction.unsqueeze(1), size=img.shape[:2], mode='bicubic', align_corners=False
            ).squeeze()
        depth = prediction.cpu().numpy()
        # normalize
        depth_min, depth_max = depth.min(), depth.max()
        if depth_max - depth_min > 1e-6:
            depth = (depth - depth_min) / (depth_max - depth_min)
        depth = depth.astype('float32')
        return depth


if __name__ == '__main__':
    import cv2, sys
    img_path = sys.argv[1] if len(sys.argv) > 1 else 'examples/sample_scene.jpg'
    img = cv2.cvtColor(cv2.imread(img_path), cv2.COLOR_BGR2RGB)
    d = DepthEstimator()
    depth_map = d.predict(img)
    print('depth_map shape', depth_map.shape)
