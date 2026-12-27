import React, { useState, useRef, useCallback } from 'react';

interface WebcamRecorderProps {
  onRecordingComplete: (videoBlob: Blob, videoUrl: string) => void;
  onCancel: () => void;
}

export const WebcamRecorder: React.FC<WebcamRecorderProps> = ({ onRecordingComplete, onCancel }) => {
  const [isRecording, setIsRecording] = useState(false);
  const [recordingTime, setRecordingTime] = useState(0);
  const [stream, setStream] = useState<MediaStream | null>(null);
  const [error, setError] = useState<string>('');

  const videoRef = useRef<HTMLVideoElement>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const timerRef = useRef<NodeJS.Timeout | null>(null);

  const startWebcam = useCallback(async () => {
    try {
      const mediaStream = await navigator.mediaDevices.getUserMedia({
        video: {
          width: { ideal: 1280 },
          height: { ideal: 720 },
          facingMode: 'user'
        },
        audio: true
      });
      
      setStream(mediaStream);
      if (videoRef.current) {
        videoRef.current.srcObject = mediaStream;
      }
      setError('');
    } catch (err) {
      console.error('Error accessing webcam:', err);
      setError('Unable to access webcam. Please check your permissions.');
    }
  }, []);

  const stopWebcam = useCallback(() => {
    if (stream) {
      stream.getTracks().forEach(track => track.stop());
      setStream(null);
    }
  }, [stream]);

  const startRecording = useCallback(() => {
    if (!stream) return;

    try {
      const mediaRecorder = new MediaRecorder(stream, {
        mimeType: 'video/webm;codecs=vp8,opus'
      });

      chunksRef.current = [];

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunksRef.current.push(event.data);
        }
      };

      mediaRecorder.onstop = () => {
        const blob = new Blob(chunksRef.current, { type: 'video/webm' });
        const videoUrl = URL.createObjectURL(blob);
        
        // Save to localStorage with structured metadata for organization
        const reader = new FileReader();
        reader.onloadend = () => {
          const base64data = reader.result as string;
          const timestamp = Date.now();
          const dateStr = new Date(timestamp).toISOString().split('T')[0];
          const fileName = `recorded_video_${timestamp}.webm`;
          
          // Create structured storage with video metadata
          const recordings = JSON.parse(localStorage.getItem('athleteq_recordings') || '[]');
          const videoMetadata = {
            id: timestamp,
            fileName,
            timestamp,
            date: dateStr,
            base64: base64data,
            size: blob.size,
            duration: recordingTime,
            type: 'video/webm',
            status: 'stored' // can be: stored, analyzed, archived
          };
          
          recordings.push(videoMetadata);
          
          // Keep only last 10 recordings to manage storage
          const recentRecordings = recordings.slice(-10);
          localStorage.setItem('athleteq_recordings', JSON.stringify(recentRecordings));
          
          // Also save the latest video separately for quick access
          localStorage.setItem('athleteq_latest_recording', JSON.stringify(videoMetadata));
          
          console.log(`Video saved: ${fileName} (${(blob.size / 1024 / 1024).toFixed(2)} MB)`);
        };
        reader.readAsDataURL(blob);

        onRecordingComplete(blob, videoUrl);
      };

      mediaRecorder.start();
      mediaRecorderRef.current = mediaRecorder;
      setIsRecording(true);
      setRecordingTime(0);

      // Start timer
      timerRef.current = setInterval(() => {
        setRecordingTime(prev => prev + 1);
      }, 1000);
    } catch (err) {
      console.error('Error starting recording:', err);
      setError('Failed to start recording. Please try again.');
    }
  }, [stream, onRecordingComplete]);

  const stopRecording = useCallback(() => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      
      if (timerRef.current) {
        clearInterval(timerRef.current);
        timerRef.current = null;
      }

      stopWebcam();
    }
  }, [isRecording, stopWebcam]);

  const handleCancel = () => {
    stopWebcam();
    if (timerRef.current) {
      clearInterval(timerRef.current);
    }
    onCancel();
  };

  React.useEffect(() => {
    startWebcam();
    return () => {
      stopWebcam();
      if (timerRef.current) {
        clearInterval(timerRef.current);
      }
    };
  }, []);

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-gray-900 to-gray-800 p-4 flex items-center justify-center">
      <div className="w-full max-w-4xl bg-gray-800/50 rounded-2xl shadow-2xl backdrop-blur-sm border border-gray-700 p-8">
        <h2 className="text-3xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-teal-300 to-blue-500 mb-6 text-center">
          Record Your Performance
        </h2>

        {error && (
          <div className="mb-4 p-4 bg-red-900/50 border border-red-500 rounded-lg text-red-200">
            {error}
          </div>
        )}

        <div className="relative bg-black rounded-lg overflow-hidden mb-6" style={{ aspectRatio: '16/9' }}>
          <video
            ref={videoRef}
            autoPlay
            playsInline
            muted
            className="w-full h-full object-cover"
          />
          
          {isRecording && (
            <div className="absolute top-4 left-4 flex items-center space-x-2">
              <div className="w-3 h-3 bg-red-500 rounded-full animate-pulse"></div>
              <span className="text-white font-mono text-lg bg-black/50 px-3 py-1 rounded">
                {formatTime(recordingTime)}
              </span>
            </div>
          )}
        </div>

        <div className="flex gap-4">
          <button
            onClick={handleCancel}
            className="flex-1 px-6 py-3 text-lg font-semibold text-white bg-gray-600 rounded-lg hover:bg-gray-700 transition-all duration-300 focus:outline-none focus:ring-4 focus:ring-gray-500"
          >
            Cancel
          </button>
          
          {!isRecording ? (
            <button
              onClick={startRecording}
              disabled={!stream}
              className="flex-1 px-6 py-3 text-lg font-semibold text-white bg-red-600 rounded-lg hover:bg-red-700 transition-all duration-300 transform hover:scale-105 focus:outline-none focus:ring-4 focus:ring-red-500 disabled:bg-gray-700 disabled:cursor-not-allowed"
            >
              Start Recording
            </button>
          ) : (
            <button
              onClick={stopRecording}
              className="flex-1 px-6 py-3 text-lg font-semibold text-white bg-blue-600 rounded-lg hover:bg-blue-700 transition-all duration-300 transform hover:scale-105 focus:outline-none focus:ring-4 focus:ring-blue-500"
            >
              Stop & Analyze
            </button>
          )}
        </div>

        <p className="text-center text-sm text-gray-400 mt-4">
          <strong>Tip:</strong> Record for at least 10 seconds to get accurate analysis. Make sure your entire body is visible.
        </p>
      </div>
    </div>
  );
};
