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
"""Train a custom gesture recognizer model with MediaPipe Model Maker."""

import argparse
import os

from mediapipe_model_maker import gesture_recognizer


def main():
  parser = argparse.ArgumentParser(description='Train custom gesture recognizer.')
  parser.add_argument(
      '--data',
      default='data',
      help='Root directory containing gesture subfolders.',
  )
  parser.add_argument(
      '--export',
      default='models',
      help='Directory to save exported model files.',
  )
  parser.add_argument('--epochs', type=int, default=15)
  parser.add_argument('--batch-size', type=int, default=4)
  parser.add_argument('--learning-rate', type=float, default=0.001)
  args = parser.parse_args()

  os.makedirs(args.export, exist_ok=True)

  print('Loading dataset from:', args.data)
  data = gesture_recognizer.Dataset.from_folder(dirname=args.data)
  train_data, rest_data = data.split(0.8)
  validation_data, test_data = rest_data.split(0.5)

  print('Training...')
  model = gesture_recognizer.GestureRecognizer.create(
      train_data=train_data,
      validation_data=validation_data,
      options=gesture_recognizer.GestureRecognizerOptions(
          hparams=gesture_recognizer.HParams(
              export_dir=args.export,
              epochs=args.epochs,
              batch_size=args.batch_size,
              learning_rate=args.learning_rate,
          )
      ),
  )

  print('Evaluating on test split...')
  metrics = model.evaluate(test_data)
  print('Test metrics:', metrics)

  model.export_model()
  model_path = os.path.join(args.export, 'gesture_recognizer.task')
  print('Exported model:', model_path)


if __name__ == '__main__':
  main()
