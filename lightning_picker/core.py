"""
Lightning Detector のコア機能実装
動画からの稲妻検出アルゴリズム
"""

import cv2
import numpy as np
import ffmpeg
from pathlib import Path
from dataclasses import dataclass
import tempfile
import os


@dataclass
class LightningEvent:
    """稲妻イベントの情報"""
    start_frame: int
    end_frame: int
    start_time: float
    end_time: float
    peak_frame: int
    peak_time: float
    peak_brightness: float


class LightningDetector:
    """稲妻検出器"""
    
    def __init__(
        self,
        threshold: float = 1.0,
        min_duration: float = 0.1,
        max_duration: float = 2.0,
        skip_initial: float = 0.0,
        skip_final: float = 0.0,
        verbose: bool = False,
    ):
        """
        初期化
        
        Args:
            threshold: 稲妻検出の閾値（標準偏差の倍数）
            min_duration: 最小継続時間（秒）
            max_duration: 最大継続時間（秒）
            skip_initial: 動画開始から無視する秒数
            skip_final: 動画終了前から無視する秒数
            verbose: 詳細出力フラグ
        """
        self.threshold = threshold
        self.min_duration = min_duration
        self.max_duration = max_duration
        self.skip_initial = skip_initial
        self.skip_final = skip_final
        self.verbose = verbose
    
    def _log(self, message: str) -> None:
        """ログ出力"""
        if self.verbose:
            print(message)
    
    def _analyze_brightness(self, video_path: Path) -> tuple[list[float], float]:
        """
        動画の各フレームの明度を解析
        
        Args:
            video_path: 動画ファイルパス
            
        Returns:
            (明度リスト, FPS)
        """
        self._log(f"動画解析開始: {video_path}")
        
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise ValueError(f"動画ファイルを開けません: {video_path}")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # スキップするフレーム数を計算
        skip_initial_frames = int(self.skip_initial * fps)
        skip_final_frames = int(self.skip_final * fps)
        
        self._log(f"FPS: {fps}, 総フレーム数: {total_frames}")
        self._log(f"開始スキップフレーム: {skip_initial_frames}, 終了スキップフレーム: {skip_final_frames}")
        
        brightness_values = []
        frame_number = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # スキップ範囲の判定
            if frame_number < skip_initial_frames:
                frame_number += 1
                continue
            if skip_final_frames > 0 and frame_number >= total_frames - skip_final_frames:
                break
            
            # グレースケール変換して平均明度を計算
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            mean_brightness = np.mean(gray)
            brightness_values.append(mean_brightness)
            
            frame_number += 1
            
            if frame_number % 1000 == 0:
                self._log(f"フレーム {frame_number} / {total_frames} 処理中...")
        
        cap.release()
        self._log(f"明度解析完了: {len(brightness_values)} フレーム")
        
        return brightness_values, fps
    
    def _detect_lightning_events(
        self, 
        brightness_values: list[float], 
        fps: float
    ) -> list[LightningEvent]:
        """
        明度データから稲妻イベントを検出
        
        Args:
            brightness_values: 各フレームの明度リスト
            fps: フレームレート
            
        Returns:
            稲妻イベントのリスト
        """
        if len(brightness_values) == 0:
            return []
        
        # 統計値計算
        brightness_array = np.array(brightness_values)
        median_brightness = np.median(brightness_array)
        std_brightness = np.std(brightness_array)
        threshold_value = median_brightness + self.threshold * std_brightness
        
        self._log(f"明度統計: 中央値={median_brightness:.2f}, 標準偏差={std_brightness:.2f}")
        self._log(f"閾値: {threshold_value:.2f}")
        
        # 閾値を超えるフレームを特定
        bright_frames = brightness_array > threshold_value
        
        # 連続する明るいフレームをグループ化
        events = []
        in_event = False
        event_start = 0
        
        for i, is_bright in enumerate(bright_frames):
            if is_bright and not in_event:
                # イベント開始
                in_event = True
                event_start = i
            elif not is_bright and in_event:
                # イベント終了
                in_event = False
                event_end = i - 1
                
                # 継続時間をチェック
                duration = (event_end - event_start + 1) / fps
                if self.min_duration <= duration <= self.max_duration:
                    # ピーク明度とそのフレームを見つける
                    event_brightness = brightness_array[event_start:event_end + 1]
                    peak_idx = np.argmax(event_brightness)
                    peak_frame = event_start + peak_idx
                    
                    event = LightningEvent(
                        start_frame=event_start,
                        end_frame=event_end,
                        start_time=event_start / fps,
                        end_time=event_end / fps,
                        peak_frame=peak_frame,
                        peak_time=peak_frame / fps,
                        peak_brightness=brightness_values[peak_frame]
                    )
                    events.append(event)
        
        # 最後のフレームでイベントが続いている場合
        if in_event:
            event_end = len(brightness_values) - 1
            duration = (event_end - event_start + 1) / fps
            if self.min_duration <= duration <= self.max_duration:
                event_brightness = brightness_array[event_start:event_end + 1]
                peak_idx = np.argmax(event_brightness)
                peak_frame = event_start + peak_idx
                
                event = LightningEvent(
                    start_frame=event_start,
                    end_frame=event_end,
                    start_time=event_start / fps,
                    end_time=event_end / fps,
                    peak_frame=peak_frame,
                    peak_time=peak_frame / fps,
                    peak_brightness=brightness_values[peak_frame]
                )
                events.append(event)
        
        self._log(f"稲妻イベント検出: {len(events)} 個")
        
        return events
    
    def extract_lightning_images(self, input_path: Path, output_dir: Path) -> None:
        """
        稲妻の瞬間の画像を抽出
        
        Args:
            input_path: 入力動画パス
            output_dir: 出力ディレクトリ
        """
        # 明度解析
        brightness_values, fps = self._analyze_brightness(input_path)
        
        # 稲妻イベント検出
        events = self._detect_lightning_events(brightness_values, fps)
        
        if not events:
            self._log("稲妻イベントが見つかりませんでした")
            return
        
        # 動画を開く
        cap = cv2.VideoCapture(str(input_path))
        if not cap.isOpened():
            raise ValueError(f"動画ファイルを開けません: {input_path}")
        
        skip_initial_frames = int(self.skip_initial * fps)
        
        # 各イベントのピークフレームを保存
        for i, event in enumerate(events):
            # 実際のフレーム位置（スキップ分を考慮）
            actual_frame = event.peak_frame + skip_initial_frames
            
            cap.set(cv2.CAP_PROP_POS_FRAMES, actual_frame)
            ret, frame = cap.read()
            
            if ret:
                output_path = output_dir / f"lightning_{i+1:04d}_frame_{actual_frame:06d}.png"
                cv2.imwrite(str(output_path), frame)
                self._log(f"画像保存: {output_path} (時刻: {event.peak_time:.2f}秒)")
        
        cap.release()
        self._log(f"画像抽出完了: {len(events)} 枚")
    
    def extract_lightning_videos(
        self, 
        input_path: Path, 
        output_dir: Path, 
        pre_seconds: float, 
        post_seconds: float
    ) -> None:
        """
        稲妻の前後数秒の動画クリップを抽出
        
        Args:
            input_path: 入力動画パス
            output_dir: 出力ディレクトリ
            pre_seconds: 稲妻前の秒数
            post_seconds: 稲妻後の秒数
        """
        # 明度解析
        brightness_values, fps = self._analyze_brightness(input_path)
        
        # 稲妻イベント検出
        events = self._detect_lightning_events(brightness_values, fps)
        
        if not events:
            self._log("稲妻イベントが見つかりませんでした")
            return
        
        # 各イベントの動画クリップを作成
        for i, event in enumerate(events):
            # クリップの開始・終了時刻
            clip_start = max(0, event.start_time - pre_seconds + self.skip_initial)
            clip_end = event.end_time + post_seconds + self.skip_initial
            
            output_path = output_dir / f"lightning_{i+1:04d}_clip.mp4"
            
            try:
                # ffmpeg-pythonを使用して動画クリップを抽出
                (
                    ffmpeg
                    .input(str(input_path), ss=clip_start, t=clip_end - clip_start)
                    .output(str(output_path), vcodec='libx264', acodec='aac')
                    .overwrite_output()
                    .run(quiet=not self.verbose)
                )
                
                self._log(f"動画クリップ保存: {output_path} ({clip_start:.2f}秒 - {clip_end:.2f}秒)")
                
            except ffmpeg.Error as e:
                self._log(f"動画クリップ作成エラー: {e}")
        
        self._log(f"動画クリップ抽出完了: {len(events)} 個")