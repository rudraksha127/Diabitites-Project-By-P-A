"""MIND-DM: GRU-D (Continuous Time Decay Recurrent Network) Architecture.

Implements the GRU-D recurrent architecture (Che et al., 2018) for irregularly
sampled physiological time series with missingness masks and elapsed time deltas.

MATHEMATICAL SPECIFICATION:
1. Decay rates:
   gamma_x,t = exp(-max(0, W_gamma,x * delta_t + b_gamma,x))
   gamma_h,t = exp(-max(0, W_gamma,h * delta_t + b_gamma,h))
2. Input decay:
   x_t^* = m_t * x_t + (1 - m_t) * (gamma_x,t * x_last + (1 - gamma_x,t) * x_mean)
3. Hidden decay:
   h_{t-1}^* = gamma_h,t * h_{t-1}
4. Recurrent update:
   z_t = sigmoid(W_z * [x_t^*, m_t, gamma_x,t] + U_z * h_{t-1}^* + b_z)
   r_t = sigmoid(W_r * [x_t^*, m_t, gamma_x,t] + U_r * h_{t-1}^* + b_r)
   h_tilde_t = tanh(W_h * [x_t^*, m_t, gamma_x,t] + U_h * (r_t * h_{t-1}^*) + b_h)
   h_t = (1 - z_t) * h_{t-1}^* + z_t * h_tilde_t
"""

from typing import Any, Dict, Optional, Tuple, Union
import torch
import torch.nn as nn
import torch.nn.functional as F


class ContinuousDecay(nn.Module):
    """Computes continuous exponential decay parameter gamma = exp(-relu(W * delta_t + b))."""

    def __init__(self, input_dim: int):
        super().__init__()
        self.input_dim = input_dim
        self.weight = nn.Parameter(torch.empty(input_dim))
        self.bias = nn.Parameter(torch.empty(input_dim))
        self.reset_parameters()

    def reset_parameters(self) -> None:
        # Initialize decay weights positively so that elapsed time monotonically decreases gamma
        nn.init.uniform_(self.weight, 0.01, 0.1)
        nn.init.constant_(self.bias, 0.0)

    def forward(self, delta_t: torch.Tensor) -> torch.Tensor:
        """Forward pass computing gamma in (0, 1].
        
        Args:
            delta_t: Elapsed time tensor of shape [batch_size, input_dim] or [batch_size, seq_len, input_dim]
            
        Returns:
            Decay tensor gamma bounded in (0, 1]
        """
        # Ensure positive decay rate via ReLU or softplus
        w_clamped = F.relu(self.weight)
        decay_rate = F.relu(delta_t * w_clamped + self.bias)
        return torch.exp(-decay_rate)


