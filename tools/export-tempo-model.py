# SPDX-License-Identifier: GPL-3.0-or-later
"""Convert pinned upstream MIT parameters; no training or runtime PyTorch."""
import argparse
import inspect
from pathlib import Path
import sys


def export(source,checkpoint,destination):
    import torch
    sys.path.insert(0,str(source))
    from beat_this.model.beat_tracker import BeatThis
    torch.set_num_threads(1)
    state=torch.load(checkpoint,map_location='cpu',weights_only=True)
    parameters={k:v for k,v in state['hyper_parameters'].items() if k in inspect.signature(BeatThis).parameters}
    model=BeatThis(**parameters)
    model.load_state_dict({k.removeprefix('model.'):v for k,v in state['state_dict'].items()})
    model.eval()
    if sum(p.numel() for p in model.parameters())!=2099960:raise ValueError('Expected the supported small model architecture')
    class Wrapper(torch.nn.Module):
        def __init__(self):super().__init__();self.model=model
        def forward(self,x):return self.model(x)['beat']
    wrapper=Wrapper().eval();samples=torch.zeros(1,800,128)
    with torch.inference_mode():
        result=wrapper(samples)
        if result.shape!=(1,800) or not torch.isfinite(result).all():raise ValueError('Invalid model output')
    destination.parent.mkdir(parents=True,exist_ok=True)
    temporary=destination.with_suffix('.partial.onnx')
    try:
        torch.onnx.export(wrapper,(samples,),str(temporary),input_names=['spectrogram'],output_names=['beat'],opset_version=17,dynamo=False)
        import onnx
        onnx.checker.check_model(onnx.load(temporary))
        temporary.replace(destination)
    finally:temporary.unlink(missing_ok=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path);parser.add_argument('checkpoint',type=Path);parser.add_argument('output',type=Path)
    args=parser.parse_args();export(args.source,args.checkpoint,args.output)
