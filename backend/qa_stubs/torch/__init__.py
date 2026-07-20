float32 = "float32"
float16 = "float16"
class Generator:
    def __init__(self,*a,**k): pass
    def manual_seed(self,*a,**k): return self
def manual_seed(*a): return None
def cuda_is_available(): return False
