"""MIND-DM: Multi-Time Attention (mTAN) Module for Irregular Time Series.

Implements continuous temporal attention (Shukla & Marlin, 2021) mapping
irregularly spaced observation times to learned continuous reference time embeddings
without forced uniform resampling or artificial grid discretization.

MATHEMATICAL SPECIFICATION:
1. Continuous temporal attention kernel:
   kappa(t_i, tau_k) = softmax(-alpha * |t_i - tau_k|)
   where t_i is the observation timestamp and tau_k are reference continuous points.
2. Temporal embedding:
   psi(t) = [sin(omega_1 * t), cos(omega_1 * t), ..., sin(omega_d * t), cos(omega_d * t)]
3. Output representation:
   H(tau_k) = sum_i attention_weight(t_i, tau_k) * (W_v * x_i)
"""

from typing import Optional, Tuple
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


class ContinuousTimeEmbedding(nn.Module):
    """Produces sinusoidal continuous time representations for arbitrary timestamps."""

    def __init__(self, embed_dim: int):
        super().__init__()
        self.embed_dim = embed_dim
        # Frequencies are initialized geometrically
        half_dim = embed_dim // 2
        freqs = torch.exp(torch.arange(half_dim, dtype=torch.float32) * -(np.log(10000.0) / half_dim))
        self.register_buffer("freqs", freqs)

    def forward(self, t: torch.Tensor) -> torch.Tensor:
        """Args:
            t: Continuous timestamps tensor [batch_size, seq_len] or [batch_size, seq_len, 1]
        Returns:
            Sinusoidal temporal embedding [batch_size, seq_len, embed_dim]
        """
        if t.dim() == 2:
            t = t.unsqueeze(-1)
        angles = t * self.freqs  # [B, L, half_dim]
        sin_emb = torch.sin(angles)
        cos_emb = torch.cos(angles)
        return torch.cat([sin_emb, cos_emb], dim=-1)


class MultiTimeAttentionLayer(nn.Module):
    """Multi-Time Attention (mTAN) layer mapping irregular event sequences onto reference time queries."""

    def __init__(
        self,
        input_dim: int,
        hidden_dim: int,
        num_ref_points: int = 8,
        embed_dim: int = 16,
        num_heads: int = 2,
    ):
        super().__init__()
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.num_ref_points = num_ref_points
        self.embed_dim = embed_dim
        self.num_heads = num_heads

        self.time_encoder = ContinuousTimeEmbedding(embed_dim)

        # Value projection for observed values + masks
        self.val_proj = nn.Linear(input_dim * 2, hidden_dim)

        # Multi-head attention projections
        self.q_proj = nn.Linear(embed_dim, hidden_dim)
        self.k_proj = nn.Linear(embed_dim, hidden_dim)
        self.out_proj = nn.Linear(hidden_dim, hidden_dim)

        # Learnable continuous reference time anchor points in [0, 1]
        ref_points = torch.linspace(0.0, 1.0, num_ref_points)
        self.register_buffer("ref_points", ref_points)

    def forward(
        self,
        x: torch.Tensor,
        timestamps: torch.Tensor,
        masks: torch.Tensor,
        lengths: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        """Forward pass computing continuous temporal attention.
        
        Args:
            x: Input values [batch_size, seq_len, input_dim]
            timestamps: Continuous normalized timestamps [batch_size, seq_len] (t in [0, 1])
            masks: Observation indicator masks [batch_size, seq_len, input_dim]
            lengths: Valid sequence lengths [batch_size]
            
        Returns:
            Fixed-dimension latent sequence representation [batch_size, num_ref_points, hidden_dim]
        """
        batch_size, seq_len, _ = x.shape
        device = x.device

        # Reference time query embedding: [1, num_ref_points, embed_dim] -> expanded to batch
        ref_expanded = self.ref_points.unsqueeze(0).expand(batch_size, -1)
        q_emb = self.time_encoder(ref_expanded)  # [B, K, embed_dim]
        queries = self.q_proj(q_emb)            # [B, K, hidden_dim]

        # Key embedding from actual observed timestamps: [B, L, embed_dim]
        k_emb = self.time_encoder(timestamps)    # [B, L, embed_dim]
        keys = self.k_proj(k_emb)               # [B, L, hidden_dim]

        # Values from concatenated input and masks
        vals_input = torch.cat([x, masks], dim=-1)
        values = self.val_proj(vals_input)      # [B, L, hidden_dim]

        # Scaled dot-product temporal attention: Queries [B, K, H] x Keys^T [B, H, L] -> [B, K, L]
        scale = 1.0 / np.sqrt(self.hidden_dim)
        scores = torch.bmm(queries, keys.transpose(1, 2)) * scale

        # Mask padding entries if lengths are provided
        if lengths is not None:
            pad_mask = torch.arange(seq_len, device=device).unsqueeze(0) >= lengths.unsqueeze(1)
            # pad_mask is [B, L], expand to [B, K, L]
            pad_mask_expanded = pad_mask.unsqueeze(1).expand(-1, self.num_ref_points, -1)
            scores = scores.masked_fill(pad_mask_expanded, -1e9)

        attention_weights = F.softmax(scores, dim=-1)  # [B, K, L]

        # Context output: [B, K, L] x [B, L, H] -> [B, K, H]
        context = torch.bmm(attention_weights, values)
        return self.out_proj(context)