class GRUDCell(nn.Module):
    """Single-timestep GRU-D cell incorporating input decay, hidden decay, and observation masks."""

    def __init__(self, input_dim: int, hidden_dim: int):
        super().__init__()
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim

        # Decay modules
        self.decay_x = ContinuousDecay(input_dim)
        self.decay_h = ContinuousDecay(hidden_dim)

        # In GRU-D, the cell input is concatenated [x_decayed, mask, gamma_x] -> dim is 3 * input_dim
        cell_input_dim = 3 * input_dim

        # Gate weights
        self.w_z = nn.Linear(cell_input_dim, hidden_dim, bias=True)
        self.u_z = nn.Linear(hidden_dim, hidden_dim, bias=False)

        self.w_r = nn.Linear(cell_input_dim, hidden_dim, bias=True)
        self.u_r = nn.Linear(hidden_dim, hidden_dim, bias=False)

        self.w_h = nn.Linear(cell_input_dim, hidden_dim, bias=True)
        self.u_h = nn.Linear(hidden_dim, hidden_dim, bias=False)

        self.reset_parameters()

    def reset_parameters(self) -> None:
        for linear in [self.w_z, self.u_z, self.w_r, self.u_r, self.w_h, self.u_h]:
            nn.init.xavier_uniform_(linear.weight)
            if linear.bias is not None:
                nn.init.constant_(linear.bias, 0.0)

    def forward(
        self,
        x_t: torch.Tensor,
        m_t: torch.Tensor,
        delta_t_x: torch.Tensor,
        delta_t_h: torch.Tensor,
        h_prev: torch.Tensor,
        x_last: torch.Tensor,
        x_mean: torch.Tensor,
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """Executes a single GRU-D recurrence step.
        
        Args:
            x_t: Current observations [batch_size, input_dim]
            m_t: Binary observation mask [batch_size, input_dim] (1=observed, 0=missing/pad)
            delta_t_x: Elapsed time since last valid observation for inputs [batch_size, input_dim]
            delta_t_h: Elapsed time for hidden state decay [batch_size, hidden_dim]
            h_prev: Previous hidden state [batch_size, hidden_dim]
            x_last: Most recent observed value for each feature [batch_size, input_dim]
            x_mean: Empirical feature means [input_dim]
            
        Returns:
            Tuple of:
                - h_t: New hidden state [batch_size, hidden_dim]
                - x_updated_last: Updated last valid observation memory [batch_size, input_dim]
        """
        # 1. Compute decays
        gamma_x = self.decay_x(delta_t_x)
        gamma_h = self.decay_h(delta_t_h)

        # 2. Input decay towards empirical mean
        x_decayed = m_t * x_t + (1.0 - m_t) * (gamma_x * x_last + (1.0 - gamma_x) * x_mean)

        # 3. Hidden state decay
        h_decayed = gamma_h * h_prev

        # 4. Concatenate input vector: [x_decayed, mask, gamma_x]
        inputs = torch.cat([x_decayed, m_t, gamma_x], dim=-1)

        # 5. Standard GRU equations with decayed components
        z_t = torch.sigmoid(self.w_z(inputs) + self.u_z(h_decayed))
        r_t = torch.sigmoid(self.w_r(inputs) + self.u_r(h_decayed))
        h_tilde = torch.tanh(self.w_h(inputs) + self.u_h(r_t * h_decayed))
        h_t = (1.0 - z_t) * h_decayed + z_t * h_tilde

        # Update last observed memory where m_t == 1
        x_updated_last = torch.where(m_t > 0.5, x_t, x_last)

        return h_t, x_updated_last


class GRUDModel(nn.Module):
    """Multi-step recurrent GRU-D model processing variable-length irregular time series."""

    def __init__(
        self,
        input_dim: int,
        hidden_dim: int = 64,
        out_features: int = 1,
        dropout: float = 0.1,
        task_type: str = "regression",
        feature_means: Optional[torch.Tensor] = None,
    ):
        super().__init__()
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.out_features = out_features
        self.dropout_rate = dropout
        self.task_type = task_type.lower()

        # Empirical baseline mean (defaults to zero vector if not provided)
        if feature_means is not None:
            self.register_buffer("feature_means", feature_means.clone().detach().float())
        else:
            self.register_buffer("feature_means", torch.zeros(input_dim, dtype=torch.float32))

        self.cell = GRUDCell(input_dim=input_dim, hidden_dim=hidden_dim)
        self.dropout = nn.Dropout(dropout)

        # Output head
        self.head = nn.Sequential(
            nn.Linear(hidden_dim, max(16, hidden_dim // 2)),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(max(16, hidden_dim // 2), out_features),
        )

    def forward(
        self,
        x: torch.Tensor,
        masks: torch.Tensor,
        deltas: torch.Tensor,
        lengths: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        """Forward pass over sequential batches.
        
        Args:
            x: Observed values [batch_size, seq_len, input_dim]
            masks: Binary observation masks [batch_size, seq_len, input_dim]
            deltas: Elapsed time intervals [batch_size, seq_len, input_dim]
            lengths: Valid sequence lengths [batch_size]
            
        Returns:
            Predictions [batch_size] or [batch_size, out_features]
        """
        batch_size, seq_len, _ = x.shape
        device = x.device

        # Initialize hidden state and memory
        h_t = torch.zeros(batch_size, self.hidden_dim, device=device)
        x_last = torch.zeros(batch_size, self.input_dim, device=device)

        hidden_history = []

        # Elapsed time delta for hidden decay: aggregate delta across features
        # delta_t_h shape: [batch_size, hidden_dim]
        for t in range(seq_len):
            x_t = x[:, t, :]
            m_t = masks[:, t, :]
            dt_x = deltas[:, t, :]
            # Average elapsed time across observed features for hidden decay
            dt_mean = dt_x.mean(dim=-1, keepdim=True).expand(-1, self.hidden_dim)

            h_t, x_last = self.cell(
                x_t=x_t,
                m_t=m_t,
                delta_t_x=dt_x,
                delta_t_h=dt_mean,
                h_prev=h_t,
                x_last=x_last,
                x_mean=self.feature_means,
            )
            hidden_history.append(h_t)

        stacked_hidden = torch.stack(hidden_history, dim=1)  # [batch_size, seq_len, hidden_dim]

        # Extract terminal state based on valid length (anti-padding guard)
        if lengths is not None:
            batch_idx = torch.arange(batch_size, device=device)
            last_indices = (lengths.to(device) - 1).clamp(min=0, max=seq_len - 1)
            terminal_hidden = stacked_hidden[batch_idx, last_indices, :]
        else:
            terminal_hidden = stacked_hidden[:, -1, :]

        out = self.head(self.dropout(terminal_hidden))
        if self.out_features == 1:
            return out.squeeze(-1)
        return out
