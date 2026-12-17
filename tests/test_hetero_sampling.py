"""Check the evaluation clock without launching SUMO."""
from unittest.mock import Mock, patch

import evaluate_hetero as evaluation


def test_all_simulation_steps_contribute_to_the_mean():
    cfg = {"env": dict(min_green=5, yellow_time=2, all_red_time=1, decision_interval=5),
           "agent": {"hidden_sizes": [16]}, "reward": {}}
    env = Mock()
    env.reset.return_value = (None, {})
    conn = Mock()
    count = len(evaluation.INCOMING_LANES)

    with patch.object(evaluation, "DQNAgent"), patch.object(
        evaluation, "TrafficSignalEnv", return_value=env
    ) as factory:
        def step(action):
            sample = factory.call_args.kwargs["on_sim_step"]
            for value in (0, 3, 9):
                conn.lane.getWaitingTime.return_value = value
                conn.lane.getLastStepHaltingNumber.return_value = value // 3
                sample(conn)
            return None, 0, False, True, {"sim_time": 3, "arrived": 1}

        env.step.side_effect = step
        metrics = evaluation.run_dqn(cfg, "unused.pt", True, 3, 42)

    assert metrics["avg_wait"] == 4 * count
    assert metrics["avg_queue"] == round(4 * count / 3, 3)
    assert metrics["throughput_per_hour"] == 1200
    env.close.assert_called_once()
