# Lightning Picker

このスクリプトは雷のある日の夜空を写した動画から雷の部分だけを切り出すためのものです。

稲妻の瞬間の画像を書き出すモードと稲妻の前後の数秒間を含む動画を書き出すモードがあります。

## 使い方

```
./.venv/bin/python -m lightning_picker --input <input_video> --output <output_video> [--threshold <threshold>] [--min-duration <seconds>] [--max-duration <seconds>] [--mode <image|video>] [--pre-seconds <seconds>] [--post-seconds <seconds>] [--skip-initial <seconds>] [--skip-final <seconds>]
```

## 実装

* Python関係
  * Pythonのバージョンは3.13を想定。
  * 環境は`./.venv`内に構築する。
  * 型ヒントを利用する。
  * テストは`pytest`を利用する。
  * `setup.py`を用意し、`pip install -e .`でインストールできるようにする。
* `ffmpeg`コマンドが利用可能であることが前提。
* 稲妻が写っているかの判定
  * 稲妻は1秒程度の長さで動画に写っており、その期間の中でも明るさが変化する。
  * 稲妻が写っているかどうかは、フレームごとの画像の平均値が、平均値の中央値よりも十分大きい（1σ以上？）かどうかで判定する。
  * そのようなフレームが連続して写っている場合、稲妻が写っていると判定する。

## サンプル

* `./example/IMG_8298.MOV`という動画をうまく処理できるように処理する。
* この動画には200回以上の稲妻が写っている。
