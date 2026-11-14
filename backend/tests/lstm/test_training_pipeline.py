"""Unit tests for LSTM Training Loop, Early Stopping, Gradient Clipping, and Checkpointing."""

import tempfile
from pathlib import Path
import pytest
import torch
import torch.nn as nn
from torch.utils.data import DataLoader

from mind_dm.models.lstm.lstm_regressor import LSTMRegressor
from mind_dm.data.sequence.sequence_collate import LSTMSequenceCollator
from mind_dm.training.lstm_trainer import LSTMTrainer
from mind_dm.training.early_stopping import EarlyStopping
from mind_dm.training.checkpoint_manager import LSTMCheckpointManager


def _create_mock_dataloader(n_samples=40, seq_len=10, n_feats=4, batch_size=8):
    data = []
    for i in range(n_samples):
        seq = torch.randn(seq_len, n_feats).numpy()
        lbl = float(torch.randn(1).item())
        data.append({"sequence": seq, "label": lbl, "patient_key": f"PAT_{i % 5}"})
    collator = LSTMSequenceCollator()
    return DataLoader(data, batch_size=batch_size, shuffle=True, collate_fn=collator)


def test_trainer_forward_backward_step():
    train_loader = _create_mock_dataloader(n_samples=16)
    model = LSTMRegressor(input_dim=4, hidden_dim=16, num_layers=1)
    trainer = LSTMTrainer(
        model=model,
        task_type="regression",
        criterion=nn.MSELoss(),
        learning_rate=1e-2,
    )
    loss, grad_norm = trainer.train_epoch(train_loader)
    assert loss > 0.0
    assert grad_norm >= 0.0


def test_early_stopping_patience_and_restore():
    model = nn.Linear(4, 1)
    # Set initial weights to 1.0
    nn.init.constant_(model.weight, 1.0)
    stopper = EarlyStopping(patience=2, mode="min")

    # Epoch 1: score improves (loss 1.0)
    stop = stopper(1.0, model, epoch=1)
    assert not stop
    assert stopper.best_epoch == 1

    # Mutate weights
    nn.init.constant_(model.weight, 5.0)

    # Epoch 2: score worsens (loss 2.0)
    stop = stopper(2.0, model, epoch=2)
    assert not stop

    # Epoch 3: score worsens again (loss 3.0) -> triggers early stop (patience=2)
    stop = stopper(3.0, model, epoch=3)
    assert stop

    # Restore best weights -> should be 1.0 again!
    stopper.restore_best_weights(model)
    assert torch.allclose(model.weight, torch.tensor(1.0))


def test_gradient_clipping():
    model = LSTMRegressor(input_dim=4, hidden_dim=16, num_layers=1)
    trainer = LSTMTrainer(
        model=model,
        gradient_clip_norm=0.5,
    )
    loader = _create_mock_dataloader(n_samples=8)
    loss, grad_norm = trainer.train_epoch(loader)
    assert grad_norm <= 1.0  # Clipping bounded


def test_checkpoint_manager_save_and_reload():
    with tempfile.TemporaryDirectory() as tmp_dir:
        manager = LSTMCheckpointManager(checkpoints_dir=Path(tmp_dir))
        model = LSTMRegressor(input_dim=4, hidden_dim=16, num_layers=1)
        nn.init.constant_(model.head.head[-1].weight, 0.42)

        ckpt_path = manager.save_checkpoint(
            model=model,
            model_name="test_model",
            config=model.get_config(),
            epoch=5,
            best_val_score=0.15,
        )
        assert ckpt_path.exists()

        # Reload into fresh instance
        fresh_model = LSTMRegressor(input_dim=4, hidden_dim=16, num_layers=1)
        manager.load_checkpoint(fresh_model, "test_model")
        assert torch.allclose(fresh_model.head.head[-1].weight, torch.tensor(0.42))
