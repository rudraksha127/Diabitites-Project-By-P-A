"""MIND-DM: Unidirectional LSTM Sequence Encoder.
Prompt 19/54: Strict causal recurrent sequence encoding with valid-length terminal state extraction.
"""

from typing import Optional, Tuple
import torch
import torch.nn as nn
from torch.nn.utils.rnn import pack_padded_sequence, pad_packed_sequence


class LSTMSequenceEncoder(nn.Module):
    """Unidirectional LSTM encoder with padding-aware last hidden state extraction."""

    def __init__(
        self,
        input_size: int,
        hidden_size: int,
        num_layers: int = 1,
        dropout: float = 0.0,
        use_packed_sequence: bool = False,
    ):
        super().__init__()
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.use_packed_sequence = use_packed_sequence

        # Unidirectional LSTM is strictly enforced for causal predictive integrity
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0.0,
            bidirectional=False,
        )

        self._initialize_weights()

    def _initialize_weights(self) -> None:
        """Applies Xavier uniform to input weights, orthogonal to recurrent weights, and sets forget gate bias to 1.0."""
        for name, param in self.lstm.named_parameters():
            if "weight_ih" in name:
                nn.init.xavier_uniform_(param)
            elif "weight_hh" in name:
                nn.init.orthogonal_(param)
            elif "bias" in name:
                param.data.fill_(0.0)
                # In PyTorch LSTM, bias vector order is [i, f, g, o]
                n = param.size(0)
                param.data[n // 4 : n // 2].fill_(1.0)

    def forward(
        self,
        x: torch.Tensor,
        lengths: Optional[torch.Tensor] = None,
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """Encodes sequences and extracts the valid last hidden state for each batch item.
        
        Args:
            x: Input tensor [batch_size, seq_len, input_size]
            lengths: 1D tensor [batch_size] of valid sequence lengths.
            
        Returns:
            Tuple of:
                - last_hidden: Terminal sequence embedding [batch_size, hidden_size]
                - full_outputs: Full sequence hidden states [batch_size, seq_len, hidden_size]
        """
        batch_size, seq_len, _ = x.shape

        if self.use_packed_sequence and lengths is not None:
            # Ensure lengths are on CPU and int64 for PyTorch pack_padded_sequence
            cpu_lengths = lengths.cpu().to(torch.int64).clamp(min=1, max=seq_len)
            packed = pack_padded_sequence(x, cpu_lengths, batch_first=True, enforce_sorted=False)
            packed_out, (hn, cn) = self.lstm(packed)
            full_outputs, _ = pad_packed_sequence(packed_out, batch_first=True, total_length=seq_len)
        else:
            full_outputs, (hn, cn) = self.lstm(x)

        if lengths is not None:
            # Extract hidden state at exact valid terminal timestep (T_valid - 1)
            # This completely avoids leaking or using padded null positions
            batch_idx = torch.arange(batch_size, device=x.device)
            last_indices = (lengths.to(x.device) - 1).clamp(min=0, max=seq_len - 1)
            last_hidden = full_outputs[batch_idx, last_indices, :]
        else:
            # Dense unpadded batch: use the last timestep (hn[-1] or full_outputs[:, -1, :])
            last_hidden = full_outputs[:, -1, :]

        return last_hidden, full_outputs
