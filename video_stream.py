"""Bounded video playback with optional desktop decoders, no audio track."""
import math
from pathlib import Path


class VideoStream:
    def __init__(self, path, target_fps, convert):
        self.path = str(path)
        self.convert = convert
        self.decoder = None
        self.next_index = 0
        self.cached = None
        self.cached_index = -1
        self.cv = None
        try:
            import cv2
            self.cv = cv2
            reader = cv2.VideoCapture(self.path)
            try:
                if not reader.isOpened():
                    raise ValueError("Video unavailable")
                frames = int(reader.get(cv2.CAP_PROP_FRAME_COUNT))
                fps = reader.get(cv2.CAP_PROP_FPS)
            finally:
                reader.release()
        except (ImportError, OSError, ValueError, RuntimeError):
            self.cv = None
            import imageio
            reader = imageio.get_reader(self.path)
            try:
                metadata = reader.get_meta_data()
                fps = metadata["fps"]
                frames = round(metadata["duration"] * fps)
            finally:
                reader.close()
        if not math.isfinite(fps) or fps <= 0 or frames <= 0:
            raise ValueError("Invalid video duration")
        self.step = max(1, round(fps / target_fps))
        self.fps = fps / self.step
        self.count = math.ceil(frames / self.step)

    def __len__(self):
        return self.count

    def close(self):
        if self.decoder is not None:
            if self.cv:
                self.decoder.release()
            else:
                self.decoder.close()
        self.decoder = None
        self.cached = None
        self.cached_index = -1
        self.next_index = 0

    def __del__(self):
        self.close()

    def __getitem__(self, index):
        if index < 0 or index >= self.count:
            raise IndexError(index)
        if self.cached_index == index:
            return self.cached
        target = index * self.step
        if self.cv:
            if self.decoder is None:
                self.decoder = self.cv.VideoCapture(self.path)
            if target < self.next_index or target - self.next_index > self.step * 3:
                self.decoder.set(self.cv.CAP_PROP_POS_FRAMES, target)
                self.next_index = target
            while self.next_index < target:
                if not self.decoder.grab():
                    raise ValueError("Missing video frame")
                self.next_index += 1
            ok, frame = self.decoder.read()
            if not ok:
                raise ValueError("Missing video frame")
            self.next_index += 1
            rgb = self.cv.cvtColor(frame, self.cv.COLOR_BGR2RGB)
        else:
            if self.decoder is None:
                import imageio
                self.decoder = imageio.get_reader(self.path)
            rgb = self.decoder.get_data(target)
        self.cached = self.convert(rgb)
        self.cached_index = index
        return self.cached


class FrameFolder:
    fps = 30.

    def __init__(self, folder):
        self.paths = sorted(p for p in Path(folder).glob("*") if p.suffix.lower() in (".jpg", ".jpeg", ".png"))

    def __len__(self):
        return len(self.paths)

    def __getitem__(self, index):
        import pygame
        return pygame.image.load(str(self.paths[index])).convert()
