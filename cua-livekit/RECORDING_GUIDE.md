# 🎥 CUA Recording System Guide

## Overview

This system allows you to record the CUA desktop, save videos, and view them through multiple interfaces.

## Quick Start

### 1. Record a Video

```bash
# Record for 30 seconds at 30 FPS
./scripts/manage_recordings.sh record medium 30 30

# Record for 2 minutes at 15 FPS
./scripts/manage_recordings.sh record medium 15 120

# Record unlimited (press Ctrl+C to stop)
./scripts/manage_recordings.sh record medium 30 0
```

### 2. View Recordings

```bash
# List all recordings
./scripts/manage_recordings.sh list

# View a specific recording
./scripts/manage_recordings.sh view ./recordings/cua_recording_20250910_013306.mp4

# Start web viewer (opens in browser)
./scripts/view_recordings.sh
```

### 3. Manage Recordings

```bash
# Get detailed info about a recording
./scripts/manage_recordings.sh info ./recordings/cua_recording_20250910_013306.mp4

# Delete a recording
./scripts/manage_recordings.sh delete ./recordings/cua_recording_20250910_013306.mp4

# Clean up old recordings (older than 7 days)
./scripts/manage_recordings.sh cleanup 7
```

## Recording Options

### Quality Settings

- **low**: 1M bitrate, ultrafast preset (small files, lower quality)
- **medium**: 3M bitrate, fast preset (balanced)
- **high**: 5M bitrate, medium preset (good quality)
- **ultra**: 10M bitrate, slow preset (best quality, larger files)

### FPS Options

- **1-5 FPS**: Very low resource usage, good for monitoring
- **15 FPS**: Good balance for most use cases
- **30 FPS**: Smooth video, higher resource usage
- **60 FPS**: Very smooth, high resource usage

### Duration Options

- **0**: Unlimited recording (press Ctrl+C to stop)
- **Any number**: Record for that many seconds

## Viewing Options

### 1. Web Viewer (Recommended)

```bash
./scripts/view_recordings.sh
```

- Opens at http://localhost:8080
- Browse all recordings in a web interface
- Play videos directly in browser
- Auto-refreshes every 30 seconds

### 2. Command Line Viewer

```bash
./scripts/manage_recordings.sh view <filename>
```

- Uses FFplay for video playback
- Good for quick viewing
- Supports all standard video controls

### 3. Direct File Access

- Recordings are saved in `./recordings/` directory
- Files are in MP4 format
- Can be opened with any video player

## File Management

### Directory Structure

```
recordings/
├── cua_recording_20250910_013306.mp4  # 10-second recording
├── cua_recording_20250910_013400.mp4  # 2-minute recording
└── ...
```

### File Naming

- Format: `cua_recording_YYYYMMDD_HHMMSS.mp4`
- Timestamp shows when recording started
- Easy to sort chronologically

## Examples

### Example 1: Quick 10-second test

```bash
./scripts/manage_recordings.sh record medium 15 10
./scripts/manage_recordings.sh list
```

### Example 2: Long monitoring session

```bash
# Start recording (unlimited duration)
./scripts/manage_recordings.sh record high 30 0

# In another terminal, start web viewer
./scripts/view_recordings.sh

# Press Ctrl+C to stop recording when done
```

### Example 3: Batch recording with cleanup

```bash
# Record multiple short clips
for i in {1..5}; do
    ./scripts/manage_recordings.sh record medium 15 30
    sleep 5
done

# View all recordings
./scripts/view_recordings.sh

# Clean up after a week
./scripts/manage_recordings.sh cleanup 7
```

## Troubleshooting

### Recording Issues

- **No video captured**: Make sure CUA container is running
- **Empty files**: Check if CUA desktop is active
- **Permission errors**: Ensure recordings directory is writable

### Viewing Issues

- **Web viewer not loading**: Check if port 8080 is available
- **Video not playing**: Ensure file is not corrupted
- **Slow playback**: Try lower quality settings

### Performance Tips

- Use lower FPS for longer recordings
- Use lower quality for storage efficiency
- Clean up old recordings regularly
- Monitor disk space usage

## Advanced Usage

### Custom Recording Script

You can create custom recording scripts by modifying `record_simple.sh`:

- Change bitrate, preset, or codec
- Add audio recording
- Modify resolution or frame rate
- Add filters or effects

### Integration with Other Tools

- Use recordings with video analysis tools
- Process recordings with AI/ML pipelines
- Upload recordings to cloud storage
- Stream recordings to other services

## System Requirements

- Docker or Podman
- FFmpeg (in CUA container)
- Python 3 (for web viewer)
- Modern web browser (for web viewer)
- Sufficient disk space for recordings
