# Python Worker Dependencies

Core dependencies for the Python environment
- python>=3.9

ML Frameworks for the models
- tensorflow
- torch
- torchaudio
- Optional: torchaudio-ffmpeg if needed for robust audio loading

Spleeter dependencies (Deezer)
- spleeter

Open-Unmix (UMX) dependencies
- openunmix

Utility for audio processing (used by Demucs/UVR)
- ffmpeg-python

Dependency for interacting with cloud storage (e.g., AWS S3)
- boto3
- or google-cloud-storage

Dependency for connecting to the queue (e.g., Redis client)
- redis
- or another queue client (e.g., pika for RabbitMQ, boto3 for SQS)