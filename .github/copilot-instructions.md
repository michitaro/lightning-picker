# Lightning Picker プロジェクト - GitHub Copilot 指示書

## プロジェクト概要

Lightning Pickerは、雷のある日の夜空を写した動画から雷の部分だけを切り出すPythonツールです。

## 技術スタック

- Python 3.13以降
- OpenCV（動画処理）
- NumPy（数値計算）
- FFmpeg（動画編集）
- pytest（テスト）

## コーディング規約

### Python コーディングスタイル

1. **型ヒント**
   - 必ず型ヒントを使用する
   - Python 3.13の新しい型システムを活用
   - `List[int]` → `list[int]`
   - `Optional[int]` → `int | None`
   - `Union[str, int]` → `str | int`

2. **import順序**
   - 標準ライブラリ
   - サードパーティライブラリ
   - ローカルモジュール（相対import）

3. **関数・クラス定義**
   - docstringを必ず記述（Google形式）
   - 引数と戻り値の説明を含める
   - 例外処理を適切に実装

4. **変数命名**
   - snake_case を使用
   - 意味のある名前を付ける
   - 略語は避ける（必要な場合はコメントで説明）

### ファイル構成

```
lightning_picker/
├── __init__.py          # パッケージ初期化
├── main.py             # CLI エントリーポイント
├── core.py             # 稲妻検出アルゴリズム
└── utils.py            # ユーティリティ関数（必要に応じて）
```

### 稲妻検出アルゴリズム

1. **フレーム解析**
   - 各フレームをグレースケール変換
   - 平均明度を計算
   - 中央値と標準偏差で閾値決定

2. **イベント検出**
   - 閾値を超えるフレームを特定
   - 連続するフレームをグループ化
   - 最小・最大継続時間でフィルタリング

3. **出力処理**
   - 画像モード: ピーク明度フレームを保存
   - 動画モード: 前後数秒を含むクリップを作成

## 開発ワークフロー

### 環境構築

```bash
# 仮想環境作成・アクティベート
python3.13 -m venv .venv
source .venv/bin/activate  # または .venv/bin/activate.fish

# パッケージインストール
pip install -e .
pip install -e ".[dev]"  # 開発依存関係も含む
```

### テスト実行

```bash
# 全テスト実行
pytest

# カバレッジ付きテスト
pytest --cov=lightning_picker

# 特定のテストファイル
pytest tests/test_core.py
```

### コード品質チェック

```bash
# フォーマット
black lightning_picker/

# Lint
flake8 lightning_picker/

# 型チェック
mypy lightning_picker/
```

## 使用例

### 画像抽出モード

```bash
./.venv/bin/python -m lightning_picker \
    --input example/IMG_8298.MOV \
    --output output/images/ \
    --mode image \
    --threshold 1.5 \
    --verbose
```

### 動画クリップモード

```bash
./.venv/bin/python -m lightning_picker \
    --input example/IMG_8298.MOV \
    --output output/videos/ \
    --mode video \
    --pre-seconds 2.0 \
    --post-seconds 2.0 \
    --verbose
```

## 注意事項

1. **ffmpegの依存関係**
   - システムにffmpegがインストールされている必要がある
   - macOS: `brew install ffmpeg`
   - Ubuntu: `sudo apt install ffmpeg`

2. **メモリ使用量**
   - 大きな動画ファイルでは大量のメモリを使用する可能性
   - フレームを逐次処理してメモリ効率を向上

3. **パフォーマンス**
   - OpenCVの並列処理を活用
   - 必要に応じてマルチプロセシングを検討

## 拡張予定機能

- [ ] GPU加速対応（OpenCV CUDA）
- [ ] 複数動画の一括処理
- [ ] Web UIインターフェース
- [ ] 稲妻の分類・ラベリング機能
- [ ] 統計情報出力（稲妻回数、間隔など）