import io
from PIL import Image
def _make_image():
    img = Image.new("RGB",(64,64),(120,80,200))
    return img
class _Result:
    def __init__(self): self.images=[_make_image()]
class _Pipe:
    def __init__(self,*a,**k): pass
    def to(self,*a,**k): return self
    def enable_attention_slicing(self,*a,**k): pass
    def enable_xformers_memory_efficient_attention(self,*a,**k): pass
    def enable_model_cpu_offload(self,*a,**k): pass
    def enable_sequential_cpu_offload(self,*a,**k): pass
    def load_lora_weights(self,*a,**k): pass
    def set_adapters(self,*a,**k): pass
    def __call__(self,*a,**k): return _Result()
class FluxPipeline(_Pipe):
    @staticmethod
    def from_pretrained(*a,**k): return FluxPipeline()
class FluxImg2ImgPipeline(_Pipe):
    @staticmethod
    def from_pretrained(*a,**k): return FluxImg2ImgPipeline()
class StableDiffusionXLPipeline(_Pipe):
    @staticmethod
    def from_pretrained(*a,**k): return StableDiffusionXLPipeline()
class StableDiffusionXLControlNetPipeline(_Pipe):
    @staticmethod
    def from_pretrained(*a,**k): return StableDiffusionXLControlNetPipeline()
class ControlNetModel(_Pipe):
    @staticmethod
    def from_pretrained(*a,**k): return ControlNetModel()
class DiffusionPipeline(_Pipe):
    @staticmethod
    def from_pretrained(*a,**k): return DiffusionPipeline()
