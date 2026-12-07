"""Integration checks for the signal controller's Gymnasium transitions."""
from pathlib import Path
import shutil

import pytest

from env.traffic_env import TrafficSignalEnv

pytestmark = pytest.mark.skipif(shutil.which("sumo") is None, reason="requires SUMO")
NETWORK = Path(__file__).resolve().parents[1] / "network"
CONFIG = NETWORK / "intersection_balanced.sumocfg"


def test_hold_switch_and_minimum_green():
    env = TrafficSignalEnv(str(CONFIG))
    try:
        env.reset(seed=7)
        _, _, _, _, info = env.step(1)
        assert not info["switched"]
        assert info["reward_components"]["switch_penalty"] == 0
        for _ in range(12):
            obs, _, _, _, _ = env.step(0)
            assert obs[-7:-1].argmax() == 0
        obs, _, _, _, info = env.step(1)
        assert info["switched"] and info["reward_components"]["switch_penalty"] < 0
        assert obs[-7:-1].argmax() == 3
        obs, _, _, _, info = env.step(0)
        assert not info["switched"] and obs[-1] == 1
        assert env.step(0)[4]["switched"]
    finally:
        env.close()


def test_cutoff_during_clearance():
    env = TrafficSignalEnv(str(CONFIG), config={"max_sim_time": 11})
    try:
        env.reset(seed=7)
        env.step(0)
        env.step(0)
        obs, _, terminated, truncated, info = env.step(1)
        assert info["sim_time"] == 11
        assert not terminated and truncated
        assert obs[-7:-1].argmax() == 1  # Still in NS yellow.
    finally:
        env.close()


def test_exhausted_demand_is_terminal(tmp_path):
    for name in ["intersection.net.xml", "tls.add.xml", CONFIG.name]:
        shutil.copy(NETWORK / name, tmp_path)
    (tmp_path / "intersection_balanced.rou.xml").write_text(
        '<routes><vehicle id="only" depart="0"><route edges="N_in S_out"/></vehicle></routes>'
    )
    env = TrafficSignalEnv(str(tmp_path / CONFIG.name))
    try:
        env.reset(seed=7)
        for _ in range(100):
            _, _, terminated, truncated, info = env.step(0)
            if terminated or truncated:
                break
        assert terminated and not truncated
        assert info["arrived"] == 1
    finally:
        env.close()
