# Copyright 2026 The MediaPipe Authors.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Run real-time gesture recognition with a custom .task model."""

import argparse

import cv2
from mediapipe.tasks import python
from mediapipe.tasks.python import vision


def main():
  parser = argparse.ArgumentParser(description='Recognize gestures from webcam.')
  parser.add_argument(
      '--model',
      default='models/gesture_recognizer.task',
      help='Path to gesture_recognizer.task.',
  )
  parser.add_argument('--camera', type=int, default=0)
  parser.add_argument('--num-hands', type=int, default=1)
  args = parser.parse_args()

  options = vision.GestureRecognizerOptions(
      base_options=python.BaseOptions(model_asset_path=args.model),
      num_hands=args.num_hands,
      min_hand_detection_confidence=0.5,
      min_hand_presence_confidence=0.5,
      min_tracking_confidence=0.5,
  )
  recognizer = vision.GestureRecognizer.create_from_options(options)

  cap = cv2.VideoCapture(args.camera)
  if not cap.isOpened():
    raise RuntimeError(f'Cannot open camera index {args.camera}')

  print('Press q to quit.')

  while cap.isOpened():
    ok, frame = cap.read()
    if not ok:
      break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = vision.Image(image_format=vision.ImageFormat.SRGB, data=rgb)
    result = recognizer.recognize(mp_image)

    text = 'No gesture'
    if result.gestures:
      for gestures in result.gestures:
        if gestures:
          top = gestures[0]
          text = f'{top.category_name} ({top.score:.2f})'

    cv2.putText(
        frame,
        text,
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2,
    )
    cv2.imshow('Gesture Recognizer', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
      break

  cap.release()
  cv2.destroyAllWindows()


if __name__ == '__main__':
  main()
