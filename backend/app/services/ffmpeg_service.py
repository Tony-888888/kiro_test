"""
FFmpeg服务模块
"""
from __future__ import annotations

import subprocess
import json
import os
from typing import Optional, Dict, Any
from app.core.config import settings


class FFmpegService:
    """FFmpeg服务"""
    
    @staticmethod
    def get_video_info(video_path: str) -> Optional[Dict[str, Any]]:
        """
        获取视频信息
        使用ffprobe获取视频元数据
        """
        try:
            cmd = [
                settings.FFPROBE_PATH,
                '-v', 'quiet',
                '-print_format', 'json',
                '-show_format',
                '-show_streams',
                video_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            data = json.loads(result.stdout)
            
            # 提取视频流信息
            video_stream = None
            audio_stream = None
            
            for stream in data.get('streams', []):
                if stream.get('codec_type') == 'video' and video_stream is None:
                    video_stream = stream
                elif stream.get('codec_type') == 'audio' and audio_stream is None:
                    audio_stream = stream
            
            if not video_stream:
                return None
            
            # 提取关键信息
            duration_ms = int(float(data.get('format', {}).get('duration', 0)) * 1000)
            width = video_stream.get('width')
            height = video_stream.get('height')
            fps_str = video_stream.get('r_frame_rate', '0/1')
            
            # 计算帧率
            if '/' in fps_str:
                num, den = map(int, fps_str.split('/'))
                fps = num // den if den != 0 else 0
            else:
                fps = int(fps_str)
            
            codec = video_stream.get('codec_name')
            
            return {
                'duration_ms': duration_ms,
                'width': width,
                'height': height,
                'fps': fps,
                'codec': codec,
                'has_audio': audio_stream is not None
            }
            
        except Exception as e:
            print(f"Error getting video info: {e}")
            return None
    
    @staticmethod
    def extract_audio(
        video_path: str,
        audio_path: str,
        audio_format: str = 'wav'
    ) -> bool:
        """
        从视频中提取音频
        """
        try:
            cmd = [
                settings.FFMPEG_PATH,
                '-i', video_path,
                '-vn',  # 不包含视频
                '-acodec', 'pcm_s16le' if audio_format == 'wav' else 'libmp3lame',
                '-ar', '16000',  # 采样率16kHz,适合语音识别
                '-ac', '1',  # 单声道
                '-y',  # 覆盖输出文件
                audio_path
            ]
            
            subprocess.run(cmd, capture_output=True, check=True)
            return os.path.exists(audio_path)
            
        except Exception as e:
            print(f"Error extracting audio: {e}")
            return False
    
    @staticmethod
    def extract_keyframes(
        video_path: str,
        output_dir: str,
        interval_seconds: int = 5
    ) -> list[str]:
        """
        提取关键帧
        按固定间隔提取关键帧图片
        """
        try:
            os.makedirs(output_dir, exist_ok=True)
            
            # 输出文件名模式
            output_pattern = os.path.join(output_dir, 'frame_%04d.jpg')
            
            cmd = [
                settings.FFMPEG_PATH,
                '-i', video_path,
                '-vf', f'fps=1/{interval_seconds}',  # 每N秒提取一帧
                '-q:v', '2',  # 图片质量
                '-y',  # 覆盖输出文件
                output_pattern
            ]
            
            subprocess.run(cmd, capture_output=True, check=True)
            
            # 获取生成的图片列表
            frames = sorted([
                os.path.join(output_dir, f) 
                for f in os.listdir(output_dir) 
                if f.startswith('frame_') and f.endswith('.jpg')
            ])
            
            return frames
            
        except Exception as e:
            print(f"Error extracting keyframes: {e}")
            return []
    
    @staticmethod
    def create_thumbnail(
        video_path: str,
        thumbnail_path: str,
        time_seconds: int = 0
    ) -> bool:
        """
        创建视频缩略图
        """
        try:
            cmd = [
                settings.FFMPEG_PATH,
                '-i', video_path,
                '-ss', str(time_seconds),  # 定位到指定时间点
                '-vframes', '1',  # 提取一帧
                '-vf', 'scale=320:-1',  # 缩放宽度为320,高度按比例
                '-y',
                thumbnail_path
            ]
            
            subprocess.run(cmd, capture_output=True, check=True)
            return os.path.exists(thumbnail_path)
            
        except Exception as e:
            print(f"Error creating thumbnail: {e}")
            return False
