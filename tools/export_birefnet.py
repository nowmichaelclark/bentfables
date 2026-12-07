#!/usr/bin/env python3
"""Export BiRefNet-lite to ONNX at a smaller input size, once.

Why: the published ONNX file has a fixed 1024 px input, and onnxruntime
needs about 3.5 GB of RAM to run it (measured, 2026-12-07). The laptop
limit is about 1.5 GB. At 512 px the model needs much less RAM.

Run it with the export venv (PyTorch, CPU only), not the cut venv:

    ~/.cache/bentfables/venv-export/bin/python tools/export_birefnet.py \
        ~/.cache/bentfables/export/birefnet_lite 512

The folder holds the files of the Hugging Face repo ZhengPeng7/BiRefNet_lite
(MIT), commit aa62cd87eafb9cc43056d08ef3615a14628b831d. The result is
~/.cache/bentfables/models/birefnet-lite-<size>.onnx.
"""

import importlib.util
import sys
from pathlib import Path

import torch
from safetensors.torch import load_file


def _pair(v):
    return (v, v) if isinstance(v, int) else tuple(v)


def deform_conv2d_torch(input, offset, weight, bias=None, stride=1,
                        padding=0, dilation=1, mask=None):
    """torchvision.ops.deform_conv2d for one group and one offset group.

    For each kernel point k, sample the input at the regular grid point plus
    the learned offset (bilinear, zero outside), times the mask. Then a
    weighted sum over the channels and the kernel points.
    """
    import torch.nn.functional as F
    sh, sw = _pair(stride)
    ph, pw = _pair(padding)
    dh, dw = _pair(dilation)
    # Plain ints: under tracing, shape values are tensors. The input size
    # is fixed for the export, so the shapes are constants anyway.
    n, c, h, w = (int(v) for v in input.shape)
    o, cw, kh, kw = (int(v) for v in weight.shape)
    assert cw == c and int(offset.shape[1]) == 2 * kh * kw, "groups are not supported"
    ho, wo = (int(v) for v in offset.shape[2:])
    ys = (torch.arange(ho, dtype=input.dtype) * sh - ph).view(1, ho, 1)
    xs = (torch.arange(wo, dtype=input.dtype) * sw - pw).view(1, 1, wo)
    cols = []
    for k in range(kh * kw):
        i, j = divmod(k, kw)
        py = ys + i * dh + offset[:, 2 * k]        # torchvision: (y, x) pairs
        px = xs + j * dw + offset[:, 2 * k + 1]
        grid = torch.stack([px * (2.0 / (w - 1)) - 1.0,
                            py * (2.0 / (h - 1)) - 1.0], dim=-1)
        v = F.grid_sample(input, grid, mode="bilinear", padding_mode="zeros",
                          align_corners=True)
        if mask is not None:
            v = v * mask[:, k:k + 1]
        cols.append(v)
    cols = torch.stack(cols, dim=2)                # n, c, k, ho, wo
    out = torch.einsum("nckhw,ock->nohw", cols, weight.reshape(o, c, kh * kw))
    if bias is not None:
        out = out + bias.view(1, -1, 1, 1)
    return out


def check_deform_conv2d():
    """Compare with torchvision on random input. Stop if they differ."""
    from torchvision.ops import deform_conv2d
    g = torch.Generator().manual_seed(0)
    x = torch.randn(1, 8, 20, 24, generator=g)
    wt = torch.randn(6, 8, 3, 3, generator=g)
    b = torch.randn(6, generator=g)
    off = torch.randn(1, 18, 20, 24, generator=g) * 3
    m = torch.rand(1, 9, 20, 24, generator=g) * 2
    want = deform_conv2d(x, off, wt, b, padding=1, mask=m)
    got = deform_conv2d_torch(x, off, wt, b, padding=1, mask=m)
    err = (want - got).abs().max().item()
    print(f"deform_conv2d check: max difference {err:.2e}")
    if err > 1e-3:
        sys.exit("the plain PyTorch deform_conv2d does not match torchvision")


def main():
    src = Path(sys.argv[1]).expanduser().resolve()
    size = int(sys.argv[2]) if len(sys.argv) > 2 else 512
    out = Path.home() / f".cache/bentfables/models/birefnet-lite-{size}.onnx"

    # The repo's code imports with relative imports: load it as a package.
    spec = importlib.util.spec_from_file_location(
        "birefnet_lite", src / "__init__.py",
        submodule_search_locations=[str(src)])
    (src / "__init__.py").touch()
    pkg = importlib.util.module_from_spec(spec)
    sys.modules["birefnet_lite"] = pkg
    spec.loader.exec_module(pkg)
    from birefnet_lite.birefnet import BiRefNet
    from birefnet_lite.BiRefNet_config import BiRefNetConfig

    torch.set_grad_enabled(False)
    model = BiRefNet(config=BiRefNetConfig(bb_pretrained=False))
    model.load_state_dict(load_file(str(src / "model.safetensors")))
    model.eval()

    class Wrap(torch.nn.Module):
        """Only the last output, with the sigmoid, as rembg does."""
        def __init__(self, m):
            super().__init__()
            self.m = m

        def forward(self, x):
            return self.m(x)[-1].sigmoid()

    # The decoder uses torchvision's deform_conv2d (ASPPDeformable). The
    # exporter has no ONNX rule for it. The package deform_conv2d_onnx_exporter
    # failed with this torch (no static shapes). So use the same maths in
    # plain PyTorch, which exports to GridSample and Einsum.
    import birefnet_lite.birefnet as bn
    bn.deform_conv2d = deform_conv2d_torch
    check_deform_conv2d()

    x = torch.zeros(1, 3, size, size)
    torch.onnx.export(Wrap(model), (x,), str(out), opset_version=19,
                      input_names=["input_image"], output_names=["mask"],
                      dynamo=False)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
