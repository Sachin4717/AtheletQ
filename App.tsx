
import React, { useState, useEffect, useCallback } from 'react';
import { HomePage } from './pages/HomePage';
import { LoadingPage } from './pages/LoadingPage';
import { ResultsPage } from './pages/ResultsPage';
import { FitnessForm } from './components/FitnessForm';
import { WebcamRecorder } from './components/WebcamRecorder';
import type { AnalysisResult, ProgressData, UserFitnessData, Sport } from './types';
import { analyzeVideo, getInitialProgressData } from './services/mockApiService';

type View = 'home' | 'recorder' | 'fitness-form' | 'loading' | 'results';

const App: React.FC = () => {
  const [view, setView] = useState<View>('home');
  const [videoFile, setVideoFile] = useState<File | null>(null);
  const [videoUrl, setVideoUrl] = useState<string | null>(null);
  const [selectedSport, setSelectedSport] = useState<Sport>('Basketball');
  const [userFitnessData, setUserFitnessData] = useState<UserFitnessData | null>(null);
  const [analysisResult, setAnalysisResult] = useState<AnalysisResult | null>(null);
  const [progressData, setProgressData] = useState<ProgressData[]>([]);

  useEffect(() => {
    setProgressData(getInitialProgressData());
  }, []);

  const handleVideoSelect = (file: File, sport: Sport) => {
    // Revoke old URL if exists
    if (videoUrl) {
      URL.revokeObjectURL(videoUrl);
    }
    
    setVideoFile(file);
    const url = URL.createObjectURL(file);
    setVideoUrl(url);
    setSelectedSport(sport);
    console.log('Video selected - File:', file.name, 'URL:', url, 'Sport:', sport, 'Type:', file.type);
    setView('fitness-form');
  };

  const handleRecordClick = (sport: Sport) => {
    setSelectedSport(sport);
    setView('recorder');
  };

  const handleRecordingComplete = (videoBlob: Blob, videoUrlFromRecorder: string) => {
    // Revoke old URL if exists
    if (videoUrl) {
      URL.revokeObjectURL(videoUrl);
    }
    
    const file = new File([videoBlob], `recording_${Date.now()}.webm`, { type: 'video/webm' });
    setVideoFile(file);
    setVideoUrl(videoUrlFromRecorder);
    console.log('Recording complete - Blob size:', videoBlob.size, 'URL:', videoUrlFromRecorder, 'Type:', file.type);
    setView('fitness-form');
  };

  const handleFitnessFormSubmit = (fitnessData: UserFitnessData) => {
    setUserFitnessData(fitnessData);
    setView('loading');
  };

  const handleFitnessFormBack = () => {
    // Keep video when going back - user might want to continue
    setView('home');
  };

  const handleRecorderCancel = () => {
    setView('home');
  };

  const handleAnalysisComplete = useCallback((result: AnalysisResult) => {
    setAnalysisResult(result);
    // Update progress data with new results
    const newProgress: ProgressData = {
      date: new Date().toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
      total_score: result.totalScore,
      shoulder_score: result.jointScores.shoulder.score,
      elbow_score: result.jointScores.elbow.score,
      hip_score: result.jointScores.hip.score,
      spine_score: result.jointScores.spine.score,
    };
    setProgressData(prevData => [...prevData, newProgress]);
    setView('results');
  }, []);

  const handleStartOver = () => {
    // Revoke the old blob URL to free memory
    if (videoUrl) {
      URL.revokeObjectURL(videoUrl);
    }
    setVideoFile(null);
    setVideoUrl(null);
    setUserFitnessData(null);
    setAnalysisResult(null);
    setView('home');
  };

  const renderView = () => {
    switch (view) {
      case 'home':
        return <HomePage onVideoSelect={handleVideoSelect} onRecordClick={handleRecordClick} />;
      
      case 'recorder':
        return <WebcamRecorder onRecordingComplete={handleRecordingComplete} onCancel={handleRecorderCancel} />;
      
      case 'fitness-form':
        return <FitnessForm onSubmit={handleFitnessFormSubmit} onBack={handleFitnessFormBack} preSelectedSport={selectedSport} />;
      
      case 'loading':
        return <LoadingPage onAnalysisComplete={handleAnalysisComplete} videoFile={videoFile} userFitnessData={userFitnessData} />;
      
      case 'results':
        if (analysisResult && videoUrl && userFitnessData) {
          console.log('Rendering results with video URL:', videoUrl);
          return (
            <ResultsPage
              result={analysisResult}
              progressData={progressData}
              userVideoUrl={videoUrl}
              userFitnessData={userFitnessData}
              onStartOver={handleStartOver}
            />
          );
        }
        console.log('Results not ready:', { analysisResult: !!analysisResult, videoUrl: !!videoUrl, userFitnessData: !!userFitnessData });
        return <HomePage onVideoSelect={handleVideoSelect} onRecordClick={handleRecordClick} />;
      
      default:
        return <HomePage onVideoSelect={handleVideoSelect} onRecordClick={handleRecordClick} />;
    }
  };

  return (
    <div className="min-h-screen bg-gray-900 text-gray-100 font-sans">
      <main>{renderView()}</main>
    </div>
  );
};

export default App;
