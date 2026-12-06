from unittest.mock import patch

import pytest

from agent.dqn import DQNAgent


def test_interrupted_save_preserves_last_checkpoint(tmp_path):
    agent = DQNAgent(state_dim=4, action_dim=2, hidden_sizes=(8, 8))
    path = tmp_path / "model.pt"
    agent.save(str(path))
    previous = path.read_bytes()
    with patch("agent.dqn.torch.save", side_effect=OSError("disk full")):
        with pytest.raises(OSError, match="disk full"):
            agent.save(str(path))
    assert path.read_bytes() == previous
    assert list(tmp_path.iterdir()) == [path]
