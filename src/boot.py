"""
AI Viral Clipper - Boot Module
Aggressive monkey-patching for PyTorch 2.6+ compatibility.
MUST be imported as the first line in the entry point.
"""
import torch
import torch.serialization
import logging

def apply_patches():
    """Apply global patches to fix PyTorch 2.6 breaking changes."""
    
    # 1. Patch torch.serialization.load (The source of all torch.load aliases)
    _original_load = torch.serialization.load
    
    def _patched_load(*args, **kwargs):
        # Force weights_only=False if not specified
        if 'weights_only' not in kwargs:
            kwargs['weights_only'] = False
        return _original_load(*args, **kwargs)
        
    torch.serialization.load = _patched_load
    torch.load = _patched_load  # Update the main alias too
    
    # 2. As a secondary defense, allowlist the omegaconf globals
    # This helps if libraries explicitly set weights_only=True
    try:
        from omegaconf import ListConfig, DictConfig
        import omegaconf.base
        import omegaconf.listconfig
        import omegaconf.dictconfig
        
        torch.serialization.add_safe_globals([
            ListConfig, 
            DictConfig,
            omegaconf.base.ContainerMetadata,
            omegaconf.listconfig.ListConfig,
            omegaconf.dictconfig.DictConfig
        ])
    except ImportError:
        pass
        
    logging.info("PyTorch 2.6 compatibility patches applied (weights_only=False default restored)")

# Run immediately on import
apply_patches()
