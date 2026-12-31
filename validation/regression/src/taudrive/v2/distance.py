# Extracted from upstream_v2/openpilot/openpilot-8acf04083f23506c550aec6d19a8725c7c90a737/openpilot/selfdrive/controls/lib/longitudinal_mpc_lib/long_mpc.py (LICENSE.openpilot)
COMFORT_BRAKE=2.5
STOP_DISTANCE=6.0
def get_stopped_equivalence_factor(v_lead, brake=COMFORT_BRAKE):
  return (v_lead**2) / (2 * brake)

def get_safe_obstacle_distance(v_ego, t_follow):
  return (v_ego**2) / (2 * COMFORT_BRAKE) + t_follow * v_ego + STOP_DISTANCE

