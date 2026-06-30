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
"""Collect hand gesture images from a webcam for Model Maker training."""

import argparse
import os

import cv2


def main():
  parser = argparse.ArgumentParser(description='Collect gesture training images.')
  parser.add_argument(
      '--gesture',
      required=True,
      help='Gesture label name, e.g. none, rock, peace.',
  )
  parser.add_argument(
      '--output',
      required=True,
      help='Output directory for saved images.',
  )
  parser.add_argument(
      '--camera',
      type=int,
      default=0,
      help='Camera device index.',
  )
  args = parser.parse_args()

  os.makedirs(args.output, exist_ok=True)
  existing = [
      f for f in os.listdir(args.output)
      if f.lower().endswith(('.jpg', '.jpeg', '.png'))
  ]
  count = len(existing)

  cap = cv2.VideoCapture(args.camera)
  if not cap.isOpened():
    raise RuntimeError(f'Cannot open camera index {args.camera}')

  print(f'Collecting gesture: {args.gesture}')
  print(f'Output directory: {args.output}')
  print('Press SPACE to save, q to quit.')

  while cap.isOpened():
    ok, frame = cap.read()
    if not ok:
      break

    label = f'{args.gesture} | saved: {count}'
    cv2.putText(
        frame,
        label,
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2,
    )
    cv2.imshow('Collect Gesture Images', frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord(' '):
      path = os.path.join(args.output, f'{args.gesture}_{count:04d}.jpg')
      cv2.imwrite(path, frame)
      count += 1
      print('saved:', path)
    elif key == ord('q'):
      break

  cap.release()
  cv2.destroyAllWindows()
  print(f'Done. Total images: {count}')


if __name__ == '__main__':
  main()
