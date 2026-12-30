"""Frame integrity checks shared by the evaluator and M00. No truth inputs."""
import hashlib
import cv2
import numpy as np


class StreamAudit:
    def __init__(self):
        self.last = None
        self.hashes = None
        self.runs = [0] * 6

    def observe(self, frame, views, radar):
        if type(frame) is not int or self.last is not None and frame != self.last + 1:
            raise ValueError("frame discontinuity")
        if len(views) != 6 or len(radar) % 16 or not np.isfinite(np.frombuffer(radar, np.float32)).all():
            raise ValueError("invalid sensor packet")
        std, hashes = [], []
        for i, image in enumerate(views):
            shape = (540, 960, 4) if i == 0 else (216, 384, 4)
            if image.dtype != np.uint8 or image.shape != shape:
                raise ValueError("camera layout")
            pixels = cv2.cvtColor(image,cv2.COLOR_BGRA2BGR)
            std.append(float(cv2.meanStdDev(pixels.reshape(-1,1))[1][0,0]))
            if std[-1] < 1:
                raise ValueError("blank camera " + str(i))
            hashes.append(hashlib.blake2b(pixels, digest_size=16).hexdigest())
        self.runs = [self.runs[i] + 1 if self.hashes and self.hashes[i] == h else 1
                     for i, h in enumerate(hashes)]
        self.last, self.hashes = frame, hashes
        return dict(frame=frame, radar=len(radar)//16, std=std, hashes=hashes, runs=self.runs[:])
