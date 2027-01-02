"""The authors' agent inside the official evaluator, with the switches of our arms. See ready_drive.driver, which does the same for our own routes."""
import os
import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agent_simlingo import LingoAgent
from ready_speech import speaker

WRITE = 5        # a new sentence every quarter of a second, a new plan every step


def get_entry_point():
    return 'ReadyAgent'


class ReadyAgent(LingoAgent):
    def setup(self, path, route_index=None):
        super().setup(path, route_index)
        self.config.eval_route_as, self.config.use_cot = os.environ['READY_GOAL'], os.environ['READY_COMMENT'] == '1'
        lm = self.model.language_model
        lm.model = lm.model.float().merge_and_unload().to(torch.bfloat16)
        self.say = None
        lm.greedy_sample = speaker(lm, self.tokenizer, self.device, lambda: self.say, lambda: self.step % WRITE == 0)
