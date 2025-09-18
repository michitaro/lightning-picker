#!/usr/bin/env python3
"""
Lightning Picker メインモジュール
コマンドライン引数の解析とメイン処理の実行
"""

import argparse
import sys
from pathlib import Path

from .core import LightningDetector


def create_parser() -> argparse.ArgumentParser:
    """コマンドライン引数パーサーを作成"""
    parser = argparse.ArgumentParser(
        description="雷のある日の夜空を写した動画から雷の部分だけを切り出すツール",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    
    parser.add_argument(
        "--input",
        required=True,
        type=Path,
        help="入力動画ファイルパス",
    )
    
    parser.add_argument(
        "--output",
        required=True,
        type=Path,
        help="出力ファイルパス（画像またはディレクトリ）",
    )
    
    parser.add_argument(
        "--threshold",
        type=float,
        default=1.0,
        help="稲妻検出の閾値（標準偏差の倍数、デフォルト: 1.0）",
    )
    
    parser.add_argument(
        "--min-duration",
        type=float,
        default=0.1,
        help="稲妻として認識する最小継続時間（秒、デフォルト: 0.1）",
    )
    
    parser.add_argument(
        "--max-duration",
        type=float,
        default=2.0,
        help="稲妻として認識する最大継続時間（秒、デフォルト: 2.0）",
    )
    
    parser.add_argument(
        "--mode",
        choices=["image", "video"],
        default="image",
        help="出力モード（image: 稲妻の瞬間の画像、video: 前後数秒の動画、デフォルト: image）",
    )
    
    parser.add_argument(
        "--pre-seconds",
        type=float,
        default=1.0,
        help="動画モード時の稲妻前の秒数（デフォルト: 1.0）",
    )
    
    parser.add_argument(
        "--post-seconds",
        type=float,
        default=1.0,
        help="動画モード時の稲妻後の秒数（デフォルト: 1.0）",
    )
    
    parser.add_argument(
        "--skip-initial",
        type=float,
        default=0.0,
        help="動画開始から無視する秒数（デフォルト: 0.0）",
    )
    
    parser.add_argument(
        "--skip-final",
        type=float,
        default=0.0,
        help="動画終了前から無視する秒数（デフォルト: 0.0）",
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="詳細な出力を表示",
    )
    
    return parser


def main() -> None:
    """メイン関数"""
    parser = create_parser()
    args = parser.parse_args()
    
    # 入力ファイルの存在確認
    if not args.input.exists():
        print(f"エラー: 入力ファイル '{args.input}' が見つかりません", file=sys.stderr)
        sys.exit(1)
    
    # 出力ディレクトリの作成
    if args.mode == "image" or args.mode == "video":
        args.output.mkdir(parents=True, exist_ok=True)
    
    try:
        # Lightning Detector の初期化
        detector = LightningDetector(
            threshold=args.threshold,
            min_duration=args.min_duration,
            max_duration=args.max_duration,
            skip_initial=args.skip_initial,
            skip_final=args.skip_final,
            verbose=args.verbose,
        )
        
        # 稲妻検出と出力
        if args.mode == "image":
            detector.extract_lightning_images(args.input, args.output)
        elif args.mode == "video":
            detector.extract_lightning_videos(
                args.input, 
                args.output, 
                args.pre_seconds, 
                args.post_seconds
            )
        
        if args.verbose:
            print("処理完了")
            
    except Exception as e:
        print(f"エラー: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()